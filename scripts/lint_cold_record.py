#!/usr/bin/env python3
"""Fail-closed cold-record hygiene, attribution, and legal-insulation linter.

Checks:
  1. Zero quarantined operator/strategy files in working tree or git index.
  2. All required governance, boundary, scope, rubric, and record files exist.
  3. Zero unhedged single-operator, attribution-collapse, or contamination phrases.
  4. Zero truncated hex addresses or event topics (0x... ellipses) in markdown.
  5. Zero em dashes, en dashes, or double hyphens in markdown prose.
  6. Zero private keys, secrets, phone numbers, residential PII, or red-line leaks.
  7. Zero broken local relative links in markdown files.
  8. Verified litigation-record guardrails (Aguilar Dkt. 184 & Dkt. 190) and
     42-character address integrity in record/results/resident-addresses.json.

Exit code 0 on pass, 1 on any violation. Stdlib only.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BANNED_PATH_PATTERNS = [
    re.compile(r"(^|/)DEMO\.md$", re.I),
    re.compile(r"(^|/)REVELATIONS\.md$", re.I),
    re.compile(r"(^|/)JESTER4\.md$", re.I),
    re.compile(r"(^|/)SESSION_STATE\.md$", re.I),
    re.compile(r"(^|/)(Desk|Orchestrator|TestBench)\.sol$"),
    re.compile(r"(^|/)jester2-loop\.sh$"),
    re.compile(r"(^|/)flybook(/|$)"),
    re.compile(r"(^|/)assets(/|$)"),
    re.compile(r"(^|/)exhibits/(1|2)\.jpeg$"),
    re.compile(r"(^|/)launch_cursor(/|$)"),
    re.compile(r"(^|/)forensics/book(/|$)"),
    re.compile(r"(^|/)forensics/therig-src(/|$)"),
    re.compile(r"(^|/)ops-archive(/|$)"),
    re.compile(r"(^|/)(130|140|150|160)-[^/]+\.md$"),
    re.compile(r"nothingburger", re.I),
    re.compile(r"(^|/)requirements-cranker\.txt$"),
    re.compile(r"(^|/)forensics/pons_(arb_fee_math|curve_scenario|two_fee_gap_proxy|x_eth_shock_paths)\.py$"),
]

REQUIRED_FILES = [
    "README.md",
    "BOUNDARY.md",
    "SCOPE.md",
    "CITATION.cff",
    "REPRODUCE.md",
    "exhibits/README.md",
    "exhibits/xgasdev_price_bots.png",
    "record/00-index.md",
    "record/10-scope.md",
    "record/20-litigation.md",
    "record/40-onchain-xgasdev.md",
    "record/45-attribution-boundary.md",
    "record/50-cluster.md",
    "record/55-evidence-tier-rubric.md",
    "record/60-launch-replay.md",
    "record/70-cadence-matrix.md",
    "record/90-high-fee-lp-screen.md",
    "record/95-v4-fee-cutoff-sensitivity.md",
    "record/120-pons-hook-and-burst-universe.md",
    "record/190-kingmakers-abstract.md",
    "record/results/resident-addresses.json",
    "methods/expand_residents.py",
    "methods/author_firewall.py",
    "methods/tier_a_collect.py",
]

HOT_PHRASES = [
    r"\bquiet cabal\b",
    r"\bsame person\b",
    r"\bsame operator\b",
    r"\bone operator\b",
    r"\bprivate cross-chain helper\b",
    r"\bproves common ownership\b",
    r"\bestablishes common control\b",
    r"\bsame rig the forensic record\b",
    r"\brecurring coalition\b",
    r"\bfor a court that is the better claim\b",
    r"\bSubpoena targets\b",
    r"\bindustrialized bot operation\b",
    r"\bessentially every launch\b",
    r"\bthe extraction is diffuse\b",
    r"\bretail loss is unbounded\b",
    r"\bwe ARE the market\b",
    r"\babliteration\.ai\b",
    r"\bthe-book-self-serve\b",
    r"\bour exact proposed\b",
    r"\badding our liquidity\b",
]

HEDGES = [
    r"does not",
    r"is not",
    r"are not",
    r"not evidence",
    r"not a finding",
    r"not proof",
    r"not a proof",
    r"not a census",
    r"not identified",
    r"cannot",
    r"wrong",
    r"retract",
    r"prohibited",
    r"forbidden",
    r"never",
    r"removed",
    r"deleted",
    r"excluded",
    r"may not say",
]

TRUNC_HEX_RE = re.compile(r"0x[0-9a-fA-F]{4,39}(?:\u2026|\.\.\.)")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$")
HR_RE = re.compile(r"^\s*-{3,}\s*$")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HEX40_RE = re.compile(r"^0x[0-9a-f]{40}$")

SECRET_PATTERNS = [
    ("PRIVATE_KEY_PEM", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("KEY_FILE_REF", re.compile(r"~/staccoverflow\.eth")),
    ("HEX_PRIVATE_KEY_ASSIGN", re.compile(r"(?i)(private[_-]?key|secret[_-]?key|mnemonic|seed[_-]?phrase)\s*[:=]\s*['\"]?0x[0-9a-f]{64}")),
    ("API_TOKEN_PREFIX", re.compile(r"\b(?:sk-live-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xoxb-[0-9A-Za-z-]{20,}|AIzaSy[0-9A-Za-z_-]{20,})\b")),
    ("PHONE_NUMBER", re.compile(r"(?<!\d)(?:\+1[-.\s])?\(\d{3}\)[-.\s]?\d{3}[-.\s]\d{4}\b")),
    ("REDLINE_SPRING_2027", re.compile(r"(?i)\bspring\s+2027\b|\bindependent\s+filmmaker\b|\bdocumentary\s+film\b")),
]

TEXT_EXTS = {".md", ".py", ".json", ".csv", ".cff", ".txt", ".toml", ".yml", ".yaml", ".sh", ".sql"}


def iter_repo_files() -> list[Path]:
    files = []
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or "__pycache__" in p.parts or ".pytest_cache" in p.parts:
            continue
        if p.is_file():
            files.append(p)
    return sorted(files)


def git_tracked_files() -> list[str]:
    try:
        out = subprocess.check_output(["git", "-C", str(ROOT), "ls-files"], text=True)
        return [line.strip() for line in out.splitlines() if line.strip()]
    except Exception:
        return []


def strip_inline_code(line: str) -> str:
    return INLINE_CODE_RE.sub("", line)


def check_paths(errors: list[str]) -> None:
    seen: set[str] = set()
    for p in iter_repo_files():
        rel = p.relative_to(ROOT).as_posix()
        seen.add(rel)
    for rel in git_tracked_files():
        seen.add(rel)

    for rel in sorted(seen):
        for pat in BANNED_PATH_PATTERNS:
            if pat.search(rel):
                errors.append(f"BANNED_PATH: {rel} matches {pat.pattern}")
                break

    for req in REQUIRED_FILES:
        if not (ROOT / req).exists():
            errors.append(f"MISSING_REQUIRED_FILE: {req}")


def check_markdown_file(path: Path, errors: list[str]) -> None:
    rel = path.relative_to(ROOT).as_posix()
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    in_fence = False
    for lineno, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue

        # Truncated hex check applies everywhere in markdown (including fenced text diagrams).
        for m in TRUNC_HEX_RE.finditer(line):
            errors.append(f"{rel}:{lineno}:TRUNCATED_HEX: {m.group(0)}")

        if in_fence:
            continue

        # Dash checks on prose outside inline code spans, table separators, and horizontal rules.
        if "\u2014" in line:
            errors.append(f"{rel}:{lineno}:EM_DASH: {stripped[:120]}")
        if "\u2013" in line:
            errors.append(f"{rel}:{lineno}:EN_DASH: {stripped[:120]}")
        if not TABLE_SEP_RE.match(line) and not HR_RE.match(line):
            prose_no_code = strip_inline_code(line)
            if "--" in prose_no_code:
                errors.append(f"{rel}:{lineno}:DOUBLE_HYPHEN: {stripped[:120]}")

        # Residual wording check on prose lines.
        if any(re.search(p, line, re.I) for p in HOT_PHRASES):
            if not any(re.search(h, line, re.I) for h in HEDGES):
                errors.append(f"{rel}:{lineno}:RESIDUAL_WORDING: {stripped[:140]}")

        # Relative markdown link validation.
        for m in MD_LINK_RE.finditer(line):
            target = m.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = target.split("#", 1)[0].split("?", 1)[0]
            if not target_path:
                continue
            resolved = (path.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(f"{rel}:{lineno}:BROKEN_LINK: {target}")


def check_secrets(errors: list[str]) -> None:
    self_path = Path(__file__).resolve()
    for p in iter_repo_files():
        if p.resolve() == self_path:
            continue
        if p.suffix.lower() not in TEXT_EXTS:
            continue
        rel = p.relative_to(ROOT).as_posix()
        txt = p.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(txt.splitlines(), 1):
            for tag, pat in SECRET_PATTERNS:
                if pat.search(line):
                    errors.append(f"{rel}:{lineno}:{tag}: redacted match")


def check_litigation_and_residents(errors: list[str]) -> None:
    lit_path = ROOT / "record/20-litigation.md"
    if lit_path.exists():
        lit = lit_path.read_text(encoding="utf-8")
        required_lit_markers = [
            ("ANALYTICAL_READ_LABEL", r"(?i)analytical read,\s*not legal advice"),
            ("COMPLAINT_ALLEGES_FRAMING", r"(?i)(the complaint alleges|Plaintiffs allege)"),
            ("GAMBLING_DISMISSED", r"(?i)gambling.*dismissed"),
            ("SEC_1960_NOT_PROX_CAUSE", r"(?i)1960.*not proximately cause|1960.*held NOT proximate cause"),
            ("WIRE_FRAUD_SURVIVING", r"(?i)wire fraud"),
            ("CARNAHAN_AND_OKAFOR", r"(?i)Carnahan.*Okafor|Okafor.*Carnahan"),
            ("DKT_190_PRESENT", r"Dkt\.\s*190|\[190\]"),
        ]
        for label, pat in required_lit_markers:
            if not re.search(pat, lit, re.S):
                errors.append(f"record/20-litigation.md:MISSING_{label}")

    res_path = ROOT / "record/results/resident-addresses.json"
    if res_path.exists():
        data = json.loads(res_path.read_text(encoding="utf-8"))
        for label, entry in data.get("verified_addresses", {}).items():
            addr = entry.get("address")
            if not isinstance(addr, str) or not HEX40_RE.match(addr):
                errors.append(f"record/results/resident-addresses.json:INVALID_ADDR:{label}={addr!r}")
        for label, addr in data.get("infrastructure_allowlist", {}).items():
            if not isinstance(addr, str) or not HEX40_RE.match(addr):
                errors.append(f"record/results/resident-addresses.json:INVALID_INFRA:{label}={addr!r}")


def main() -> int:
    errors: list[str] = []
    check_paths(errors)
    for p in iter_repo_files():
        if p.suffix.lower() == ".md":
            check_markdown_file(p, errors)
    check_secrets(errors)
    check_litigation_and_residents(errors)

    if errors:
        print(f"COLD RECORD LINT FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    md_count = sum(1 for p in iter_repo_files() if p.suffix.lower() == ".md")
    print(f"cold record lint ok ({md_count} markdown files checked, 0 violations)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
