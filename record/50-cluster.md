# Resident addresses: activity map, evidence tiers, and public-router correction

Who the addresses are, which funding edges are Tier A and which are Tier B, and what the USDG ledger does and does not show. Robinhood Chain (chain ID 4663). Every address below is a public 20-byte on-chain identifier. An address is not a person, a firm, or a litigation target. Common control of the three resident EOAs is not established on the current record. See [`55-evidence-tier-rubric.md`](55-evidence-tier-rubric.md) and [`45-attribution-boundary.md`](45-attribution-boundary.md).

Analytical read, not legal advice.

## Three resident EOAs (activity grid)

Full 42-character addresses verified directly from [`../data/xgas_pools_classified.json`](../data/xgas_pools_classified.json) and [`../data/xgas_beneficiaries.json`](../data/xgas_beneficiaries.json) via [`../methods/expand_residents.py`](../methods/expand_residents.py) (see [`results/resident-addresses.json`](results/resident-addresses.json)):

| Label | Full 20-byte address | Pools | Initialize calls | Distinct tokens touched | Net USDG (all tokens) | XGAS.DEV pools in primary JSON |
|---|---|---:|---:|---:|---:|---:|
| `3e6b` | `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` | 894 | 869 | 532 | +2,713 | 8 |
| `7a62` | `0x7a62a31aa78c330a74d93b25ac7d376139fa4999` | 357 | 344 | 201 | +56 | 11 |
| `62a4` | `0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c` | 29 | 24 | 22 | +241 | 6 |

XGAS.DEV JIT counterparties verified in [`../data/xgas_pools_classified.json`](../data/xgas_pools_classified.json):
- `0578`: `0x05783022615f76de7e887aed81307ae39206aa95` (2 pools on XGAS.DEV)
- `7af2`: `0x7af2fda13652abb00e02d1bc655fb3884498ac30` (1 pool on XGAS.DEV)

**Reading:** `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` initialized or otherwise touched 532 distinct tokens in under 30 days. That count is a single-address activity fact. It is not a census of the Pons factory (Kingmakers counts 58,430 launches in the main window alone and 181,768 in the holdout window), and it is not evidence that `0x7a62a31aa78c330a74d93b25ac7d376139fa4999` or `0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c` shares an owner, a key, or an operator with `0x3e6bc0ec610a0241e2c63362798885a7d387c99a`.

Measured net USDG on the XGAS.DEV sample is near zero for the resident addresses (+2,713, +56, and +241 across all sampled tokens). That is a flow fact on one token and a small multi-token sum. It is not a finding of no profit, no victim, or no manipulation, and it is consistent with either an indexing/presence layer or competing independent copybots. Transfers, hedges, and other venues are missing from this archive, so closed-book PnL is not identified.

## Funding topology, graded by evidence tier

```text
[Tier B: shared venue gas distribution, not a private operator tree]

Upstream funder A (recorded prefix 80bd8d9f6e; full 20-byte address pending external scratchpad lookup)
  sent 2.53 ETH to Funder B (recorded prefix 1786dc58, suffix 9617b6; pending external scratchpad lookup)
Funder B
  sent gas top-ups to Refiller hot wallet (recorded prefix 53091256; pending external scratchpad lookup)
Refiller hot wallet (venue hot wallet: 9,410 ETH, 146,116 txs)
  paid 0.002 to 0.13 ETH gas top-ups
  to 0x7a62a31aa78c330a74d93b25ac7d376139fa4999 (7a62),
     0x3e6bc0ec610a0241e2c63362798885a7d387c99a (3e6b),
  and about 20 other addresses among 2,578 distinct recipients in its last 5,000 transfers.

Edge type: Tier B. Two addresses drawing gas from the same multi-recipient venue hot wallet
is analogous to two people using the same bank. It does not identify a shared private controller.

[Separate recorded Relay path, unlinked without direct transfer proof]

Funding hub 0xcc4bc7882d5ec4a3716e589ab3d816b61ae47a1a (verified in data/xgas_beneficiaries.json)
  bridged 22.5 ETH via Relay solver 0xf70da97812cb96acdf810712aa562db8dfa3dbef (verified in data/xgas_beneficiaries.json)
```

- **Venue gas hot wallet (recorded prefix `53091256`, full address pending external `refiller_summary.json` lookup) is a venue hot wallet, not a shared operator.** Over 9,410 ETH and 146,116 transactions; in its last 5,000 transfers it paid **2,578 distinct recipients** (median 0.017 ETH). Two EOAs drawing gas from it is a Tier B observation, analogous to two people using the same bank. Corrected from the earlier read.
- **Hub `0xcc4bc7882d5ec4a3716e589ab3d816b61ae47a1a` has a recorded Relay funding path through solver `0xf70da97812cb96acdf810712aa562db8dfa3dbef`.** That path requires its own transaction-level comparison before linking distinct pool creators. Only a direct, time-ordered, infrastructure-filtered transfer between specific addresses qualifies as a Tier A3 funding edge; shared use of a public bridge or contract is Tier B.

