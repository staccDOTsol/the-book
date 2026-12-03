#!/usr/bin/env python3
"""Open-source 5-indicator launchpad side-pool anomaly detector.

Implements detection/SPEC.md and detection/rules.json using Python stdlib only.
Outputs behavioral market-structure risk scores (CLEAR, WARN, ALERT, CRITICAL).
Never asserts common control, operator identity, or legal liability.
Strictly separates Robinhood Chain 4663 (launchpad_new profile) from Solana
pumpfun_shape_scores.json calibration (snapshot profile).

Usage:
  python3 detection/detector.py [-R REPO_ROOT] [-o OUTPUT_JSON]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DETECTION_DIR = Path(__file__).resolve().parent
BASE_DIR = DETECTION_DIR.parent
DEFAULT_RULES_PATH = DETECTION_DIR / "rules.json"
DEFAULT_BOOK_REPO = Path(
    "/Users/stacc/.gemini/antigravity/brain/"
    "0abd1755-833f-4037-990e-57813fecde2b/scratch/the-book_repo"
)
PONS_HOOK_ADDR = "0xe5e702641ea86f4ae6cc3cdaed2b886f976be044"
PONS_HOOK_SUFFIX = "976be044"


def load_rules(path: Path = DEFAULT_RULES_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def resolve_repo_root(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    candidates: list[Path] = []
    env_root = os.environ.get("THE_BOOK_ROOT")
    if env_root:
        candidates.append(Path(env_root).expanduser().resolve())
    candidates.extend([BASE_DIR, BASE_DIR.parent, DEFAULT_BOOK_REPO])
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
    raise FileNotFoundError(
        f"Could not locate repo data files under {[str(c) for c in candidates]}"
    )


def resolve_file(repo_root: Path, candidates: list[str]) -> Path:
    for rel in candidates:
        p = repo_root / rel
        if p.is_file():
            return p
    raise FileNotFoundError(f"None of {candidates} found under {repo_root}")


def label_from_score(score: int, rules: dict[str, Any]) -> str:
    th = rules["score_thresholds"]
    if score >= th["critical_gte"]:
        return "CRITICAL"
    if score >= th["alert_gte"]:
        return "ALERT"
    if score >= th["warn_gte"]:
        return "WARN"
    return "CLEAR"


def is_pons_hook(hook: Any) -> bool:
    if not isinstance(hook, str):
        return False
    h = hook.strip().lower()
    return h == PONS_HOOK_ADDR or h == PONS_HOOK_SUFFIX or h.endswith(PONS_HOOK_SUFFIX)


def compute_max_window_burst(timestamps: list[int], window_seconds: int = 600) -> int:
    if not timestamps:
        return 0
    ts = sorted(timestamps)
    best = 0
    j = 0
    for i, start in enumerate(ts):
        while j < len(ts) and ts[j] <= start + window_seconds:
            j += 1
        best = max(best, j - i)
    return best


def score_snapshot_row(
    row: dict[str, Any], rules: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Score one Solana pumpfun_shape_scores.json row under the snapshot profile.

    I2, I4, and I5 are structurally unavailable on snapshot rows (hit=None) and
    cannot fire. Maximum possible score is 2 (WARN).
    """
    if rules is None:
        rules = load_rules()
    ind = rules["indicators"]

    b10 = int(row.get("burst10m", 0))
    zlp = int(row.get("zero_liq_pools", 0))
    ls = float(row.get("ladder_spread", 0.0))

    i1_cfg = ind["I1"]["snapshot"]
    i1_hit = bool(b10 >= i1_cfg["burst10m_gte"] and zlp >= i1_cfg["zero_liq_pools_gte"])

    i3_cfg = ind["I3"]["snapshot"]
    i3_hit = bool(zlp >= i3_cfg["zero_liq_pools_gte"] and ls >= i3_cfg["ladder_spread_gte"])

    hits: dict[str, bool | None] = {
        "I1": i1_hit,
        "I2": None,
        "I3": i3_hit,
        "I4": None,
        "I5": None,
    }
    statuses = {
        "I1": "EVALUATED",
        "I2": "UNAVAILABLE",
        "I3": "EVALUATED",
        "I4": "UNAVAILABLE",
        "I5": "UNAVAILABLE",
    }
    score = sum(1 for v in hits.values() if v is True)
    label = label_from_score(score, rules)

    return {
        "profile": "snapshot",
        "chain_scope": "solana_pumpfun_calibration",
        "symbol": str(row.get("symbol", "")).strip(),
        "mint": row.get("mint"),
        "hits": hits,
        "statuses": statuses,
        "available_indicators": ["I1", "I3"],
        "unavailable_indicators": ["I2", "I4", "I5"],
        "score": score,
        "max_possible_score": 2,
        "label": label,
        "telemetry": {
            "total_pools": row.get("total_pools"),
            "burst10m": b10,
            "zero_liq_pools": zlp,
            "ladder_spread": ls,
            "main_vol_share": row.get("main_vol_share"),
            "side_vol_max": row.get("side_vol_max"),
            "mcap": row.get("mcap"),
        },
    }


