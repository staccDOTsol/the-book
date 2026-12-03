# Record index

Cold, third-party, re-derivable forensics of launchpad liquidity structure on Robinhood Chain 4663, plus a strictly separated public docket summary of *Aguilar v. Baton Corporation Ltd.* Each file can be read on its own. Each address, block range, dataset path, or docket number is the citation.

This index does not describe the author's own keepers, deployment contracts, or launches. See [`../BOUNDARY.md`](../BOUNDARY.md) and [`../SCOPE.md`](../SCOPE.md).

## Files

| File | Contents | Plane |
|---|---|---|
| [10-scope.md](10-scope.md) | Inclusion and exclusion rules for the cold record | scope |
| [20-litigation.md](20-litigation.md) | *Aguilar v. Baton* (S.D.N.Y. 1:25-cv-00880): verified Dkt. 184 and Dkt. 190 summary (analytical read, not legal advice) | docket |
| [40-onchain-xgasdev.md](40-onchain-xgasdev.md) | XGAS.DEV launch forensics, five observable market-structure indicators, chart `../exhibits/xgasdev_price_bots.png` | evidence |
| [45-attribution-boundary.md](45-attribution-boundary.md) | Ten-row table separating chain, launchpad, public router, third-party EOAs, author, Solana calibration, and litigation | boundary |
| [50-cluster.md](50-cluster.md) | Resident EOA coverage map, Tier A/B funding topology, and 2026-10-03 OKX public-router correction | evidence |
| [55-evidence-tier-rubric.md](55-evidence-tier-rubric.md) | Formal Tier A, Tier A-minus, Tier B, and Tier C common-control rubric and infrastructure allowlist | rubric |
| [60-launch-replay.md](60-launch-replay.md) | LAUNCH pool births, liquidity exits, and bounded print replay | evidence |
| [70-cadence-matrix.md](70-cadence-matrix.md) | 160-cell threshold matrix on a frozen poolset; historical comparison only | evidence |
| [90-high-fee-lp-screen.md](90-high-fee-lp-screen.md) | 884 zero-hook static-fee pools at or above 70%, 24-hour screen | evidence |
| [95-v4-fee-cutoff-sensitivity.md](95-v4-fee-cutoff-sensitivity.md) | 50%, 70%, 90%, and 99% static-fee cutoffs on the same cohort | evidence |
| [120-pons-hook-and-burst-universe.md](120-pons-hook-and-burst-universe.md) | Pons V2 Meme Hook `0xE5e702641Ea86F4ae6cC3cDaeD2B886f976Be044` and burst-universe screen | evidence |
| [190-kingmakers-abstract.md](190-kingmakers-abstract.md) | Kingmakers v2 abstract pin, DOI `10.5281/zenodo.24758966`, and archive commit pins | paper |

Files previously listed as `130`, `140`, `150`, and `160` were author strategy documents (lower-fee LP replay, NOTHINGBURGER models, and the every-launch pool plan). They are not third-party evidence and were removed from this repository.

## Summary

A new token on Robinhood Chain, XGAS.DEV (`0x006D2D9e65f847e8B5f5053C9eb3a7824ec7dFa3`), launched on 2026-09-26 and accumulated 59 classified permissionless Uniswap v4 pools (59 to 65 across launch-window snapshots) within minutes, with static fee tiers of 70% to 98%, a quoted-price ladder built from `Initialize` calls with zero deposited tokens, same-wallet liquidity added and pulled within blocks, and a recurring 19.92 USDG transfer per sampled fill. EOA `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` touched 532 distinct tokens in under 30 days, and `0x7a62a31aa78c330a74d93b25ac7d376139fa4999` touched 201. Touch counts are single-address activity, not a common-control link. Several addresses also used OKX's public DEX Router `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919`; that shared route is not evidence that one operator controls them. All chain 4663 events are checkable from public RPC at `https://rpc.mainnet.chain.robinhood.com`.

Solana `pump.fun` pool-shape scores (`../data/pumpfun_shape_scores.json`) are kept strictly separate from Robinhood Chain 4663 findings and are used only for cross-chain indicator calibration and false-positive testing.

## Fixed contract addresses used across the record (Robinhood Chain 4663)

| Role | Full 20-byte address |
|---|---|
| Pons V2 factory | `0x7eD598BcEf8bd9Edd8C97A195C6d13f40801EC7e` |
| Uniswap v4 PoolManager, chain 4663 | `0x8366a39CC670B4001A1121B8F6A443A643e40951` |
| Uniswap v4 PositionManager, chain 4663 | `0x58daec3116aae6D93017bAAea7749052E8a04fA7` |
| Pons V2 Meme Hook | `0xE5e702641Ea86F4ae6cC3cDaeD2B886f976Be044` |
| OKX public DEX Router (public infrastructure, not a control link) | `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` |
| Relay approval proxy (public infrastructure, not a control link) | `0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE` |
| Permit2 (chain 4663) | `0x000000000022D473030F116dDEE9F6B43aC78BA3` |
| Robinhood WETH | `0x0Bd7D308f8E1639FAb988df18A8011f41EAcAD73` |
| XGAS.DEV token | `0x006D2D9e65f847e8B5f5053C9eb3a7824ec7dFa3` |
| LAUNCH token | `0x6c7c3113bfa9eef3e716a4912d9b0dc47aefe796` |

## How to verify a claim

1. Locate the file in the table above.
2. Locate the full 20-byte address, transaction hash, block range, primary JSON/CSV file, or PACER docket entry.
3. Re-derive from public RPC, primary data files under `data/` and `forensics/results/`, or PACER.
4. Dated corrections remain visible in place; corrections are never silent.
