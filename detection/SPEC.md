# Open-Source Launchpad Side-Pool Anomaly Detection Specification (v1.0.0)

## 1. Purpose, Scope, and Epistemic Boundary

This specification formalizes the five observable market-structure indicators documented in `forensics/record/40-onchain-xgasdev.md` and `forensics/record/90-high-fee-lp-screen.md` into a deterministic, open-source rule pack (`detection/rules.json`) and reference Python implementation (`detection/detector.py`).

Hard epistemic boundaries:

1. **Detection, not instruction.** This specification describes passive on-chain indicators for exchanges, wallets, aggregators, and researchers to flag anomalous launchpad side-pool structure. It is not a build guide or trading strategy.
2. **Behavioral score, not attribution.** Firing indicators do not prove common control, common ownership, or operator identity, and this score never establishes common control. Two independent bots or copycats can trigger all five indicators simultaneously. Output is a behavioral risk label (`CLEAR`, `WARN`, `ALERT`, `CRITICAL`), never a legal allegation or subpoena target.
3. **Cross-chain separation.** Robinhood Chain 4663 empirical claims (Uniswap v4 `PoolManager` / Pons V2 launchpad logs) are strictly separated from Solana `pumpfun_shape_scores.json` calibration snapshots. Solana snapshot rows are evaluated exclusively under the restricted `snapshot` profile and never enter Robinhood Chain 4663 tables.
4. **Public infrastructure exclusion.** Shared use of public routers, proxies, and canonical pool contracts is never evidence of coordination. Addresses on the `infrastructure_allowlist` are excluded from LP-actor and fill-actor attribution in `I4` and `I5`.

## 2. Evaluation Profiles

A caller MUST declare one of two profiles. Missing telemetry for an indicator MUST emit `hit = null` (`status = "UNAVAILABLE"` or `"PARTIAL_NO_PRICE_LADDER"`), never a silent guess.

| Profile | Intended Data Source | Available Indicators | Max Score | Max Label |
|---|---|---|---|---|
| `launchpad_new` | Robinhood Chain 4663 (EVM Uniswap v4 pool logs, `ModifyLiquidity` events, fill transfers) | `I1`, `I2`, `I3`, `I4`, `I5` | 5 | `CRITICAL` |
| `snapshot` | Solana `pumpfun_shape_scores.json` aggregate pool-shape snapshots | `I1`, `I3` only (`I2`, `I4`, `I5` unavailable) | 2 | `WARN` |

Because `I2`, `I4`, and `I5` are structurally unavailable on `snapshot`, the maximum possible score for any Solana `pumpfun_shape_scores.json` token is `2` (`WARN`). The detector cannot emit `ALERT` or `CRITICAL` from pool-shape snapshot counts alone.

## 3. The Five Indicators

Each firing indicator contributes weight `1` to the additive score (`0` to `5`). Indicators with `hit = null` contribute `0` and are recorded in `unavailable_indicators`.

### I1: AMM Pool-Count Burst Anomaly (`amm_anomaly`)

Detects rapid proliferation of permissionless side pools near token birth.

- **`launchpad_new` rule:**
  - Exclude the canonical launchpad pool (e.g., Pons V2 Meme Hook `0xE5e702641Ea86F4ae6cC3cDaeD2B886f976Be044` or hook suffix `976be044`).
  - Suppress (`hit = false`) if `token_age_days >= 7` and birth-window timestamps are not being evaluated.
  - Fires (`hit = true`) if `pools_within_60m >= 8` OR (`burst10m >= 5` AND `total_side_pools >= 8`), where `pools_within_60m` counts side pools initialized within 3,600 seconds of the token birth timestamp (or first observed pool timestamp) and `burst10m` is the maximum count of side-pool initializations within any sliding 600-second window.
- **`snapshot` rule:**
  - Fires (`hit = true`) if `burst10m >= 5` AND `zero_liq_pools >= 3`.
  - Calibration note: Requiring `burst10m >= 5` prevents false positives on the modal Solana twin-pool template (`total_pools = 2`, `burst10m = 2`, `zero_liq_pools = 1`) and on aged majors like `PUMP` (`total_pools = 16,128`, `burst10m = 1`).

### I2: Honeypot / Punitive Static Fee Tier (`fee_tier`)

