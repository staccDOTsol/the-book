# On-chain forensics: XGAS.DEV launch, 2026-09-26

Evidentiary record of the XGAS.DEV launch on Robinhood Chain (chain ID 4663) and five observable market-structure indicators that allow a third party to test whether the same pool-birth shape appears on other launches. Descriptive detection record, not a build guide. Analytical read, not legal advice.

See [`45-attribution-boundary.md`](45-attribution-boundary.md) and [`55-evidence-tier-rubric.md`](55-evidence-tier-rubric.md) before drawing any inference about controller identity.

## Fixed reference data (Robinhood Chain 4663)

- **Token (real CA):** `0x006D2D9e65f847e8B5f5053C9eb3a7824ec7dFa3`
- **Pons V2 Meme Hook (launch hook):** `0xE5e702641Ea86F4ae6cC3cDaeD2B886f976Be044`
- **Uniswap v4 on chain 4663:** PoolManager `0x8366a39CC670B4001A1121B8F6A443A643e40951`; PositionManager `0x58daec3116aae6D93017bAAea7749052E8a04fA7`
- **Verified Uniswap v4 event topic hashes (keccak256):**
  - `Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)`: `0xdd466e674ea557f56295e2d0218a125ea4b4f0f6f3307b95f85e6110838d6438`
  - `ModifyLiquidity(bytes32,address,int24,int24,int256,bytes32)`: `0xf208f4912782fd25c7f114ca3723a2d5dd6f3bcc3ac8db5af63baa85f711d5ec`
  - `Swap(bytes32,address,int128,int128,uint160,uint128,int24,uint24)`: `0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f`
- **Public RPC:** `https://rpc.mainnet.chain.robinhood.com` (requires a standard browser `User-Agent`; rate-limited)
- **Primary classified pool dataset:** [`../data/xgas_pools_classified.json`](../data/xgas_pools_classified.json) (59 pools) and [`../data/xgas_beneficiaries.json`](../data/xgas_beneficiaries.json)

## Observed price and pool timeline (ETH pool, 1-min, UTC)

- Launch approximately `04:59` UTC; 17,566 swaps recorded from `04:59` to `17:35` UTC.
- **Pre-resident activity (`04:59` to `05:31`):** `$5.5e-5` to `$1.2e-4` (+123%) on organic flow (3,447 swaps).
- **First resident-EOA pool `Initialize` at `05:31`:** by `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` (`3e6b`), 9.8% fee tier, 32 minutes after launch.
- Run-up to peak **`$9.7e-4` at `06:35`**, coinciding with `Initialize` clusters from `0x7a62a31aa78c330a74d93b25ac7d376139fa4999` (`7a62`) and `0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c` (`62a4`).
- **`7a62` (`0x7a62a31aa78c330a74d93b25ac7d376139fa4999`) sells 521k XGAS at `07:34`**, price down 45% off peak.
- Close approximately `$1.69e-4`.
- Chart: [`../exhibits/xgasdev_price_bots.png`](../exhibits/xgasdev_price_bots.png).

## Five observable market-structure indicators

These are observable on-chain regularities written as third-party detection rules, not operating instructions.

1. **AMM-count anomaly near launch (`t` near 0).** Dozens of permissionless Uniswap v4 pools initialized on a token minutes old. On XGAS.DEV: 59 classified pools in `../data/xgas_pools_classified.json` (59 to 65 across broader launch-window snapshots) on the real CA.
2. **High static fee tiers.** Side pools initialized at static fee tiers of 70% to 98% (Uniswap v4 maximum static fee is `1,000,000` = 100%). A buyer routed through such a pool loses most of the input to fees, whereas standard pools typically sit at 0.05% to 1%.
3. **Initialize-without-tokens quoted-price ladder.** `Initialize` writes a `sqrtPriceX96` (a quoted price) with zero tokens deposited. Successive `Initialize` calls at rising prices move the quoted price with no trade touching liquidity. On a sibling USDG pool, the quoted price walked roughly 17x (`05:26` to `06:45` UTC) without trades hitting liquidity.
4. **JIT `+dL` / `-dL` pairing.** `ModifyLiquidity` add and remove by the same wallet inside one block or a few blocks: liquidity present briefly for quoting and then withdrawn.
5. **Fixed side payment per sampled fill.** Sampled fills emitted a constant **19.92 USDG** transfer per fill, indicating an automated constant rather than a floating market outcome.

None of the five fingerprints is a common-control test. They are pool-birth, fee-tier, quote-only, JIT-pairing, and side-payment regularities. Two independent copybots can produce all five. Common-control evidence is graded in [`55-evidence-tier-rubric.md`](55-evidence-tier-rubric.md). Shared use of the OKX public DEX Router `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` is not a sixth fingerprint.

**Correction (2026-10-03):** An earlier sixth item treated `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` as a private cross-chain helper and inferred common control from its use. That inference was wrong. [OKX lists the full address as its public Robinhood DEX Router](https://web3.okx.pro/es-es/onchainos/dev-docs/trade/dex-smart-contract). Shared use of that router is a venue observation, not a detection rule for common ownership. See [the cluster correction](50-cluster.md#public-router-correction-2026-10-03).

## Measured USDG flow and scope limit

Per-token USDG net for the three resident addresses on XGAS.DEV is near zero (see [`50-cluster.md`](50-cluster.md)). They seeded and pulled liquidity to within a few dollars on this token. That is a flow fact on one launch. `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` touched 532 distinct tokens in under 30 days. That is persistence of one EOA, not a census of the Pons factory and not proof that the three resident EOAs share an operator. The five detection rules above are written so a third party can test whether the same pool-birth shape appears on another launch. They are not a finding that one person ran every high-fee pool on chain 4663.

## Data files

Tracked primary datasets in this repository: [`../data/xgas_pools_classified.json`](../data/xgas_pools_classified.json), [`../data/xgas_beneficiaries.json`](../data/xgas_beneficiaries.json), [`../data/factory_logs.json`](../data/factory_logs.json), [`../data/hook_pool_matches.json`](../data/hook_pool_matches.json), and [`results/resident-addresses.json`](results/resident-addresses.json). Larger raw RPC dumps (`xgasdev_real_pools_decoded.json`, `xgasdev_swaps.json`, `xgasdev_overlay.json`, `xgasdev_bot_xfers.json`) are external scratchpad files regenerable from public RPC on chain 4663.
