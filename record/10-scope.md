# Scope of the cold record

Analytical read, not legal advice. This file mirrors [`../SCOPE.md`](../SCOPE.md) inside the `record/` tree.

This record is limited to third-party on-chain events on public Robinhood Chain 4663 logs, a strictly segregated descriptive Solana `pump.fun` pool-shape calibration dataset (`../data/pumpfun_shape_scores.json`), and a strictly segregated public docket summary of *Aguilar v. Baton Corporation Ltd.*, No. 1:25-cv-00880 (S.D.N.Y.).

## Included

- XGAS.DEV launch forensics, 2026-09-26 (`40-onchain-xgasdev.md`, `../data/xgas_pools_classified.json`, `../data/xgas_beneficiaries.json`).
- Resident EOA map, Tier A / Tier B funding topology, verified full 42-character addresses, and the 2026-10-03 OKX public router correction (`50-cluster.md`, `45-attribution-boundary.md`, `55-evidence-tier-rubric.md`, `results/resident-addresses.json`).
- LAUNCH pool-birth replay (`60-launch-replay.md`).
- 24-hour pool-burst cadence matrix (`70-cadence-matrix.md`).
- High-fee Uniswap v4 LP screens and cutoff sensitivity (`90-high-fee-lp-screen.md`, `95-v4-fee-cutoff-sensitivity.md`).
- Pons V2 Meme Hook identification (`120-pons-hook-and-burst-universe.md`, `../data/factory_logs.json`, `../data/hook_pool_matches.json`).
- Public docket posture in *Aguilar v. Baton* (`20-litigation.md`), strictly separate from Robinhood Chain 4663 findings.
- Kingmakers v2 abstract pin and companion verification methods (`190-kingmakers-abstract.md`, `../methods/`, `../scripts/`).
- Descriptive Solana `pump.fun` pool-shape scores (`../data/pumpfun_shape_scores.json`), used solely for cross-chain indicator calibration and false-positive guardrails.

## Excluded, and not evidence

- Author launches, including the six main-window Pons launches disclosed in the Kingmakers paper.
- Author keepers, contracts, and wallets listed in `../methods/author_firewall.py` (including Q / `the-book-q-keeper`, JESTER, JESTER4, NOTHINGBURGER, EXPOSE, `flybook`, and `launch_cursor`).
- Author strategy plans previously numbered `130`, `140`, `150`, and `160`.
- Any claim that a public address in `record/` identifies a named natural person, firm, cartel, or RICO defendant.
- Any mixing of Solana `pump.fun` shape-score calibration rows into Robinhood Chain 4663 empirical claims or Kingmakers Table 1.

Every address in this record is an on-chain identifier. No file in `record/` identifies a natural person as the controller of any third-party address.