def score_pumpfun_file(
    path: Path, rules: dict[str, Any] | None = None
) -> dict[str, Any]:
    if rules is None:
        rules = load_rules()
    raw = json.loads(path.read_text(encoding="utf-8"))
    rows = raw.get("rows", raw.get("tokens", [])) if isinstance(raw, dict) else raw
    scored = [score_snapshot_row(r, rules) for r in rows]
    labels = dict(Counter(r["label"] for r in scored))
    warn_rows = [r for r in scored if r["label"] != "CLEAR"]
    return {
        "profile": "snapshot",
        "chain_scope": "solana_pumpfun_calibration",
        "source": path.name,
        "n": len(scored),
        "label_counts": {
            "CLEAR": labels.get("CLEAR", 0),
            "WARN": labels.get("WARN", 0),
            "ALERT": labels.get("ALERT", 0),
            "CRITICAL": labels.get("CRITICAL", 0),
        },
        "indicator_hit_counts": {
            ind_id: sum(1 for r in scored if r["hits"][ind_id] is True)
            for ind_id in ("I1", "I2", "I3", "I4", "I5")
        },
        "flagged_tokens": [
            {
                "symbol": r["symbol"],
                "mint": r["mint"],
                "score": r["score"],
                "label": r["label"],
                "hits": r["hits"],
            }
            for r in warn_rows
        ],
        "rows": scored,
    }


def _evaluate_i4_jit(
    liquidity_events: list[dict[str, Any]] | None,
    allowlist: set[str],
    cfg: dict[str, Any],
) -> tuple[bool | None, str, dict[str, Any]]:
    if liquidity_events is None:
        return None, "UNAVAILABLE", {"jit_pair_count": None, "filtered_infra_events": 0}

    max_gap = int(cfg["same_sender_add_remove_blocks_lte"])
    min_pairs = int(cfg["min_pairs"])

    grouped: dict[tuple[str, str], list[tuple[int, int, float]]] = defaultdict(list)
    filtered_infra = 0
    for idx, ev in enumerate(liquidity_events):
        wallet = str(ev.get("wallet", "")).strip().lower()
        if not wallet or wallet in allowlist:
            filtered_infra += 1
            continue
        pool_id = str(ev.get("pool_id", "")).strip().lower()
        block = int(ev["block"])
        delta = float(ev["delta"])
        if delta == 0.0:
            continue
        # Order adds before removes within the same block
        order_key = 0 if delta > 0 else 1
        grouped[(pool_id, wallet)].append((block, order_key, delta))

    jit_pairs = 0
    for events in grouped.values():
        events.sort(key=lambda t: (t[0], t[1]))
        open_adds: list[int] = []
        for block, _, delta in events:
            if delta > 0:
                open_adds.append(block)
            else:
                # Match against the earliest open add within max_gap blocks
                matched_idx = None
                for i, add_block in enumerate(open_adds):
                    if 0 <= block - add_block <= max_gap:
                        matched_idx = i
                        break
                if matched_idx is not None:
                    open_adds.pop(matched_idx)
                    jit_pairs += 1

    return (
        jit_pairs >= min_pairs,
        "EVALUATED",
        {
            "jit_pair_count": jit_pairs,
            "min_pairs": min_pairs,
            "max_block_gap": max_gap,
            "filtered_infra_events": filtered_infra,
        },
    )