Detects concentration of permissionless zero-hook side pools at static fee tiers far above legitimate AMM ranges (0.05% to 1%, i.e., `500` to `10,000` Uniswap v4 pips where `1,000,000 = 100%`).

- **`launchpad_new` rule:**
  - Evaluated over non-Pons-hook side pools with static fee pips in `[0, 1,000,000)`.
  - Requires `total_side_pools >= 5`.
  - Fires (`hit = true`) if EITHER:
    1. **Bulk extreme-fee clause:** `share_pools_fee_70_to_99 >= 0.50`, where extreme fees are static fees in `[700,000, 1,000,000)` pips (70% to below 100%, matching the 884-pool screen in `forensics/results/high-fee-pool-screen-24h.csv`), OR
    2. **Mixed elevated plus extreme clause:** `count_pools_fee_70_to_99 >= 5` AND `share_pools_fee_gt_1pct >= 0.50` (capturing the mixed structure empirically observed in `forensics/xgas_pools_classified.json`, where across 58 non-Pons side pools out of 59 total pools, 7 of 58, or 12.07%, sit in `[70%, 98%]` and 55 of 58, or 94.83%, exceed 1% static fee, with 41 of 58 at or above 5%).
- **`snapshot` rule:** `UNAVAILABLE` (`hit = null`). Solana `pumpfun_shape_scores.json` does not record static pool fee tiers.

### I3: Zero-Liquidity Quoted Price Ladder (`zero_liq_ladder`)

Detects permissionless pool proliferation with zero deposited liquidity combined with a wide quoted-price ladder across sibling pools.

- **`launchpad_new` rule:**
  - Requires pool liquidity values AND quoted-price telemetry (`ladder_spread` or at least two zero-liquidity pool quoted prices / `sqrt_price_x96` values).
  - If liquidity is present without quoted-price telemetry (for example, `forensics/xgas_pools_classified.json` records `l == 0` on 43 of 59 pools, or 72.88%, but omits per-pool `sqrtPriceX96`), the detector emits `hit = null` with `status = "PARTIAL_NO_PRICE_LADDER"` and reports observed `zero_liq_pools` and `zero_liq_share` without fabricating a ladder ratio.
  - When price telemetry is present, fires (`hit = true`) if `zero_liq_pools >= 5` AND `zero_liq_share >= 0.50` AND `ladder_spread >= 3.0`.
- **`snapshot` rule:**
  - Fires (`hit = true`) if `zero_liq_pools >= 5` AND `ladder_spread >= 3.0`.

### I4: Just-In-Time Liquidity Pairing (`jit_pair`)

Detects same-sender `ModifyLiquidity` add (`liquidity_delta > 0`) and remove (`liquidity_delta < 0`) pairs executed within at most 2 blocks on the same pool.

- **`launchpad_new` rule:**
  - Requires `liquidity_events` list (`pool_id`, `block`, `wallet`, `delta`).
  - Actor is strictly `tx.from`; any event whose `wallet` matches `infrastructure_allowlist` (including Uniswap v4 `PositionManager`, `PoolManager`, OKX `DexRouter`, `RelayApprovalProxyV3`, `Permit2`, or Pons contracts) is discarded before pairing.
  - For each `(pool_id, wallet)` sorted by block, pairs an unmatched positive `delta` with the earliest subsequent negative `delta` satisfying `0 <= remove_block - add_block <= 2`.
  - Fires (`hit = true`) if `jit_pair_count >= 3`.
  - If `liquidity_events` is omitted, emits `hit = null` (`status = "UNAVAILABLE"`).
- **`snapshot` rule:** `UNAVAILABLE` (`hit = null`).

### I5: Machine-Constant Side Payment Per Fill (`side_pay`)

Detects recurring near-constant quote transfers associated with fills (such as the `19.92 USDG` per fill documented in `forensics/record/40-onchain-xgasdev.md`).

- **`launchpad_new` rule:**
  - Requires `fills` list (`quote_amount` > 0, optional `wallet`).
  - Fills attributed solely to an `infrastructure_allowlist` address are excluded.
  - Clusters sorted positive `quote_amount` values using relative tolerance `0.015` (1.5%) around each cluster seed, then computes sample standard deviation and coefficient of variation `cv = stdev / mean` for clusters of size `>= 3`.
  - Fires (`hit = true`) if any cluster has `count >= 3` AND `cv <= 0.01`.
  - If `fills` is omitted, emits `hit = null` (`status = "UNAVAILABLE"`).
