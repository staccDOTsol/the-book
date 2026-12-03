#!/usr/bin/env python3
"""Descriptive calibration of Solana pumpfun_shape_scores.json.

Strictly descriptive cross-chain calibration. Not a causal estimator.
Does not enter Kingmakers Table 1 and does not assert common control,
operator identity, or Robinhood Chain 4663 equivalence.

Stdlib only (no pandas/numpy/scipy runtime requirement).

Usage:
  python3 scripts/calibrate_pumpfun.py [-i INPUT_JSON] [-o OUTPUT_JSON] [-b BIRTH_JSON] [-q]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
DEFAULT_BOOK_REPO = Path(
    "/Users/stacc/.gemini/antigravity/brain/"
    "0abd1755-833f-4037-990e-57813fecde2b/scratch/the-book_repo"
)
DEFAULT_OUTPUT = BASE_DIR / "outputs" / "pumpfun_calibration_results.json"

NUMERIC_FIELDS = [
    "total_pools",
    "burst10m",
    "zero_liq_pools",
    "ladder_spread",
    "main_liq",
    "main_vol_share",
    "side_vol_max",
    "mcap",
]

LOCKED_SENTINELS = {
    "PUMP": {
        "mint": "pumpCmXqMfrsAkQ5r49WcJnRayYRqmXz6ae8H7H9Dfn",
        "symbol": "PUMP",
        "total_pools": 16128,
        "burst10m": 1,
        "zero_liq_pools": 3,
        "ladder_spread": 0.3,
        "main_liq": 23142604,
        "main_vol_share": 0.175,
        "side_vol_max": 5067395,
        "mcap": 1838971876,
    },
    "WSOS_first": {
        "mint": "8TC93eg35bVJShh7CAcoXNhDCKWnmsdLN39z9Ywkpump",
        "symbol": "WSOS",
        "total_pools": 2,
        "burst10m": 2,
        "zero_liq_pools": 1,
        "ladder_spread": 1,
        "main_liq": 826422,
        "main_vol_share": 0.991,
        "side_vol_max": 10377,
        "mcap": 79468275,
    },
    "WADDLESLIV": {
        "mint": "CgozZUAkJXYYBEiCmbeECxkQzVihahtncDho7pX9pump",
        "symbol": "WADDLESLIV",
        "total_pools": 1,
        "burst10m": 1,
        "zero_liq_pools": 0,
        "ladder_spread": 1,
        "main_liq": 128783,
        "main_vol_share": 1.0,
        "side_vol_max": 0,
        "mcap": 1760461,
    },
    "arc": {
        "mint": "61V8vBaqAGMpgDQi4JcAwo1dmBGHsyhzodcPqnEVpump",
        "symbol": "arc",
        "total_pools": 389,
        "burst10m": 1,
        "zero_liq_pools": 0,
        "ladder_spread": 1,
        "main_liq": 4999330,
        "main_vol_share": 0.955,
        "side_vol_max": 9278,
        "mcap": 70313205,
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_data_file(explicit: str | None, candidates: list[str]) -> Path:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Input file not found: {p}")
        return p

    roots: list[Path] = []
    env_root = os.environ.get("THE_BOOK_ROOT")
    if env_root:
        roots.append(Path(env_root).expanduser().resolve())
    roots.extend([BASE_DIR, BASE_DIR.parent, DEFAULT_BOOK_REPO])

    for root in roots:
        for rel in candidates:
            p = root / rel
            if p.is_file():
                return p.resolve()

    raise FileNotFoundError(
        f"Could not locate any of {candidates} under {[str(r) for r in roots]}"
    )


def quantile_linear(values: list[float], q: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    pos = (len(s) - 1) * q
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return float(s[lo])
    return float(s[lo] * (hi - pos) + s[hi] * (pos - lo))


def midranks(values: list[float]) -> list[float]:
    n = len(values)
    indexed = sorted(enumerate(values), key=lambda kv: kv[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def pearson_corr(x: list[float], y: list[float]) -> float:
    n = len(x)
    if n < 2:
        return float("nan")
    mx = sum(x) / n
    my = sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = math.sqrt(sum((a - mx) ** 2 for a in x))
    dy = math.sqrt(sum((b - my) ** 2 for b in y))
    if dx == 0.0 or dy == 0.0:
        return float("nan")
    return num / (dx * dy)


def spearman_matrix(
    rows: list[dict[str, Any]], fields: list[str]
) -> tuple[dict[str, dict[str, float]], dict[str, dict[str, float]]]:
    ranked = {f: midranks([float(r[f]) for r in rows]) for f in fields}
    rounded_3: dict[str, dict[str, float]] = {}
    rounded_6: dict[str, dict[str, float]] = {}
    for f1 in fields:
        rounded_3[f1] = {}
        rounded_6[f1] = {}
        for f2 in fields:
            rho = 1.0 if f1 == f2 else pearson_corr(ranked[f1], ranked[f2])
            rounded_3[f1][f2] = round(rho, 3)
            rounded_6[f1][f2] = round(rho, 6)
    return rounded_3, rounded_6


def summarize_cohort(
    sub: list[dict[str, Any]], total_n: int, include_members: bool = False
) -> dict[str, Any]:
    n = len(sub)
    if n == 0:
        return {
            "n": 0,
            "share_of_201_pct": 0.0,
            "total_pools_median": None,
            "total_pools_mean": None,
            "burst10m_median": None,
            "burst10m_mean": None,
            "zero_liq_median": None,
            "zero_liq_mean": None,
            "zero_liq_gte1_count": 0,
            "zero_liq_gte1_share": None,
            "ladder_median": None,
            "main_liq_median": None,
            "mvs_median": None,
            "mvs_mean": None,
            "mvs_ge_99_count": 0,
            "mvs_ge_99_share": None,
            "svm_median": None,
            "svm_mean": None,
            "svm_p90": None,
            "mcap_median": None,
            "symbols_top_pools": [],
        }

    tp = [float(r["total_pools"]) for r in sub]
    b10 = [float(r["burst10m"]) for r in sub]
    zlp = [float(r["zero_liq_pools"]) for r in sub]
    ls = [float(r["ladder_spread"]) for r in sub]
    ml = [float(r["main_liq"]) for r in sub]
    mvs = [float(r["main_vol_share"]) for r in sub]
    svm = [float(r["side_vol_max"]) for r in sub]
    mcap = [float(r["mcap"]) for r in sub]

    zlp_gte1 = sum(1 for r in sub if r["zero_liq_pools"] >= 1)
    mvs_ge99 = sum(1 for r in sub if r["main_vol_share"] >= 0.99)

    top_pools = sorted(sub, key=lambda r: (-r["total_pools"], r["mint"]))[:5]

    out: dict[str, Any] = {
        "n": n,
        "share_of_201_pct": round(100.0 * n / total_n, 2),
        "total_pools_median": float(statistics.median(tp)),
        "total_pools_mean": round(statistics.mean(tp), 2),
        "total_pools_p25": round(quantile_linear(tp, 0.25) or 0.0, 2),
        "total_pools_p75": round(quantile_linear(tp, 0.75) or 0.0, 2),
        "total_pools_max": int(max(tp)),
        "burst10m_median": float(statistics.median(b10)),
        "burst10m_mean": round(statistics.mean(b10), 2),
        "burst10m_max": int(max(b10)),
        "zero_liq_median": float(statistics.median(zlp)),
        "zero_liq_mean": round(statistics.mean(zlp), 2),
        "zero_liq_max": int(max(zlp)),
        "zero_liq_gte1_count": zlp_gte1,
        "zero_liq_gte1_share": round(zlp_gte1 / n, 4),
        "ladder_median": round(float(statistics.median(ls)), 4),
        "ladder_p90": round(quantile_linear(ls, 0.90) or 0.0, 4),
        "main_liq_median": round(float(statistics.median(ml)), 2),
        "mvs_median": round(float(statistics.median(mvs)), 4),
        "mvs_mean": round(statistics.mean(mvs), 4),
        "mvs_ge_99_count": mvs_ge99,
        "mvs_ge_99_share": round(mvs_ge99 / n, 4),
        "svm_median": round(float(statistics.median(svm)), 2),
        "svm_mean": round(statistics.mean(svm), 2),
        "svm_p90": round(quantile_linear(svm, 0.90) or 0.0, 2),
        "svm_max": int(max(svm)),
        "mcap_median": round(float(statistics.median(mcap)), 2),
        "symbols_top_pools": [
            {
                "symbol": r["symbol"].strip(),
                "mint": r["mint"],
                "total_pools": r["total_pools"],
                "burst10m": r["burst10m"],
                "zero_liq_pools": r["zero_liq_pools"],
                "side_vol_max": r["side_vol_max"],
                "main_vol_share": r["main_vol_share"],
            }
            for r in top_pools
        ],
    }
    if include_members:
        out["members"] = [
            {
                "symbol": r["symbol"].strip(),
                "mint": r["mint"],
                "total_pools": r["total_pools"],
                "burst10m": r["burst10m"],
                "zero_liq_pools": r["zero_liq_pools"],
                "ladder_spread": r["ladder_spread"],
                "main_liq": r["main_liq"],
                "main_vol_share": r["main_vol_share"],
                "side_vol_max": r["side_vol_max"],
                "mcap": r["mcap"],
            }
            for r in sub
        ]
    return out


def verify_sentinels(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    if n != 201:
        raise ValueError(f"Expected 201 rows in pumpfun_shape_scores.json, got {n}")

    mints = [r["mint"] for r in rows]
    if len(set(mints)) != 201:
        raise ValueError(f"Duplicate mints detected: {len(set(mints))} unique of {n}")

    zlp_gte1 = sum(1 for r in rows if r["zero_liq_pools"] >= 1)
    if zlp_gte1 != 199:
        raise ValueError(f"Expected zero_liq_pools >= 1 count 199, got {zlp_gte1}")

    zlp_zero_rows = [r for r in rows if r["zero_liq_pools"] == 0]
    zlp_zero_symbols = sorted(r["symbol"].strip() for r in zlp_zero_rows)
    if zlp_zero_symbols != ["WADDLESLIV", "arc"]:
        raise ValueError(f"Unexpected zero_liq_pools == 0 rows: {zlp_zero_symbols}")

    b10_gte2 = sum(1 for r in rows if r["burst10m"] >= 2)
    if b10_gte2 != 125:
        raise ValueError(f"Expected burst10m >= 2 count 125, got {b10_gte2}")

    b10_eq1 = sum(1 for r in rows if r["burst10m"] == 1)
    if b10_eq1 != 76:
        raise ValueError(f"Expected burst10m == 1 count 76, got {b10_eq1}")

    by_mint = {r["mint"]: r for r in rows}
    verified_rows: dict[str, Any] = {}
    for label, expected in LOCKED_SENTINELS.items():
        mint = expected["mint"]
        row = by_mint.get(mint)
        if row is None:
            raise ValueError(f"Missing sentinel {label} ({mint})")
        for k, v in expected.items():
            if row.get(k) != v:
                raise ValueError(
                    f"Sentinel {label} field {k}: expected {v!r}, got {row.get(k)!r}"
                )
        verified_rows[label] = row

    if rows[0]["mint"] != LOCKED_SENTINELS["WSOS_first"]["mint"]:
        raise ValueError(
            f"Row 0 expected WSOS mint {LOCKED_SENTINELS['WSOS_first']['mint']}, "
            f"got {rows[0]['mint']}"
        )

    return {
        "n": n,
        "unique_mints": len(set(mints)),
        "unique_symbols_raw": len(set(r["symbol"] for r in rows)),
        "unique_symbols_stripped": len(set(r["symbol"].strip() for r in rows)),
        "symbols_with_trailing_space": [
            {"raw_symbol": r["symbol"], "mint": r["mint"]}
            for r in rows
            if r["symbol"] != r["symbol"].strip()
        ],
        "zero_liq_gte1": {
            "count": zlp_gte1,
            "denominator": n,
            "pct": round(100.0 * zlp_gte1 / n, 2),
        },
        "zero_liq_eq0": [
            {
                "symbol": r["symbol"].strip(),
                "mint": r["mint"],
                "total_pools": r["total_pools"],
                "burst10m": r["burst10m"],
                "main_vol_share": r["main_vol_share"],
                "side_vol_max": r["side_vol_max"],
            }
            for r in zlp_zero_rows
        ],
        "burst10m_gte2": {
            "count": b10_gte2,
            "denominator": n,
            "pct": round(100.0 * b10_gte2 / n, 2),
        },
        "burst10m_eq1": {
            "count": b10_eq1,
            "denominator": n,
            "pct": round(100.0 * b10_eq1 / n, 2),
        },
        "sentinel_rows": verified_rows,
    }


def calibrate(
    src_path: Path, birth_path: Path | None = None
) -> dict[str, Any]:
    raw = json.loads(src_path.read_text(encoding="utf-8"))
    rows = raw.get("rows", raw.get("tokens", [])) if isinstance(raw, dict) else raw
    if not isinstance(rows, list):
        raise ValueError("Expected list of token score rows")

    sentinels = verify_sentinels(rows)
    total_n = len(rows)

    # Exact Table S1 cohorts matching P1.5 specification
    primary_cohorts = {
        "all": rows,
        "twins": [
            r
            for r in rows
            if r["total_pools"] == 2
            and r["burst10m"] == 2
            and r["zero_liq_pools"] == 1
            and r["ladder_spread"] == 1
            and 8000 <= r["side_vol_max"] <= 15000
            and r["main_vol_share"] >= 0.90
        ],
        "mvs_ge_99": [r for r in rows if r["main_vol_share"] >= 0.99],
        "material_side": [
            r
            for r in rows
            if r["side_vol_max"] >= 100_000
            or (r["main_vol_share"] <= 0.50 and r["total_pools"] >= 5)
        ],
        "xgas_analog": [
            r
            for r in rows
            if r["total_pools"] >= 10
            and r["zero_liq_pools"] >= 5
            and r["burst10m"] >= 3
            and r["side_vol_max"] >= 10_000
        ],
        "majors": [r for r in rows if r["mcap"] >= 50_000_000],
        "burst_heavy": [r for r in rows if r["burst10m"] >= 5],
    }

    # Supplemental diagnostic cohorts for full transparency on template variants
    supplemental_cohorts = {
        "twins_any_mvs": [
            r
            for r in rows
            if r["total_pools"] == 2
            and r["burst10m"] == 2
            and r["zero_liq_pools"] == 1
            and r["ladder_spread"] == 1
            and 8000 <= r["side_vol_max"] <= 15000
        ],
        "total_pools_eq_2_all": [r for r in rows if r["total_pools"] == 2],
        "mvs_ge_95": [r for r in rows if r["main_vol_share"] >= 0.95],
        "svm_zero": [r for r in rows if r["side_vol_max"] == 0],
        "svm_ge_100k_only": [r for r in rows if r["side_vol_max"] >= 100_000],
    }

    cohort_results: dict[str, Any] = {}
    for name, sub in primary_cohorts.items():
        include_members = name in {
            "mvs_ge_99",
            "material_side",
            "xgas_analog",
            "majors",
            "burst_heavy",
        }
        cohort_results[name] = summarize_cohort(
            sub, total_n, include_members=include_members
        )

    supplemental_results = {
        name: summarize_cohort(sub, total_n, include_members=(len(sub) <= 25))
        for name, sub in supplemental_cohorts.items()
    }

    spearman_3, spearman_6 = spearman_matrix(rows, NUMERIC_FIELDS)

    table_s1_labels = [
        ("all", "All scored tokens", "Universe of scored Solana pump.fun tokens"),
        (
            "twins",
            "Twin template (tp=2, b10=2, zlp=1, ls=1, svm 8k to 15k, mvs>=0.90)",
            "Modal dust presence template, not an XGAS rig",
        ),
        (
            "mvs_ge_99",
            "Main volume share >= 0.99",
            "Extra pools carry negligible share of volume",
        ),
        (
            "material_side",
            "Material side volume (svm>=100k or (mvs<=0.50 and tp>=5))",
            "Genuine multi-venue or non-trivial side-pool volume",
        ),
        (
            "xgas_analog",
            "XGAS analog (tp>=10, zlp>=5, b10>=3, svm>=10k)",
            "Only subset combining multi-pool burst, zero-liq count, and >=10k side volume",
        ),
        (
            "majors",
            "Majors (mcap >= 50M)",
            "Established or high-mcap tokens, not launch-moment XGAS",
        ),
        (
            "burst_heavy",
            "Burst heavy (burst10m >= 5)",
            "Highest 10-minute pool birth bursts including Verse (15) and RKC (9)",
        ),
    ]

    table_s1_rows = []
    for key, label, reading in table_s1_labels:
        c = cohort_results[key]
        table_s1_rows.append(
            {
                "cohort_key": key,
                "cohort_label": label,
                "n": c["n"],
                "share_of_201_pct": c["share_of_201_pct"],
                "median_total_pools": c["total_pools_median"],
                "median_burst10m": c["burst10m_median"],
                "median_zero_liq_pools": c["zero_liq_median"],
                "median_main_vol_share": c["mvs_median"],
                "median_side_vol_max": c["svm_median"],
                "reading": reading,
            }
        )

    # Audit of draft blueprint prose note on xgas_analog vs actual computed membership
    xgas_actual_symbols = [r["symbol"].strip() for r in primary_cohorts["xgas_analog"]]
    blueprint_guessed_symbols = [
        "PAID",
        "e/acc",
        "Verse",
        "TROLL",
        "Ban",
        "CATE",
        "ANSEM",
        "Fartcoin",
        "neet",
        "PUMP",
        "jellyjelly",
        "CLAW",
        "Buttcoin",
        "MANIFEST",
        "CHILLGUY",
        "pippin",
        "GOAT",
        "VINE",
        "FWOG",
        "biketyson",
    ]
    by_sym: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_sym.setdefault(r["symbol"].strip(), []).append(r)

    excluded_blueprint_guesses = []
    for sym in blueprint_guessed_symbols:
        if sym in xgas_actual_symbols:
            continue
        sym_rows = by_sym.get(sym, [])
        reasons = []
        for sr in sym_rows:
            fails = []
            if sr["total_pools"] < 10:
                fails.append(f"total_pools={sr['total_pools']}<10")
            if sr["zero_liq_pools"] < 5:
                fails.append(f"zero_liq_pools={sr['zero_liq_pools']}<5")
            if sr["burst10m"] < 3:
                fails.append(f"burst10m={sr['burst10m']}<3")
            if sr["side_vol_max"] < 10_000:
                fails.append(f"side_vol_max={sr['side_vol_max']}<10000")
            reasons.append({"mint": sr["mint"], "failed_conditions": fails})
        excluded_blueprint_guesses.append({"symbol": sym, "rows": reasons})

    result: dict[str, Any] = {
        "schema_version": "1.0.0",
        "dataset_scope": (
            "Descriptive Solana pump.fun pool-shape snapshot calibration from "
            "pumpfun_shape_scores.json. Strictly separate from Robinhood Chain 4663 "
            "empirical claims and Kingmakers Table 1."
        ),
        "source": {
            "filename": src_path.name,
            "sha256": sha256_file(src_path),
            "bytes": src_path.stat().st_size,
        },
        "overclaim_guards": [
            "Do not claim 99% of pump.fun tokens are liquidity rigs.",
            "Do not equate zero_liq_pools >= 1 with manipulation or XGAS-style execution.",
            "Do not treat PUMP, Fartcoin, or TROLL as launch-moment XGAS analogs.",
            "Do not equate burst10m = 2 (the modal twin template) with a multi-pool birth burst.",
            "Do not include Solana pump.fun rows in Robinhood Chain 4663 Table 1.",
            "Do not assert common control, operator identity, or Aguilar linkage from this file.",
        ],
        "sentinels": sentinels,
        "table_s1": table_s1_rows,
        "cohorts": cohort_results,
        "supplemental_cohorts": supplemental_results,
        "spearman": spearman_3,
        "spearman_6dp": spearman_6,
        "xgas_analog_membership_audit": {
            "rule": "total_pools >= 10 AND zero_liq_pools >= 5 AND burst10m >= 3 AND side_vol_max >= 10000",
            "verified_count": len(xgas_actual_symbols),
            "verified_symbols": xgas_actual_symbols,
            "excluded_draft_prose_candidates": excluded_blueprint_guesses,
        },
    }

    if birth_path and birth_path.is_file():
        b_rows = json.loads(birth_path.read_text(encoding="utf-8"))
        pf_mints = {r["mint"] for r in rows}
        b_mints = {r["mint"] for r in b_rows}
        result["birth_shapes_normalized_crosscheck"] = {
            "filename": birth_path.name,
            "sha256": sha256_file(birth_path),
            "n": len(b_rows),
            "unique_mints": len(b_mints),
            "overlap_with_shape_scores": len(pf_mints & b_mints),
            "zl_pools_24h_gte1_count": sum(1 for r in b_rows if r["zl_pools_24h"] >= 1),
            "zl_pools_24h_gte1_pct": round(
                100.0 * sum(1 for r in b_rows if r["zl_pools_24h"] >= 1) / len(b_rows), 2
            ),
            "birth_pools_1h_gte5_count": sum(
                1 for r in b_rows if r["birth_pools_1h"] >= 5
            ),
            "birth_pools_1h_median": float(
                statistics.median([r["birth_pools_1h"] for r in b_rows])
            ),
            "zl_pools_24h_median": float(
                statistics.median([r["zl_pools_24h"] for r in b_rows])
            ),
        }

    return result


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Compute verified calibration statistics from pumpfun_shape_scores.json."
    )
    ap.add_argument("-i", "--input", default=None, help="Path to pumpfun_shape_scores.json")
    ap.add_argument(
        "-b",
        "--birth-input",
        default=None,
        help="Optional path to pumpfun_birth_shapes_normalized.json",
    )
    ap.add_argument(
        "-o",
        "--output",
        default=str(DEFAULT_OUTPUT),
        help="Destination path for JSON output",
    )
    ap.add_argument("-q", "--quiet", action="store_true", help="Suppress stdout summary")
    args = ap.parse_args()

    src_path = resolve_data_file(
        args.input,
        [
            "forensics/pumpfun_shape_scores.json",
            "data/pumpfun_shape_scores.json",
            "pumpfun_shape_scores.json",
        ],
    )

    birth_path: Path | None = None
    try:
        birth_path = resolve_data_file(
            args.birth_input,
            [
                "forensics/pumpfun_birth_shapes_normalized.json",
                "data/pumpfun_birth_shapes_normalized.json",
                "pumpfun_birth_shapes_normalized.json",
            ],
        )
    except FileNotFoundError:
        birth_path = None

    result = calibrate(src_path, birth_path)

    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    if not args.quiet:
        compact = {
            "source_sha256": result["source"]["sha256"],
            "n": result["sentinels"]["n"],
            "zero_liq_gte1": result["sentinels"]["zero_liq_gte1"],
            "burst10m_gte2": result["sentinels"]["burst10m_gte2"],
            "table_s1": result["table_s1"],
            "xgas_analog_verified_symbols": result["xgas_analog_membership_audit"][
                "verified_symbols"
            ],
            "output_path": str(out_path),
        }
        print(json.dumps(compact, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