def _evaluate_i5_side_pay(
    fills: list[dict[str, Any]] | None,
    allowlist: set[str],
    cfg: dict[str, Any],
) -> tuple[bool | None, str, dict[str, Any]]:
    if fills is None:
        return None, "UNAVAILABLE", {"best_cluster_count": None, "best_cluster_cv": None}

    min_fills = int(cfg["min_fills"])
    rel_tol = float(cfg["cluster_rel_tol"])
    cv_lte = float(cfg["cv_lte"])

    amounts: list[float] = []
    filtered_infra = 0
    for fl in fills:
        wallet = fl.get("wallet")
        if isinstance(wallet, str) and wallet.strip().lower() in allowlist:
            filtered_infra += 1
            continue
        amt = float(fl.get("quote_amount", 0.0))
        if amt > 0.0:
            amounts.append(amt)

    amounts.sort()
    clusters: list[list[float]] = []
    for val in amounts:
        if not clusters:
            clusters.append([val])
            continue
        seed = clusters[-1][0]
        if seed > 0 and abs(val - seed) / seed <= rel_tol:
            clusters[-1].append(val)
        else:
            clusters.append([val])

    best_count = 0
    best_cv: float | None = None
    best_mean: float | None = None
    hit = False
    for cl in clusters:
        if len(cl) < min_fills:
            continue
        mean_val = statistics.mean(cl)
        if mean_val <= 0:
            continue
        stdev_val = statistics.stdev(cl) if len(cl) > 1 else 0.0
        cv = stdev_val / mean_val
        if len(cl) > best_count or (len(cl) == best_count and (best_cv is None or cv < best_cv)):
            best_count = len(cl)
            best_cv = round(cv, 6)
            best_mean = round(mean_val, 6)
        if cv <= cv_lte:
            hit = True

    return (
        hit,
        "EVALUATED",
        {
            "valid_fills": len(amounts),
            "filtered_infra_fills": filtered_infra,
            "best_cluster_count": best_count,
            "best_cluster_mean": best_mean,
            "best_cluster_cv": best_cv,
            "cv_threshold": cv_lte,
        },
    )


