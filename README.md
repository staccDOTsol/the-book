# The Book: cold forensic record and Kingmakers companion archive

Public, third-party, re-derivable record of launchpad bot structure on Robinhood Chain (chain 4663), the companion verification package for the Kingmakers paper (DOI `10.5281/zenodo.24758966`), and a public docket summary of *Aguilar v. Baton Corporation Ltd.*

**Start here:** [`record/00-index.md`](record/00-index.md)  
**Boundary:** [`BOUNDARY.md`](BOUNDARY.md)  
**Scope:** [`SCOPE.md`](SCOPE.md)

Analytical read, not legal advice. This repository is not an operating manual, not a build guide, and not a court filing. It does not contain the author's live keepers, walkers, deployment contracts, or launches.

## What this repository is and is not

Every file under `record/` is written to be read cold by an independent reviewer. Claims about third-party wallets, pools, or docket entries cite explicit addresses, transaction hashes, block ranges, primary data files, or PACER docket numbers.

This repository is not a claim that any on-chain address is a named natural person, firm, or single coordinating operator. It does not join Robinhood Chain 4663 addresses or Pons V2 to *Aguilar v. Baton Corporation Ltd.*, No. 1:25-cv-00880 (S.D.N.Y.), where the author is not a party, counsel, or named witness.

## Findings in the cold record (Robinhood Chain 4663)

### XGAS.DEV launch, Robinhood Chain 4663, 2026-09-26

File: [`record/40-onchain-xgasdev.md`](record/40-onchain-xgasdev.md) | Data: [`data/xgas_pools_classified.json`](data/xgas_pools_classified.json) | Chart: [`exhibits/xgasdev_price_bots.png`](exhibits/xgasdev_price_bots.png)

- First third-party high-fee pool initialized 32 minutes after launch; 59 classified permissionless Uniswap v4 pools in the primary JSON (59 to 65 across broader launch-window snapshots) on a token minutes old (`0x006D2D9e65f847e8B5f5053C9eb3a7824ec7dFa3`).
- Observed side-pool static fee tiers of 70% to 98% on XGAS.DEV (Uniswap v4 maximum fee is `1,000,000` = 100%).
- A quoted-price ladder formed by `Initialize` calls with zero tokens deposited, walking a sibling USDG pool quoted price about 17x with no trade touching liquidity.
- Same-wallet liquidity added and removed within one or a few blocks (JIT `+dL` / `-dL`).
- A constant 19.92 USDG side payment observed on sampled fills.
- Some wallets called OKX's public Robinhood DEX Router at `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919`. Shared use of `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` does not establish a single operator or common control. See [`record/50-cluster.md`](record/50-cluster.md#public-router-correction-2026-10-03).

### Resident addresses and attribution tiers

Files: [`record/50-cluster.md`](record/50-cluster.md), [`record/45-attribution-boundary.md`](record/45-attribution-boundary.md), [`record/55-evidence-tier-rubric.md`](record/55-evidence-tier-rubric.md)

- Three resident EOAs: `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` touched 532 distinct tokens in under a month, `0x7a62a31aa78c330a74d93b25ac7d376139fa4999` touched 201, and `0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c` touched 22.
- Net USDG per token is near zero on the recorded sample. That is single-address persistence plus a small net flow. It is not proof that the three EOAs are one operator, and it is not a closed PnL.
- Full verified 42-character addresses extracted from repo data live in [`record/results/resident-addresses.json`](record/results/resident-addresses.json).

### Strictly separate cross-chain descriptive file (Solana)

Data: [`data/pumpfun_shape_scores.json`](data/pumpfun_shape_scores.json) (SHA-256: `776f0a0814913e3c19f077a55101e5773b7034c8463a9ee37dd1a96269a68cf0`) | Calibration output: [`outputs/pumpfun_calibration_results.json`](outputs/pumpfun_calibration_results.json) | Detection spec: [`detection/SPEC.md`](detection/SPEC.md)