- **`snapshot` rule:** `UNAVAILABLE` (`hit = null`).

## 4. Composite Scoring and Severity Labels

| Total Score (`sum(hit is True)`) | Label | Interpretation |
|---|---|---|
| `>= 4` | `CRITICAL` | Strong multi-dimensional match across pool birth, fee/ladder structure, and tx-level execution (`launchpad_new` only) |
| `3` | `ALERT` | Elevated multi-indicator match requiring transaction-level review (`launchpad_new` only) |
| `2` | `WARN` | Two indicators active (maximum achievable severity on `snapshot` profile or pool-only logs without tx-level JIT/fill feeds) |
| `0` or `1` | `CLEAR` | Insufficient evidence of multi-indicator launchpad side-pool anomaly |

## 5. Infrastructure Allowlist (Never a Coordination or Actor Signal)

| Role | Address (Robinhood Chain 4663) |
|---|---|
| OKX DexRouter | `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` |
| RelayApprovalProxyV3 | `0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE` |
| Uniswap v4 PoolManager | `0x8366a39CC670B4001A1121B8F6A443A643e40951` |
| Uniswap v4 PositionManager | `0x58daec3116aae6D93017bAAea7749052E8a04fA7` |
| Pons V2 Factory | `0x7eD598BcEf8bd9Edd8C97A195C6d13f40801EC7e` |
| Pons V2 Meme Hook | `0xE5e702641Ea86F4ae6cC3cDaeD2B886f976Be044` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` |
| Robinhood WETH | `0x0Bd7D308f8E1639FAb988df18A8011f41EAcAD73` |

## 6. Empirical Calibration Against Real Datasets

Verified by running `detection/detector.py` and `tests/test_detector_fp.py` directly against the archived files in `staccDOTsol/the-book`:

1. **Solana `forensics/pumpfun_shape_scores.json` (`snapshot` profile, n = 201):**
   - `CLEAR`: 194 of 201 (96.52%), including `PUMP` (score 0), `WSOS` (score 0), `WADDLESLIV` (score 0), `arc` (score 0), all 59 strict twin-template tokens (100% `CLEAR`), and all 11 majors with `mcap >= 50M` (100% `CLEAR`).
   - `WARN`: 7 of 201 (3.48%): `e/acc`, `Verse`, `COLLECT`, `nub`, `baton`, `MICHI`, and `RKC` (all 7 fire `I1` and `I3`; `I2`, `I4`, `I5` remain `UNAVAILABLE`).
   - `ALERT` and `CRITICAL`: 0 of 201 (0.00%).
2. **Robinhood Chain 4663 `forensics/xgas_pools_classified.json` (`launchpad_new` pool-only adapter, 59 total pools = 1 Pons hook pool + 58 non-Pons side pools):**
   - Fires `I1 = True` (12 non-Pons side pools within 60m of `04:59:16Z`, 13 including the Pons pool; max 10m burst = 11) and `I2 = True` (7 of 58 side pools in `[70%, 98%]`, 55 of 58 side pools > 1% static fee) -> score `2` (`WARN`), with `I3` explicitly reported as `PARTIAL_NO_PRICE_LADDER` (43 of 59 pools, 72.88%, have `l == 0`, no `sqrtPriceX96` field in file) and `I4`/`I5` reported `UNAVAILABLE`.
   - When augmented with the transaction-level observables documented in `forensics/record/40-onchain-xgasdev.md` (17x quoted ladder spread, >= 3 JIT `ModifyLiquidity` pairs within 2 blocks, and recurring `19.92 USDG` side payments), the full `launchpad_new` profile reaches `5/5` (`CRITICAL`).
3. **Robinhood Chain 4663 `forensics/results/high-fee-pool-screen-24h.csv` (`launchpad_new` pool-only adapter, 884 pools across 502 tokens):**
   - Multi-pool high-fee burst tokens (such as `0xafdc93ae51e4d9640534f4e44789561c182cdab9` with 25 pools, 8 within 60m, 100% fee >= 70%, and `0x316fa3ab9a8fd8d7567a823dedecf28d9fee2894` with 13 pools, 12 within 60m, max 10m burst = 5, 100% fee >= 70%) fire `I1 = True` and `I2 = True` (`WARN`).
   - All 470 tokens with fewer than 5 high-fee pools (including all 341 single-pool tokens) remain `CLEAR`.
