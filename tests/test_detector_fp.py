#!/usr/bin/env python3
"""False-positive and true-positive test suite for detection/detector.py.

Runs directly against:
  1. Real Solana snapshot dataset: forensics/pumpfun_shape_scores.json (n=201)
  2. Real Robinhood Chain 4663 cluster datasets:
     - forensics/xgas_pools_classified.json (59 XGAS.DEV pools)
     - forensics/results/high-fee-pool-screen-24h.csv (884 pools, 502 tokens)
     - forensics/results/high-fee-pool-screen-50to70-24h.csv (107 pools)
  3. Unit boundary checks for full 5-indicator launchpad_new scoring and
     infrastructure allowlist exclusion (OKX DexRouter, PositionManager, etc.).

Compatible with both `python3 -m unittest` and `pytest`.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from detection.detector import (  # noqa: E402
    load_rules,
    resolve_file,
    resolve_repo_root,
    score_high_fee_screen_csv,
    score_launchpad_new,
    score_pumpfun_file,
    score_xgas_pools_file,
)


class TestSolanaPumpfunSnapshotFP(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rules = load_rules()
        cls.repo_root = resolve_repo_root()
        cls.pf_path = resolve_file(
            cls.repo_root,
            ["forensics/pumpfun_shape_scores.json", "data/pumpfun_shape_scores.json"],
        )
        cls.result = score_pumpfun_file(cls.pf_path, cls.rules)
        cls.by_mint = {r["mint"]: r for r in cls.result["rows"]}

    def test_universe_size_and_no_alert_or_critical(self) -> None:
        self.assertEqual(self.result["n"], 201)
        self.assertEqual(self.result["label_counts"]["ALERT"], 0)
        self.assertEqual(self.result["label_counts"]["CRITICAL"], 0)
        self.assertEqual(self.result["label_counts"]["WARN"], 7)
        self.assertEqual(self.result["label_counts"]["CLEAR"], 194)

    def test_unavailable_indicators_never_claimed_on_snapshot(self) -> None:
        for row in self.result["rows"]:
            self.assertEqual(row["profile"], "snapshot")
            self.assertEqual(row["chain_scope"], "solana_pumpfun_calibration")
            self.assertIsNone(row["hits"]["I2"])
            self.assertIsNone(row["hits"]["I4"])
            self.assertIsNone(row["hits"]["I5"])
            self.assertEqual(row["statuses"]["I2"], "UNAVAILABLE")
            self.assertEqual(row["statuses"]["I4"], "UNAVAILABLE")
            self.assertEqual(row["statuses"]["I5"], "UNAVAILABLE")
            self.assertLessEqual(row["score"], 2)

    def test_quiet_sentinels_stay_clear(self) -> None:
        for sentinel in self.rules["fp_calibration_sentinels"]["solana_snapshot_must_be_clear"]:
            mint = sentinel["mint"]
            row = self.by_mint[mint]
            self.assertEqual(row["label"], "CLEAR", f"{sentinel['symbol']} must be CLEAR")
            self.assertEqual(row["score"], 0, f"{sentinel['symbol']} expected score 0")

    def test_all_59_strict_twin_template_tokens_stay_clear(self) -> None:
        twins = [
            r
            for r in self.result["rows"]
            if r["telemetry"]["total_pools"] == 2
            and r["telemetry"]["burst10m"] == 2
            and r["telemetry"]["zero_liq_pools"] == 1
            and r["telemetry"]["ladder_spread"] == 1
            and 8000 <= r["telemetry"]["side_vol_max"] <= 15000
            and r["telemetry"]["main_vol_share"] >= 0.90
        ]
        self.assertEqual(len(twins), 59)
        for row in twins:
            self.assertEqual(row["label"], "CLEAR")
            self.assertEqual(row["score"], 0)

    def test_all_11_majors_stay_clear(self) -> None:
        majors = [r for r in self.result["rows"] if r["telemetry"]["mcap"] >= 50_000_000]
        self.assertEqual(len(majors), 11)
        for row in majors:
            self.assertEqual(
                row["label"],
                "CLEAR",
                f"Major {row['symbol']} ({row['mint']}) must not trigger WARN or higher",
            )
            self.assertFalse(row["hits"]["I1"])

    def test_verified_snapshot_warn_set_exact_match(self) -> None:
        expected_warn = set(
            self.rules["fp_calibration_sentinels"]["solana_snapshot_verified_warn_set"]
        )
        got_warn = {r["mint"] for r in self.result["flagged_tokens"]}
        self.assertEqual(got_warn, expected_warn)
        for mint in expected_warn:
            row = self.by_mint[mint]
            self.assertEqual(row["label"], "WARN")
            self.assertEqual(row["score"], 2)
            self.assertTrue(row["hits"]["I1"])
            self.assertTrue(row["hits"]["I3"])


class TestRobinhood4663RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rules = load_rules()
        cls.repo_root = resolve_repo_root()
        cls.xg_path = resolve_file(
            cls.repo_root,
            ["forensics/xgas_pools_classified.json", "data/xgas_pools_classified.json"],
        )
        cls.hf_path = resolve_file(
            cls.repo_root,
            [
                "forensics/results/high-fee-pool-screen-24h.csv",
                "data/results/high-fee-pool-screen-24h.csv",
            ],
        )
        cls.hf50_path = resolve_file(
            cls.repo_root,
            [
                "forensics/results/high-fee-pool-screen-50to70-24h.csv",
                "data/results/high-fee-pool-screen-50to70-24h.csv",
            ],
        )

    def test_real_xgas_pools_classified_fires_i1_i2_without_fabricating_i3_i4_i5(self) -> None:
        res = score_xgas_pools_file(self.xg_path, self.rules)
        self.assertEqual(res["profile"], "launchpad_new")
        self.assertEqual(res["chain_scope"], "robinhood_4663")
        self.assertTrue(res["hits"]["I1"])
        self.assertTrue(res["hits"]["I2"])
        # Pool summary JSON omits sqrtPriceX96, ModifyLiquidity blocks, and USDG fills
        self.assertIsNone(res["hits"]["I3"])
        self.assertEqual(res["statuses"]["I3"], "PARTIAL_NO_PRICE_LADDER")
        self.assertEqual(res["details"]["I3"]["zero_liq_pools"], 43)
        self.assertIsNone(res["hits"]["I4"])
        self.assertIsNone(res["hits"]["I5"])
        self.assertEqual(res["score"], 2)
        self.assertEqual(res["label"], "WARN")
        self.assertEqual(res["details"]["I2"]["count_fee_70_to_99"], 7)

    def test_real_high_fee_screen_24h_flags_bursts_and_keeps_small_tokens_clear(self) -> None:
        res = score_high_fee_screen_csv(self.hf_path, self.rules)
        self.assertEqual(res["distinct_tokens"], 502)
        self.assertEqual(res["label_counts"]["ALERT"], 0)
        self.assertEqual(res["label_counts"]["CRITICAL"], 0)
        by_tok = {r["token"]: r for r in res["rows"]}

        # Top two real multi-pool high-fee burst tokens must trigger I1 + I2 -> WARN
        for burst_tok in (
            "0xafdc93ae51e4d9640534f4e44789561c182cdab9",
            "0x316fa3ab9a8fd8d7567a823dedecf28d9fee2894",
        ):
            self.assertEqual(by_tok[burst_tok]["label"], "WARN")
            self.assertTrue(by_tok[burst_tok]["hits"]["I1"])
            self.assertTrue(by_tok[burst_tok]["hits"]["I2"])

        # All tokens with < 5 pools must remain CLEAR (no false positives on isolated pools)
        small_tokens = [
            r for r in res["rows"] if r["details"]["I1"]["total_side_pools"] < 5
        ]
        self.assertEqual(len(small_tokens), 470)
        for r in small_tokens:
            self.assertEqual(r["label"], "CLEAR")
            self.assertFalse(r["hits"]["I1"])
            self.assertFalse(r["hits"]["I2"])

    def test_real_50to70_screen_never_triggers_70to99_fee_indicator(self) -> None:
        res = score_high_fee_screen_csv(self.hf50_path, self.rules)
        for row in res["rows"]:
            self.assertFalse(row["hits"]["I2"])
            self.assertEqual(row["label"], "CLEAR")


class TestLaunchpadNewBoundariesAndAllowlist(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rules = load_rules()

    def test_full_five_indicator_xgas_documented_profile_reaches_critical(self) -> None:
        # Combines real xgas_pools_classified.json with documented 40-onchain-xgasdev.md
        # observables (17x ladder, 3 JIT ModifyLiquidity pairs <=2 blocks, 19.92 USDG fills)
        t0 = 1790398756
        pools = [
            {
                "pool_id": f"0x{i:064x}",
                "init_ts": t0 + 60 * i,
                "fee": 850000,
                "hook": "00000000",
                "liquidity": 0.0,
            }
            for i in range(12)
        ]
        jit_wallet = "0x3e6bc0ec610a0241e2c63362798885a7d387c99a"
        liq_events = [
            {"pool_id": pools[0]["pool_id"], "block": 72830000, "wallet": jit_wallet, "delta": 1e18},
            {"pool_id": pools[0]["pool_id"], "block": 72830001, "wallet": jit_wallet, "delta": -1e18},
            {"pool_id": pools[1]["pool_id"], "block": 72830010, "wallet": jit_wallet, "delta": 1e18},
            {"pool_id": pools[1]["pool_id"], "block": 72830010, "wallet": jit_wallet, "delta": -1e18},
            {"pool_id": pools[2]["pool_id"], "block": 72830020, "wallet": jit_wallet, "delta": 1e18},
            {"pool_id": pools[2]["pool_id"], "block": 72830022, "wallet": jit_wallet, "delta": -1e18},
        ]
        fills = [
            {"quote_amount": 19.92, "wallet": jit_wallet},
            {"quote_amount": 19.92, "wallet": jit_wallet},
            {"quote_amount": 19.92, "wallet": jit_wallet},
            {"quote_amount": 19.92, "wallet": jit_wallet},
        ]
        res = score_launchpad_new(
            {
                "chain_id": 4663,
                "token": "0x006D2D9e65f847e8B5f5053C9eb3a7824ec7dFa3",
                "token_birth_ts": t0,
                "token_age_days": 0.0,
                "pools": pools,
                "ladder_spread": 17.0,
                "liquidity_events": liq_events,
                "fills": fills,
            },
            self.rules,
        )
        self.assertEqual(res["score"], 5)
        self.assertEqual(res["label"], "CRITICAL")
        self.assertTrue(all(res["hits"][k] is True for k in ("I1", "I2", "I3", "I4", "I5")))

    def test_organic_aged_token_and_normal_launch_stay_clear(self) -> None:
        t0 = 1790000000
        # Organic aged token (14 days old, 20 legitimate 0.3% pools with positive liquidity)
        aged_pools = [
            {
                "pool_id": f"0x{i:064x}",
                "init_ts": t0 + 10 * i,
                "fee": 3000,
                "hook": "00000000",
                "liquidity": 50000.0,
            }
            for i in range(20)
        ]
        aged_res = score_launchpad_new(
            {
                "chain_id": 4663,
                "token": "0x1111111111111111111111111111111111111111",
                "token_birth_ts": t0,
                "token_age_days": 14.0,
                "pools": aged_pools,
                "ladder_spread": 1.02,
                "liquidity_events": [],
                "fills": [
                    {"quote_amount": 12.5},
                    {"quote_amount": 88.1},
                    {"quote_amount": 340.0},
                ],
            },
            self.rules,
        )
        self.assertEqual(aged_res["score"], 0)
        self.assertEqual(aged_res["label"], "CLEAR")

        # Normal fresh launch (2 pools at 0.3% and 1.0% fee, positive liquidity)
        fresh_res = score_launchpad_new(
            {
                "chain_id": 4663,
                "token": "0x2222222222222222222222222222222222222222",
                "token_birth_ts": t0,
                "token_age_days": 0.0,
                "pools": [
                    {"pool_id": "0x" + "a" * 64, "init_ts": t0, "fee": 3000, "hook": "00000000", "liquidity": 12000.0},
                    {"pool_id": "0x" + "b" * 64, "init_ts": t0 + 60, "fee": 10000, "hook": "00000000", "liquidity": 8000.0},
                ],
                "ladder_spread": 1.0,
                "liquidity_events": [],
                "fills": [],
            },
            self.rules,
        )
        self.assertEqual(fresh_res["score"], 0)
        self.assertEqual(fresh_res["label"], "CLEAR")

    def test_infrastructure_allowlist_excluded_from_jit_and_sidepay(self) -> None:
        # PositionManager and OKX DexRouter must never trigger I4 or I5
        pos_mgr = "0x58daec3116aae6D93017bAAea7749052E8a04fA7"
        okx_router = "0x6e2a35a7ad683cf634d91492d73bb7ff774c6919"
        liq_events = [
            {"pool_id": "0x" + "1" * 64, "block": 100, "wallet": pos_mgr, "delta": 1e18},
            {"pool_id": "0x" + "1" * 64, "block": 101, "wallet": pos_mgr, "delta": -1e18},
            {"pool_id": "0x" + "1" * 64, "block": 105, "wallet": pos_mgr, "delta": 1e18},
            {"pool_id": "0x" + "1" * 64, "block": 105, "wallet": pos_mgr, "delta": -1e18},
            {"pool_id": "0x" + "1" * 64, "block": 110, "wallet": pos_mgr, "delta": 1e18},
            {"pool_id": "0x" + "1" * 64, "block": 111, "wallet": pos_mgr, "delta": -1e18},
        ]
        fills = [
            {"quote_amount": 19.92, "wallet": okx_router},
            {"quote_amount": 19.92, "wallet": okx_router},
            {"quote_amount": 19.92, "wallet": okx_router},
            {"quote_amount": 19.92, "wallet": okx_router},
        ]
        res = score_launchpad_new(
            {
                "chain_id": 4663,
                "token": "0x3333333333333333333333333333333333333333",
                "token_birth_ts": 1790000000,
                "token_age_days": 0.0,
                "pools": [],
                "liquidity_events": liq_events,
                "fills": fills,
            },
            self.rules,
        )
        self.assertFalse(res["hits"]["I4"])
        self.assertEqual(res["details"]["I4"]["filtered_infra_events"], 6)
        self.assertFalse(res["hits"]["I5"])
        self.assertEqual(res["details"]["I5"]["filtered_infra_fills"], 4)
        self.assertEqual(res["label"], "CLEAR")


if __name__ == "__main__":
    unittest.main(verbosity=2)