## Public router correction (2026-10-03)

- **`0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` is OKX's public Robinhood DEX Router**, listed in [OKX's contract directory](https://web3.okx.pro/es-es/onchainos/dev-docs/trade/dex-smart-contract) and identified as `DexRouter` by [Robinhood Blockscout](https://robinhoodchain.blockscout.com/address/0x6e2a35a7ad683cf634d91492d73bb7ff774c6919). Its use by multiple wallets indicates that they traded through the same public venue. Internal transfers from this router can be swap outputs or refunds; they are not, by themselves, direct funding from a common controller.
- The earlier inference that this same-address, cross-chain deployment tied the wallets to one private operator was **wrong** and is formally retracted. Public infrastructure can be deployed deterministically on many chains. Neither use of this router nor its deployer identifies the callers of the router.
- **`0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE` is a Relay approval proxy**, with [verified `RelayApprovalProxyV3` source on Polygon](https://polygonscan.com/address/0xccc88a9d1b4ed6b0eaba998850414b24f1c315be) and the [same public contract labeled on other chains](https://sonicscan.org/address/0xccc88a9d1b4ed6b0eaba998850414b24f1c315be). Its appearance in a hub call path is shared infrastructure, not an ownership link to pool initiators.

## The second hook on XGAS.DEV

- **Hook `0xe337e5c49d852526270876d4e925c530809345c7`** (verified in [`../data/factory_logs.json`](../data/factory_logs.json), deployed by factory `0x6fe03ae78cba2ae3644c3ee3b5eca61d63c6320e`) with creator `0xe1a72d04f750be30492089823187e74cc045c5bc` (tagged `throwaway` in [`../data/xgas_pools_classified.json`](../data/xgas_pools_classified.json)). A second hook operating on XGAS.DEV; its controller is unidentified.

## Third-party records that would test identification, not a filed complaint

Analytical read, not legal advice. This section is not a litigation plan, not a privilege log, and not a representation that any court has authorized discovery or third-party process. *Aguilar v. Baton Corporation Ltd. d/b/a Pump.Fun et al.*, No. 1:25-cv-00880 (S.D.N.Y.), is a Solana `pump.fun` class action (see [`20-litigation.md`](20-litigation.md)). Every address in this file lives on Robinhood Chain 4663. No filing in *Aguilar*, and no transaction in this archive, joins the two ecosystems through a common defendant, a common operator, or a documented bridge path under common control.

If an independent investigator later tests whether any Tier B edge moves to Tier A, the factual tests required are:

1. **Multi-tenant status of the gas venue (recorded prefix `53091256`):** Current evidence (2,578 distinct recipients in 5,000 transfers) indicates a multi-customer hot wallet, not a single-tenant account. KYC behind that wallet is unconfirmed in this archive.
2. **Direct infrastructure-filtered transfers (Tier A3):** Time-ordered, 1-to-1 native ETH or ERC-20 transfers directly between pairs in `{0x3e6bc0ec610a0241e2c63362798885a7d387c99a, 0x7a62a31aa78c330a74d93b25ac7d376139fa4999, 0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c}` that do not pass through `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919`, `0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE`, the gas venue, `0x58daec3116aae6D93017bAAea7749052E8a04fA7`, or `0x8366a39CC670B4001A1121B8F6A443A643e40951` (executable read-only via `../methods/tier_a_collect.py`).
3. **Contract creation provenance (Tier A4):** Creation transactions, deployers, CREATE2 salts, and initcode hashes for any private contract used by those addresses.

The OKX router deployer (recorded prefix `eb33b04b`, pending external lookup) is public-infrastructure provenance, not an owner of the pool initiators. Shared use of `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` is a Tier B venue observation.

## Data files

Tracked primary files in this repository: [`results/resident-addresses.json`](results/resident-addresses.json), [`../data/xgas_pools_classified.json`](../data/xgas_pools_classified.json), [`../data/xgas_beneficiaries.json`](../data/xgas_beneficiaries.json), and [`../data/factory_logs.json`](../data/factory_logs.json). External scratchpad dumps referenced in earlier notes (`cluster_pools.json`, `refiller_txs.json`, `refiller_summary.json`, `cluster_etherscan.json`, `bytecode/raw.json`) are not bundled in this repository; any prefix not yet expanded from local JSONs is explicitly marked `pending_external_scratchpad` in `results/resident-addresses.json`.
