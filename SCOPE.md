# Scope of the cold record

Analytical read, not legal advice. This file defines the exact inclusion and exclusion boundaries of `staccDOTsol/the-book` and mirrors `record/10-scope.md`.

## Included (in scope)

1. **Robinhood Chain (chain ID 4663) third-party on-chain forensics:**
   - XGAS.DEV launch forensics on 2026-09-26 (`record/40-onchain-xgasdev.md`, `data/xgas_pools_classified.json`, `data/xgas_beneficiaries.json`, `exhibits/xgasdev_price_bots.png`).
   - Resident address coverage map, Tier A / Tier B funding topology, and the 2026-10-03 OKX public DexRouter correction (`record/50-cluster.md`, `record/45-attribution-boundary.md`, `record/55-evidence-tier-rubric.md`, `record/results/resident-addresses.json`).
   - LAUNCH pool-birth timing and bounded print replay on 2026-10-03 (`record/60-launch-replay.md`).
   - 24-hour pool-burst cadence matrix (`record/70-cadence-matrix.md`), high-fee Uniswap v4 LP screens and cutoff sensitivity (`record/90-high-fee-lp-screen.md`, `record/95-v4-fee-cutoff-sensitivity.md`), and Pons V2 Meme Hook identification (`record/120-pons-hook-and-burst-universe.md`, `data/factory_logs.json`, `data/hook_pool_matches.json`).
   - Kingmakers v2 abstract pin and companion verification methods (`record/190-kingmakers-abstract.md`, `methods/`, `scripts/`).
2. **Solana `pump.fun` descriptive shape calibration (strictly segregated):**
   - `data/pumpfun_shape_scores.json` and `data/pumpfun_birth_shapes_normalized.json` provide descriptive calibration metrics across 201 scored Solana `pump.fun` tokens.
   - These Solana files are used solely to calibrate cross-chain structural shape indicators and guard against false positives. They do not enter Robinhood Chain 4663 estimators or Kingmakers Table 1, and they are not cross-chain evidence of a common operator.
3. **Public civil docket summary (strictly segregated):**
   - `record/20-litigation.md` summarizes verified primary PACER filings in *Aguilar v. Baton Corporation Ltd. d/b/a Pump.Fun et al.*, No. 1:25-cv-00880 (S.D.N.Y.), including Dkt. 184 (2026-08-31) and Dkt. 190 (2026-10-15).
   - That litigation concerns alleged Solana `pump.fun` conduct. Nothing in this repository joins Robinhood Chain 4663 addresses, Pons V2, or OKX infrastructure to that docket.

## Excluded (out of scope and not third-party evidence)

- Author-controlled launches, including the six main-window Pons launches disclosed in the Kingmakers paper.
- Author-controlled keepers, routers, and tokens listed in `methods/author_firewall.py` (including Q / `the-book-q-keeper`, JESTER, JESTER4, NOTHINGBURGER, EXPOSE, `flybook`, and `launch_cursor`).
- Counterfactual strategy backtests, trading guides, or execution scripts removed in the cold-record split (see `BOUNDARY.md`).
- Any claim that a public on-chain address in `record/` identifies a named natural person, company, cartel, or RICO defendant.
- Any personal identifying information (phone numbers, residential addresses, private third-party details), private keys, seed phrases, credentials, or unrelated publicity plans.

## Evidentiary standard

Every address cited in `record/` is an on-chain identifier, not a natural person. Common-control statements must satisfy the tier rubric in `record/55-evidence-tier-rubric.md`. Unverified external-scratchpad prefixes are never silently fabricated into 42-character strings; verified addresses are extracted deterministically by `methods/expand_residents.py`.