def score_launchpad_new(
    payload: dict[str, Any], rules: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Score a Robinhood Chain 4663 / EVM token under the launchpad_new profile."""
    if rules is None:
        rules = load_rules()

    ind = rules["indicators"]
    allowlist = {a.lower() for a in rules.get("infrastructure_allowlist", [])}

    raw_pools = list(payload.get("pools", []))
    side_pools = [p for p in raw_pools if not is_pons_hook(p.get("hook"))]

    hits: dict[str, bool | None] = {}
    statuses: dict[str, str] = {}
    details: dict[str, Any] = {}

    # I1: AMM pool-count burst anomaly near token birth
    i1_cfg = ind["I1"]["launchpad_new"]
    age_days = payload.get("token_age_days")
    init_ts_list = [int(p["init_ts"]) for p in side_pools if p.get("init_ts") is not None]
    if age_days is not None and float(age_days) >= float(i1_cfg["quiet_if_age_days_gte"]):
        hits["I1"] = False
        statuses["I1"] = "EVALUATED_AGED_SUPPRESSED"
        details["I1"] = {
            "total_side_pools": len(side_pools),
            "token_age_days": float(age_days),
            "suppressed_reason": "token_age_days >= quiet_if_age_days_gte",
        }
    elif init_ts_list:
        t0 = (
            int(payload["token_birth_ts"])
            if payload.get("token_birth_ts") is not None
            else min(init_ts_list)
        )
        pools_within_60m = sum(1 for ts in init_ts_list if ts <= t0 + 3600)
        burst10m = compute_max_window_burst(init_ts_list, 600)
        i1_hit = bool(
            pools_within_60m >= i1_cfg["pools_within_60m_gte"]
            or (
                burst10m >= i1_cfg["burst10m_gte"]
                and len(side_pools) >= i1_cfg["min_side_pools_for_burst10m"]
            )
        )
        hits["I1"] = i1_hit
        statuses["I1"] = "EVALUATED"
        details["I1"] = {
            "total_side_pools": len(side_pools),
            "pools_within_60m": pools_within_60m,
            "burst10m": burst10m,
            "t0": t0,
        }
    else:
        hits["I1"] = None
        statuses["I1"] = "UNAVAILABLE"
        details["I1"] = {"total_side_pools": len(side_pools), "note": "missing init_ts"}

    # I2: Punitive static fee tiers
    i2_cfg = ind["I2"]["launchpad_new"]
    fee_pools = [p for p in side_pools if p.get("fee") is not None]
    if fee_pools:
        n_fp = len(fee_pools)
        cnt_extreme = sum(
            1
            for p in fee_pools
            if i2_cfg["extreme_fee_pips_min"]
            <= int(p["fee"])
            < i2_cfg["extreme_fee_pips_max_exclusive"]
        )
        cnt_elevated = sum(
            1 for p in fee_pools if int(p["fee"]) > i2_cfg["elevated_fee_pips_gt"]
        )
        share_extreme = cnt_extreme / n_fp
        share_elevated = cnt_elevated / n_fp
        i2_hit = bool(
            n_fp >= i2_cfg["min_side_pools"]
            and (
                share_extreme >= i2_cfg["bulk_extreme_share_gte"]
                or (
                    cnt_extreme >= i2_cfg["mixed_extreme_count_gte"]
                    and share_elevated >= i2_cfg["mixed_elevated_share_gte"]
                )
            )
        )
        hits["I2"] = i2_hit
        statuses["I2"] = "EVALUATED"
        details["I2"] = {
            "side_pools_with_fee": n_fp,
            "count_fee_70_to_99": cnt_extreme,
            "share_fee_70_to_99": round(share_extreme, 4),
            "count_fee_gt_1pct": cnt_elevated,
            "share_fee_gt_1pct": round(share_elevated, 4),
        }
    else:
        hits["I2"] = None
        statuses["I2"] = "UNAVAILABLE"
        details["I2"] = {"note": "missing pool fee telemetry"}

    # I3: Zero-liquidity pool proliferation + quoted price ladder
    i3_cfg = ind["I3"]["launchpad_new"]
    liq_pools = [p for p in raw_pools if p.get("liquidity") is not None]
    if not liq_pools:
        hits["I3"] = None
        statuses["I3"] = "UNAVAILABLE"
        details["I3"] = {"note": "missing pool liquidity telemetry"}
    else:
        zero_liq = [p for p in liq_pools if float(p["liquidity"]) == 0.0]
        zlp_count = len(zero_liq)
        zlp_share = zlp_count / len(liq_pools)

        ladder_spread: float | None = None
        if payload.get("ladder_spread") is not None:
            ladder_spread = float(payload["ladder_spread"])
        else:
            prices: list[float] = []
            for p in zero_liq:
                if p.get("price") is not None and float(p["price"]) > 0:
                    prices.append(float(p["price"]))
                elif p.get("sqrt_price_x96") is not None:
                    sp = int(p["sqrt_price_x96"])
                    if sp > 0:
                        prices.append((sp / float(1 << 96)) ** 2)
            if len(prices) >= 2 and min(prices) > 0:
                ladder_spread = max(prices) / min(prices)

        if ladder_spread is None:
            hits["I3"] = None
            statuses["I3"] = "PARTIAL_NO_PRICE_LADDER"
            details["I3"] = {
                "pools_with_liquidity": len(liq_pools),
                "zero_liq_pools": zlp_count,
                "zero_liq_share": round(zlp_share, 4),
                "ladder_spread": None,
                "note": "zero-liquidity count observed without quoted price ladder telemetry",
            }
        else:
            i3_hit = bool(
                zlp_count >= i3_cfg["zero_liq_pools_gte"]
                and zlp_share >= i3_cfg["zero_liq_share_gte"]
                and ladder_spread >= i3_cfg["ladder_spread_gte"]
            )
            hits["I3"] = i3_hit
            statuses["I3"] = "EVALUATED"
            details["I3"] = {
                "pools_with_liquidity": len(liq_pools),
                "zero_liq_pools": zlp_count,
                "zero_liq_share": round(zlp_share, 4),
                "ladder_spread": round(ladder_spread, 4),
            }

    # I4: Same-sender JIT +dL / -dL pairing
    i4_hit, i4_status, i4_det = _evaluate_i4_jit(
        payload.get("liquidity_events"), allowlist, ind["I4"]["launchpad_new"]
    )
    hits["I4"] = i4_hit
    statuses["I4"] = i4_status
    details["I4"] = i4_det

    # I5: Machine-constant side payment per fill
    i5_hit, i5_status, i5_det = _evaluate_i5_side_pay(
        payload.get("fills"), allowlist, ind["I5"]["launchpad_new"]
    )
    hits["I5"] = i5_hit
    statuses["I5"] = i5_status
    details["I5"] = i5_det

    available = [k for k in ("I1", "I2", "I3", "I4", "I5") if hits[k] is not None]
    unavailable = [k for k in ("I1", "I2", "I3", "I4", "I5") if hits[k] is None]
    score = sum(1 for v in hits.values() if v is True)
    label = label_from_score(score, rules)

    return {
        "profile": "launchpad_new",
        "chain_scope": "robinhood_4663",
        "chain_id": payload.get("chain_id", 4663),
        "token": payload.get("token"),
        "hits": hits,
        "statuses": statuses,
        "available_indicators": available,
        "unavailable_indicators": unavailable,
        "score": score,
        "max_possible_score": len(available),
        "label": label,
        "details": details,
    }


def _hms_to_unix_2026_09_26(hms: str) -> int:
    dt = datetime.strptime(f"2026-09-26T{hms}", "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc
    )
    return int(dt.timestamp())


def score_xgas_pools_file(
    path: Path, rules: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Run launchpad_new pool-level detection directly on forensics/xgas_pools_classified.json."""
    rows = json.loads(path.read_text(encoding="utf-8"))
    pools = []
    pons_ts: int | None = None
    for r in rows:
        ts = _hms_to_unix_2026_09_26(r["time"])
        if is_pons_hook(r.get("hook")) and pons_ts is None:
            pons_ts = ts
        pools.append(
            {
                "pool_id": r["pool"],
                "init_ts": ts,
                "fee": int(r["fee"]),
                "hook": r["hook"],
                "liquidity": float(r["l"]),
                "creator": r["creator"],
            }
        )
    payload = {
        "chain_id": 4663,
        "token": "0x006D2D9e65f847e8B5f5053C9eb3a7824ec7dFa3",
        "token_birth_ts": pons_ts if pons_ts is not None else min(p["init_ts"] for p in pools),
        "token_age_days": 0.0,
        "pools": pools,
        "liquidity_events": None,
        "fills": None,
    }
    res = score_launchpad_new(payload, rules)
    res["source"] = path.name
    return res


def score_high_fee_screen_csv(
    path: Path, rules: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Run launchpad_new pool-level detection per token on high-fee-pool-screen CSV."""
    if rules is None:
        rules = load_rules()
    by_token: dict[str, list[dict[str, Any]]] = defaultdict(list)
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            tok = row["token"].strip().lower()
            ts = int(
                datetime.fromisoformat(row["birthTimeUtc"].replace("Z", "+00:00")).timestamp()
            )
            by_token[tok].append(
                {
                    "pool_id": row["poolId"],
                    "init_ts": ts,
                    "fee": int(row["feePips"]),
                    "hook": row.get("hooks", "0x0000000000000000000000000000000000000000"),
                    "liquidity": None,
                }
            )

    scored = []
    for tok, pools in sorted(by_token.items()):
        payload = {
            "chain_id": 4663,
            "token": tok,
            "token_birth_ts": min(p["init_ts"] for p in pools),
            "token_age_days": 0.0,
            "pools": pools,
            "liquidity_events": None,
            "fills": None,
        }
        scored.append(score_launchpad_new(payload, rules))

    labels = dict(Counter(r["label"] for r in scored))
    flagged = [r for r in scored if r["label"] != "CLEAR"]
    return {
        "profile": "launchpad_new",
        "chain_scope": "robinhood_4663",
        "source": path.name,
        "distinct_tokens": len(scored),
        "label_counts": {
            "CLEAR": labels.get("CLEAR", 0),
            "WARN": labels.get("WARN", 0),
            "ALERT": labels.get("ALERT", 0),
            "CRITICAL": labels.get("CRITICAL", 0),
        },
        "flagged_tokens": [
            {
                "token": r["token"],
                "score": r["score"],
                "label": r["label"],
                "hits": r["hits"],
                "side_pools": r["details"]["I1"]["total_side_pools"],
                "pools_within_60m": r["details"]["I1"]["pools_within_60m"],
            }
            for r in flagged
        ],
        "rows": scored,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Run the 5-indicator anomaly detector against real repo datasets."
    )
    ap.add_argument("-R", "--repo-root", default=None, help="Path to the-book repo root")
    ap.add_argument("-o", "--out", default=None, help="Optional JSON output report path")
    args = ap.parse_args()

    rules = load_rules()
    repo_root = resolve_repo_root(args.repo_root)

    pf_path = resolve_file(
        repo_root,
        ["forensics/pumpfun_shape_scores.json", "data/pumpfun_shape_scores.json"],
    )
    xg_path = resolve_file(
        repo_root,
        ["forensics/xgas_pools_classified.json", "data/xgas_pools_classified.json"],
    )
    hf_path = resolve_file(
        repo_root,
        [
            "forensics/results/high-fee-pool-screen-24h.csv",
            "data/results/high-fee-pool-screen-24h.csv",
        ],
    )

    pf_res = score_pumpfun_file(pf_path, rules)
    xg_res = score_xgas_pools_file(xg_path, rules)
    hf_res = score_high_fee_screen_csv(hf_path, rules)

    summary = {
        "spec_version": rules["spec_version"],
        "repo_root": str(repo_root),
        "solana_pumpfun_snapshot": {
            "source": pf_res["source"],
            "n": pf_res["n"],
            "label_counts": pf_res["label_counts"],
            "indicator_hit_counts": pf_res["indicator_hit_counts"],
            "flagged_tokens": pf_res["flagged_tokens"],
        },
        "robinhood_4663_xgas_pools_classified": {
            "source": xg_res["source"],
            "token": xg_res["token"],
            "score": xg_res["score"],
            "label": xg_res["label"],
            "hits": xg_res["hits"],
            "statuses": xg_res["statuses"],
            "details": xg_res["details"],
        },
        "robinhood_4663_high_fee_screen_24h": {
            "source": hf_res["source"],
            "distinct_tokens": hf_res["distinct_tokens"],
            "label_counts": hf_res["label_counts"],
            "flagged_tokens": hf_res["flagged_tokens"],
        },
    }

    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