- Pool-count and shape scores for 201 Solana `pump.fun` tokens are stored under `data/` strictly for cross-chain indicator calibration and false-positive testing.
- Verified calibration summary: 199 of 201 tokens (99.00%) have at least one zero-liquidity pool, and 125 of 201 (62.19%) have a 10-minute burst of at least 2 pools. The modal pattern is a two-pool dust template (59 strict twin-template tokens), not an XGAS-style rig; only 11 of 201 (5.47%) satisfy the multi-metric XGAS-analog filter (`total_pools >= 10`, `zero_liq_pools >= 5`, `burst10m >= 3`, `side_vol_max >= 10,000`).
- Solana `pump.fun` scores are separate from Robinhood Chain 4663 empirical findings, do not enter Kingmakers Table 1, and do not establish common operators across chains.

## Kingmakers companion pin

- Paper DOI: [10.5281/zenodo.24758966](https://doi.org/10.5281/zenodo.24758966)
- Abstract and method pin: [`record/190-kingmakers-abstract.md`](record/190-kingmakers-abstract.md)
- Author-address firewall: [`methods/author_firewall.py`](methods/author_firewall.py)
- Note on frozen rig list: the 259-rig frozen JSON (`2026-10-13.json`) is archived on the separate Kingmakers study release (`kingmaker-test`, commits `5311e50` and `9838e55`) and is not fabricated inside this branch.

## The cold record

| File | Contents |
|---|---|
| [`record/00-index.md`](record/00-index.md) | Record index and fixed Robinhood Chain 4663 contract addresses |
| [`record/10-scope.md`](record/10-scope.md) | Inclusion and exclusion rules for the cold record |
| [`record/20-litigation.md`](record/20-litigation.md) | *Aguilar v. Baton* (S.D.N.Y. 1:25-cv-00880): verified Dkt. 184 and Dkt. 190 summary |
| [`record/40-onchain-xgasdev.md`](record/40-onchain-xgasdev.md) | XGAS.DEV launch forensics and five observable market-structure indicators |
| [`record/45-attribution-boundary.md`](record/45-attribution-boundary.md) | Ten-row attribution boundary separating chains, infrastructure, EOAs, author, and litigation |
| [`record/50-cluster.md`](record/50-cluster.md) | Resident EOA coverage grid, Tier A/B funding topology, and 2026-10-03 OKX router correction |
| [`record/55-evidence-tier-rubric.md`](record/55-evidence-tier-rubric.md) | Formal Tier A, Tier A-minus, Tier B, and Tier C common-control rubric |
| [`record/60-launch-replay.md`](record/60-launch-replay.md) | LAUNCH pool births, liquidity exits, and bounded print replay |
| [`record/70-cadence-matrix.md`](record/70-cadence-matrix.md) | Frozen-poolset 24-hour burst cadence matrix |
| [`record/90-high-fee-lp-screen.md`](record/90-high-fee-lp-screen.md) | 24-hour Uniswap v4 zero-hook high-fee LP activity screen |
| [`record/95-v4-fee-cutoff-sensitivity.md`](record/95-v4-fee-cutoff-sensitivity.md) | 50%, 70%, 90%, and 99% static-fee cutoff sensitivity |
| [`record/120-pons-hook-and-burst-universe.md`](record/120-pons-hook-and-burst-universe.md) | Pons V2 Meme Hook identification and burst-universe screen |
| [`record/190-kingmakers-abstract.md`](record/190-kingmakers-abstract.md) | Kingmakers v2 abstract and archive pin |

## Verification and reproducibility

See [`REPRODUCE.md`](REPRODUCE.md), [`MANIFEST.json`](MANIFEST.json), and [`detection/SPEC.md`](detection/SPEC.md). Run the fail-closed cold-record linter, manifest verifier, Solana calibration script, address firewall, and false-positive detector test suite locally:

```sh
python3 scripts/lint_cold_record.py
python3 scripts/verify.py
python3 scripts/calibrate_pumpfun.py
python3 detection/detector.py
python3 methods/expand_residents.py
python3 methods/author_firewall.py
python3 -m unittest discover -s tests -p "test_*.py" -v
python3 -m unittest discover -s forensics -p "test_*.py" -v
```

## License and citation

Cold record text and documentation: CC-BY-4.0. See [`CITATION.cff`](CITATION.cff).

Cite as: Dunn, Jarett. *Kingmakers: Liquidity Rigs and Which Identical Charts Run*. Zenodo, 2026. DOI `10.5281/zenodo.24758966`.
