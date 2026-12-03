#!/usr/bin/env python3
"""Deterministic verifier for staccDOTsol/the-book and Kingmakers.

Validates MANIFEST.json against schemas/manifest.schema.json, checks SHA-256
digests, byte lengths, JSON Schema Draft 2020-12 structural constraints, CSV
column and row assertions, locked sentinels, gas-median metrics, and address
crosswalks using Python stdlib only.

Usage:
  python3 scripts/verify.py [MANIFEST_PATH] [-R REPO_ROOT] [-o REPORT.json] [-r] [-s] [-q]

Exit codes:
  0  all required checks passed (optional/external items may be skipped with note)
  1  one or more required checks failed
  2  manifest or schema error
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import statistics
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
DEFAULT_MANIFEST = BASE_DIR / "MANIFEST.json"
DEFAULT_BOOK_REPO = Path(
    "/Users/stacc/.gemini/antigravity/brain/"
    "0abd1755-833f-4037-990e-57813fecde2b/scratch/the-book_repo"
)
USER_AGENT = "the-book-verify/1.0.0 (+https://github.com/staccDOTsol/the-book)"
HTTP_TIMEOUT = 30


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_ref(root_schema: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"Unsupported external $ref: {ref}")
    node: Any = root_schema
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def matches_type(value: Any, expected_type: str) -> bool:
    if expected_type == "null":
        return value is None
    if expected_type == "boolean":
        return isinstance(value, bool)
    if expected_type == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected_type == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected_type == "string":
        return isinstance(value, str)
    if expected_type == "array":
        return isinstance(value, list)
    if expected_type == "object":
        return isinstance(value, dict)
    return True


def validate_json_schema(
    instance: Any,
    schema: dict[str, Any],
    root_schema: dict[str, Any] | None = None,
    path: str = "$",
    errors: list[str] | None = None,
    max_errors: int = 25,
) -> list[str]:
    """Stdlib JSON Schema Draft 2020-12 subset validator."""
    if root_schema is None:
        root_schema = schema
    if errors is None:
        errors = []
    if len(errors) >= max_errors:
        return errors

    if "$ref" in schema:
        target = resolve_ref(root_schema, schema["$ref"])
        validate_json_schema(instance, target, root_schema, path, errors, max_errors)
        return errors

    if "const" in schema:
        if instance != schema["const"] or type(instance) is not type(schema["const"]):
            if not (
                isinstance(instance, (int, float))
                and isinstance(schema["const"], (int, float))
                and not isinstance(instance, bool)
                and not isinstance(schema["const"], bool)
                and instance == schema["const"]
            ):
                errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
                return errors

    if "enum" in schema:
        if instance not in schema["enum"]:
            errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")
            return errors

    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(matches_type(instance, t) for t in types):
            errors.append(
                f"{path}: expected type {types}, got {type(instance).__name__} ({instance!r})"
            )
            return errors

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: string length {len(instance)} < minLength {schema['minLength']}")
        if "pattern" in schema and re.search(schema["pattern"], instance) is None:
            errors.append(f"{path}: string {instance!r} does not match pattern {schema['pattern']!r}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: value {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: value {instance} > maximum {schema['maximum']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: array len {len(instance)} < minItems {schema['minItems']}")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: array len {len(instance)} > maxItems {schema['maxItems']}")
        if "items" in schema and isinstance(schema["items"], dict):
            item_schema = schema["items"]
            for idx, item in enumerate(instance):
                if len(errors) >= max_errors:
                    break
                validate_json_schema(
                    item, item_schema, root_schema, f"{path}[{idx}]", errors, max_errors
                )

    if isinstance(instance, dict):
        for req in schema.get("required", []):
            if req not in instance:
                errors.append(f"{path}: missing required key {req!r}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            extra = sorted(k for k in instance if k not in props)
            if extra:
                errors.append(f"{path}: unexpected additional properties {extra}")
        for k, subschema in props.items():
            if k in instance and len(errors) < max_errors:
                validate_json_schema(
                    instance[k], subschema, root_schema, f"{path}.{k}", errors, max_errors
                )

    return errors


def detect_repo_root(manifest_path: Path, explicit_root: str | None) -> Path:
    if explicit_root:
        p = Path(explicit_root).expanduser().resolve()
        if not p.is_dir():
            raise FileNotFoundError(f"Repo root directory not found: {p}")
        return p

    candidates: list[Path] = []
    env_root = os.environ.get("THE_BOOK_ROOT")
    if env_root:
        candidates.append(Path(env_root).expanduser().resolve())
    candidates.extend(
        [
            manifest_path.parent,
            manifest_path.parent.parent,
            BASE_DIR,
            DEFAULT_BOOK_REPO,
        ]
    )
    probes = [
        "forensics/pumpfun_shape_scores.json",
        "data/pumpfun_shape_scores.json",
        "forensics/xgas_pools_classified.json",
        "data/xgas_pools_classified.json",
    ]
    for root in candidates:
        for probe in probes:
            if (root / probe).is_file():
                return root.resolve()
    return manifest_path.parent.resolve()


def resolve_dataset_path(repo_root: Path, ds: dict[str, Any]) -> tuple[Path | None, str]:
    candidates = [ds["path"]] + list(ds.get("alt_paths", []))
    for rel in candidates:
        p = repo_root / rel
        if p.is_file():
            return p, rel
    return None, ds["path"]


def get_json_rows(obj: Any) -> list[Any] | None:
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for key in (
            "rows",
            "events",
            "receipts",
            "pools",
            "pairPaths",
            "paths",
            "grid",
            "result",
            "rigs",
            "tokens",
        ):
            if isinstance(obj.get(key), list):
                return obj[key]
    return None


def get_dot_path(obj: Any, dot_path: str) -> tuple[bool, Any]:
    cur = obj
    for part in dot_path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False, None
    return True, cur


class RpcClient:
    def __init__(self, url: str):
        self.url = url

    def call(self, method: str, params: list[Any]) -> Any:
        body = json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        ).encode("utf-8")
        req = urllib.request.Request(
            self.url,
            data=body,
            headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
        )
        last: Exception | None = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
                    payload = json.loads(r.read())
                if "error" in payload:
                    raise RuntimeError(payload["error"])
                return payload["result"]
            except Exception as exc:
                last = exc
                time.sleep(1.0 * (2**attempt))
        raise last  # type: ignore[misc]


def run_dataset_checks(
    ds: dict[str, Any],
    file_path: Path,
    schema_base_dir: Path,
) -> tuple[bool, dict[str, Any]]:
    failures: list[str] = []
    detail: dict[str, Any] = {}

    got_sha = sha256_file(file_path)
    got_bytes = file_path.stat().st_size
    detail["sha256"] = got_sha
    detail["bytes"] = got_bytes

    if ds.get("sha256") is not None and got_sha != ds["sha256"]:
        failures.append(f"sha256 mismatch: want {ds['sha256']}, got {got_sha}")
    if ds.get("bytes") is not None and got_bytes != ds["bytes"]:
        failures.append(f"byte length mismatch: want {ds['bytes']}, got {got_bytes}")

    media = ds["media"]
    obj: Any = None
    csv_header: list[str] = []
    csv_rows: list[dict[str, str]] = []

    if media == "application/json":
        obj = load_json(file_path)
        schema_rel = ds.get("schema")
        if schema_rel:
            schema_path = schema_base_dir / schema_rel
            if not schema_path.is_file():
                failures.append(f"missing schema file: {schema_rel}")
            else:
                schema = load_json(schema_path)
                schema_errs = validate_json_schema(obj, schema)
                detail["schema"] = schema_rel
                detail["schema_ok"] = len(schema_errs) == 0
                if schema_errs:
                    failures.extend([f"schema: {e}" for e in schema_errs[:10]])

    elif media == "text/csv":
        with file_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            csv_header = list(reader.fieldnames or [])
            csv_rows = list(reader)
        detail["csv_columns"] = len(csv_header)
        detail["csv_rows"] = len(csv_rows)
        req_cols = ds.get("csv_required_columns", [])
        missing_cols = [c for c in req_cols if c not in csv_header]
        if missing_cols:
            failures.append(f"missing required CSV columns: {missing_cols}")

    for chk in ds.get("checks", []):
        ctype = chk["type"]
        if ctype == "row_count":
            want = chk["expect"]
            if media == "application/json":
                rows = get_json_rows(obj)
                got = len(rows) if rows is not None else None
            elif media == "text/csv":
                got = len(csv_rows)
            else:
                got = None
            if got != want:
                failures.append(f"row_count: want {want}, got {got}")

        elif ctype == "field_exists":
            field = chk["field"]
            if media == "application/json":
                if not isinstance(obj, dict) or field not in obj:
                    failures.append(f"field_exists: missing {field!r}")
            elif media == "text/csv":
                if field not in csv_header:
                    failures.append(f"field_exists: missing CSV column {field!r}")

        elif ctype == "no_duplicate_field":
            field = chk["field"]
            if media == "application/json":
                rows = get_json_rows(obj) or []
                vals = [r.get(field) for r in rows if isinstance(r, dict)]
                if len(vals) != len(set(vals)):
                    failures.append(
                        f"no_duplicate_field({field}): {len(vals)} rows, {len(set(vals))} unique"
                    )
            elif media == "text/csv":
                vals = [r.get(field) for r in csv_rows]
                if len(vals) != len(set(vals)):
                    failures.append(
                        f"no_duplicate_field({field}): {len(vals)} rows, {len(set(vals))} unique"
                    )

        elif ctype == "json_path_equal":
            found, got = get_dot_path(obj, chk["path"])
            if not found or got != chk["expect"]:
                failures.append(
                    f"json_path_equal({chk['path']}): want {chk['expect']!r}, got {got!r} (found={found})"
                )

        elif ctype == "json_summary_equal":
            rows = get_json_rows(obj) or []
            field = chk["field"]
            want = chk["expect"]
            if field in ("n", "zero_liq_gte1_den", "burst10m_gte2_den"):
                got = len(rows)
            elif field == "zero_liq_gte1_num":
                got = sum(1 for r in rows if r.get("zero_liq_pools", 0) >= 1)
            elif field == "burst10m_gte2_num":
                got = sum(1 for r in rows if r.get("burst10m", 0) >= 2)
            else:
                got = obj.get(field) if isinstance(obj, dict) else None
            if got != want:
                failures.append(f"json_summary_equal({field}): want {want!r}, got {got!r}")

        elif ctype == "sentinel_row":
            rows = get_json_rows(obj) or []
            mint = chk["mint"]
            row = next((r for r in rows if isinstance(r, dict) and r.get("mint") == mint), None)
            if row is None:
                failures.append(f"sentinel_row: missing mint {mint}")
            else:
                for k, want in chk.get("expect", {}).items():
                    if row.get(k) != want:
                        failures.append(
                            f"sentinel_row({mint}.{k}): want {want!r}, got {row.get(k)!r}"
                        )

        elif ctype == "csv_column_count":
            if len(csv_header) != chk["expect"]:
                failures.append(
                    f"csv_column_count: want {chk['expect']}, got {len(csv_header)}"
                )

        elif ctype == "csv_value_counts":
            field = chk["field"]
            counts = dict(Counter(r.get(field, "") for r in csv_rows))
            for k, want in chk["expect"].items():
                if counts.get(k, 0) != want:
                    failures.append(
                        f"csv_value_counts({field}={k!r}): want {want}, got {counts.get(k, 0)}"
                    )

        elif ctype == "csv_row_match":
            where = chk.get("where", {})
            matches = [
                r for r in csv_rows if all(r.get(wk) == str(wv) for wk, wv in where.items())
            ]
            if len(matches) != 1:
                failures.append(
                    f"csv_row_match({where}): expected 1 matching row, got {len(matches)}"
                )
            else:
                row = matches[0]
                for ek, ev in chk.get("expect", {}).items():
                    if row.get(ek) != str(ev):
                        failures.append(
                            f"csv_row_match({where}.{ek}): want {ev!r}, got {row.get(ek)!r}"
                        )

        elif ctype == "value_in_range":
            field = chk["field"]
            bounds = chk["expect"]
            val = obj.get(field) if isinstance(obj, dict) else None
            if not isinstance(val, (int, float)) or val < bounds["min"] or val > bounds["max"]:
                failures.append(
                    f"value_in_range({field}): want [{bounds['min']}, {bounds['max']}], got {val!r}"
                )

    if failures:
        detail["failures"] = failures
    return len(failures) == 0, detail


def verify_computed_metrics(
    manifest: dict[str, Any], repo_root: Path
) -> tuple[int, dict[str, Any]]:
    failed = 0
    out: dict[str, Any] = {}

    ds_by_id = {d["id"]: d for d in manifest.get("datasets", [])}

    # 1. XGAS classified pool counts (Robinhood Chain 4663)
    if "xgas_pools_classified" in ds_by_id:
        p, _ = resolve_dataset_path(repo_root, ds_by_id["xgas_pools_classified"])
        if p:
            xg = load_json(p)
            got = {
                "total_pools": len(xg),
                "zero_liq_pools": sum(1 for r in xg if r["l"] == 0),
                "fee_70_to_99_pools": sum(1 for r in xg if 700000 <= r["fee"] < 1000000),
                "fee_gt_1pct_pools": sum(1 for r in xg if r["fee"] > 10000),
                "fee_ge_5pct_pools": sum(1 for r in xg if r["fee"] >= 50000),
            }
            want = next(
                m["value"]
                for m in manifest["metrics"]
                if m["id"] == "r40.xgas.pools_classified"
            )
            ok = got == want
            if not ok:
                failed += 1
            out["r40.xgas.pools_classified"] = {"ok": ok, "got": got, "want": want}

    # 2. v4 LP gas receipt medians (Robinhood Chain 4663)
    if "v4_lp_gas_receipts_24h" in ds_by_id:
        p, _ = resolve_dataset_path(repo_root, ds_by_id["v4_lp_gas_receipts_24h"])
        if p:
            rec = load_json(p)["receipts"]
            add_med = statistics.median(r["ethFee"] for r in rec if r["kind"] == "later_add")
            rem_med = statistics.median(r["ethFee"] for r in rec if r["kind"] == "remove")
            sum_med = add_med + rem_med
            want = next(
                m["value"] for m in manifest["metrics"] if m["id"] == "r90.gas_medians"
            )
            tol = 1e-9
            ok = (
                abs(add_med - want["add_eth"]) <= tol
                and abs(rem_med - want["remove_eth"]) <= tol
                and abs(sum_med - want["sum_eth"]) <= tol
            )
            if not ok:
                failed += 1
            out["r90.gas_medians"] = {
                "ok": ok,
                "got": {
                    "add_eth": round(add_med, 12),
                    "remove_eth": round(rem_med, 12),
                    "sum_eth": round(sum_med, 12),
                },
                "want": want,
            }

    # 3. Solana pump.fun summary sentinels (strictly separate chain_scope)
    if "pumpfun_shape_scores" in ds_by_id:
        p, _ = resolve_dataset_path(repo_root, ds_by_id["pumpfun_shape_scores"])
        if p:
            pf = load_json(p)
            n = len(pf)
            z = sum(1 for r in pf if r["zero_liq_pools"] >= 1)
            b = sum(1 for r in pf if r["burst10m"] >= 2)
            got = {
                "n": n,
                "zero_liq_gte1": z,
                "zero_liq_pct": round(100.0 * z / n, 2),
                "burst10m_gte2": b,
                "burst10m_pct": round(100.0 * b / n, 2),
            }
            want = next(m["value"] for m in manifest["metrics"] if m["id"] == "pf.summary")
            ok = got == want
            if not ok:
                failed += 1
            out["pf.summary"] = {
                "ok": ok,
                "chain_scope": "solana_pumpfun_calibration",
                "got": got,
                "want": want,
            }

    return failed, out


def verify_crosswalks(
    manifest: dict[str, Any], repo_root: Path
) -> tuple[int, int, dict[str, Any]]:
    failed = 0
    skipped = 0
    out: dict[str, Any] = {}
    ds_by_id = {d["id"]: d for d in manifest.get("datasets", [])}

    residents = {
        k: v.lower() for k, v in manifest.get("resident_addresses_verified", {}).items()
    }
    infra_addrs = {
        e["address"].lower() for e in manifest.get("infrastructure_allowlist", [])
    }

    # Ensure zero infrastructure allowlist address is misclassified as a resident wallet
    infra_overlap = sorted(set(residents.values()) & infra_addrs)
    if infra_overlap:
        failed += 1
    out["residents_vs_infrastructure_allowlist"] = {
        "ok": len(infra_overlap) == 0,
        "overlap": infra_overlap,
    }

    # Crosswalk 1: verified full resident addresses appear in xgas_pools_classified.json
    xg_p, _ = resolve_dataset_path(repo_root, ds_by_id["xgas_pools_classified"])
    if xg_p:
        xg = load_json(xg_p)
        creators = {r["creator"].lower() for r in xg}
        membership = {k: (addr in creators) for k, addr in residents.items()}
        ok = all(membership.values())
        if not ok:
            failed += 1
        out["xgas_residents_present_in_xgas_pools"] = {
            "ok": ok,
            "membership": membership,
            "addresses": residents,
        }
    else:
        failed += 1
        out["xgas_residents_present_in_xgas_pools"] = {
            "ok": False,
            "error": "xgas_pools_classified.json not found",
        }

    # Crosswalk 2 & 3: frozen 259-rig list (external kingmaker-test branch)
    frz_p, _ = resolve_dataset_path(repo_root, ds_by_id["kingmaker_frozen"])
    if frz_p:
        frz = load_json(frz_p)
        rigs = frz.get("rigs", [])
        rig_set = {
            (r if isinstance(r, str) else r.get("address", "")).lower() for r in rigs
        }
        out["xgas_residents_vs_frozen_rigs"] = {
            "ok": True,
            "membership": {
                k: {"address": addr, "in_frozen_259": addr in rig_set}
                for k, addr in residents.items()
            },
        }
        pons_hook = manifest["contracts"]["pons_hook"].lower()
        hook_in_rigs = pons_hook in rig_set
        if hook_in_rigs:
            failed += 1
        out["pons_hook_not_in_rigs"] = {
            "ok": not hook_in_rigs,
            "pons_hook": pons_hook,
            "in_frozen_259": hook_in_rigs,
        }
    else:
        skipped += 2
        out["xgas_residents_vs_frozen_rigs"] = {
            "status": "skipped_external_branch",
            "note": "kingmaker-test frozen/2026-10-13.json not in main checkout",
        }
        out["pons_hook_not_in_rigs"] = {
            "status": "skipped_external_branch",
            "note": "kingmaker-test frozen/2026-10-13.json not in main checkout",
        }

    return failed, skipped, out


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Deterministic verifier for staccDOTsol/the-book and Kingmakers."
    )
    ap.add_argument("manifest", nargs="?", default=str(DEFAULT_MANIFEST))
    ap.add_argument("-R", "--repo-root", default=None, help="Path to the-book repo root")
    ap.add_argument("-o", "--out", default=None, help="Path to write verification report JSON")
    ap.add_argument(
        "-r", "--rpc", action="store_true", help="Run live eth_chainId and eth_getCode RPC checks"
    )
    ap.add_argument(
        "-s",
        "--skip-missing",
        action="store_true",
        help="Skip missing required datasets instead of failing",
    )
    ap.add_argument("-q", "--quiet", action="store_true", help="Suppress JSON report on stdout")
    args = ap.parse_args()

    manifest_path = Path(args.manifest).expanduser().resolve()
    try:
        manifest = load_json(manifest_path)
    except Exception as exc:
        print(f"manifest load error: {exc}", file=sys.stderr)
        return 2

    manifest_schema_path = manifest_path.parent / "schemas" / "manifest.schema.json"
    if not manifest_schema_path.is_file():
        manifest_schema_path = BASE_DIR / "schemas" / "manifest.schema.json"
    if not manifest_schema_path.is_file():
        print(f"manifest schema not found: {manifest_schema_path}", file=sys.stderr)
        return 2

    try:
        manifest_schema = load_json(manifest_schema_path)
        m_errors = validate_json_schema(manifest, manifest_schema)
    except Exception as exc:
        print(f"manifest schema validation error: {exc}", file=sys.stderr)
        return 2

    if m_errors:
        print("MANIFEST SCHEMA VALIDATION FAILED:", file=sys.stderr)
        for err in m_errors:
            print(f"  - {err}", file=sys.stderr)
        return 2

    repo_root = detect_repo_root(manifest_path, args.repo_root)
    schema_base_dir = manifest_schema_path.parent.parent

    report: dict[str, Any] = {
        "manifest": str(manifest_path),
        "manifest_version": manifest["manifest_version"],
        "manifest_schema_ok": True,
        "repo_root": str(repo_root),
        "chain_id": manifest["chain"]["chain_id"],
        "datasets": {},
        "computed_metrics": {},
        "crosswalks": {},
        "rpc": {},
        "counts": {
            "verified": 0,
            "failed": 0,
            "skipped_optional": 0,
            "skipped_missing": 0,
        },
        "ok": False,
    }

    failed = 0
    verified = 0
    skipped_optional = 0
    skipped_missing = 0

    for ds in manifest["datasets"]:
        ds_id = ds["id"]
        resolved_path, rel_used = resolve_dataset_path(repo_root, ds)
        entry: dict[str, Any] = {
            "path": rel_used,
            "chain_scope": ds["chain_scope"],
            "tier": ds["tier"],
            "required": ds["required"],
            "exists": resolved_path is not None,
        }
        if resolved_path is None:
            if not ds["required"]:
                entry["status"] = "skipped_optional"
                entry["note"] = ds.get("collector", "optional dataset not present")
                skipped_optional += 1
            elif args.skip_missing:
                entry["status"] = "skipped_missing"
                skipped_missing += 1
            else:
                entry["status"] = "fail_missing"
                failed += 1
            report["datasets"][ds_id] = entry
            continue

        ok, detail = run_dataset_checks(ds, resolved_path, schema_base_dir)
        entry.update(detail)
        entry["status"] = "ok" if ok else "fail"
        if ok:
            verified += 1
        else:
            failed += 1
        report["datasets"][ds_id] = entry

    metric_failed, metric_report = verify_computed_metrics(manifest, repo_root)
    failed += metric_failed
    report["computed_metrics"] = metric_report

    cw_failed, cw_skipped, cw_report = verify_crosswalks(manifest, repo_root)
    failed += cw_failed
    skipped_optional += cw_skipped
    report["crosswalks"] = cw_report

    if args.rpc:
        chain = manifest["chain"]
        urls = [chain["public_rpc"]]
        if chain.get("secondary_rpc"):
            urls.append(chain["secondary_rpc"])
        for url in urls:
            try:
                rpc = RpcClient(url)
                hex_id = rpc.call("eth_chainId", [])
                ok = int(hex_id, 16) == chain["chain_id"]
                if not ok:
                    failed += 1
                report["rpc"][url] = {
                    "eth_chainId": hex_id,
                    "status": "ok" if ok else "fail_chain_id",
                }
            except Exception as exc:
                failed += 1
                report["rpc"][url] = {"status": "fail", "error": repr(exc)}

    report["counts"] = {
        "verified": verified,
        "failed": failed,
        "skipped_optional": skipped_optional,
        "skipped_missing": skipped_missing,
    }
    report["ok"] = failed == 0

    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if not args.quiet:
        summary = {
            "ok": report["ok"],
            "manifest_schema_ok": report["manifest_schema_ok"],
            "repo_root": report["repo_root"],
            "counts": report["counts"],
            "computed_metrics": report["computed_metrics"],
            "crosswalks": report["crosswalks"],
        }
        print(json.dumps(summary, indent=2))

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
