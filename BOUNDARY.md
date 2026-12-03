# Boundary between the cold record and author operations

This repository, `staccDOTsol/the-book`, is the public cold evidentiary record companion to the Kingmakers paper (DOI `10.5281/zenodo.24758966`) and for the XGAS.DEV and related public on-chain screens on Robinhood Chain (chain ID 4663).

Analytical read, not legal advice. This file is not a brief, a pleading, or a submission to any court.

## What is in this repository

- Cold third-party on-chain forensics of launchpad pool-birth and liquidity structure on Robinhood Chain 4663 (`record/40-onchain-xgasdev.md`, `record/50-cluster.md`, `record/60-launch-replay.md`, `record/70-cadence-matrix.md`, `record/90-high-fee-lp-screen.md`, `record/95-v4-fee-cutoff-sensitivity.md`, `record/120-pons-hook-and-burst-universe.md`).
- Attribution and evidentiary-tier rules (`record/45-attribution-boundary.md`, `record/55-evidence-tier-rubric.md`, `SCOPE.md`, `record/10-scope.md`).
- Public docket summary of *Aguilar v. Baton Corporation Ltd.*, No. 1:25-cv-00880 (S.D.N.Y.) (`record/20-litigation.md`), kept strictly separate from Robinhood Chain 4663 findings.
- Primary cold datasets (`data/*.json`, `forensics/results/*`), read-only screening scripts (`forensics/*.py`), verification and lint tooling (`scripts/`, `methods/`), and cold visual exhibit (`exhibits/xgasdev_price_bots.png`).
- A separate descriptive Solana `pump.fun` pool-shape calibration file (`data/pumpfun_shape_scores.json`), strictly segregated from Robinhood Chain 4663 empirical claims.

## What is not in this repository

Author-operated launches, keepers, signing scripts, deployment contracts, wallets, Solana theatrical reproductions, JESTER and JESTER4 systems, NOTHINGBURGER strategy models, `flybook` self-serve walkers, and the Hookless Pons X/Q launch cursor (Fly app `the-book-q-keeper`, corrected Q token at `0x623B5374c4CB838DA24EE9F48F08664337936a06`). Specifically, the following paths were removed from this public branch in the cold-record separation commit:

- Root operator documents and contracts: `DEMO.md`, `REVELATIONS.md`, `JESTER4.md`, `SESSION_STATE.md`, `Desk.sol`, `Orchestrator.sol`, `TestBench.sol`, `jester2-loop.sh`, `flybook/`, `assets/`.
- Author demonstration exhibits: `exhibits/1.jpeg`, `exhibits/2.jpeg`.
- Author execution directories: `forensics/launch_cursor/`, `forensics/book/`, `forensics/therig-src/`, `forensics/requirements-cranker.txt`.
- Author strategy plans and counterfactual trading models: `forensics/record/130-lower-fee-burst-lp-replay.md`, `140-nothingburger-two-fee-arb-model.md`, `150-nothingburger-counterfactual-replay.md`, `160-pons-every-launch-pool-plan.md`, and the companion `nothingburger_*` and `pons_arb_*` scripts and outputs.

Public git history is not rewritten to conceal the separation; the separation commit itself documents the boundary. Those removed materials are not evidence of third-party structure, are not detection rules, and are not an operating recipe for the third-party activity recorded in `record/40-onchain-xgasdev.md`.

## Why the split exists

An evidentiary record of third-party on-chain addresses cannot share a working tree with live execution systems or strategy playbooks that perform acts in the same mechanical class. In the Kingmakers paper, the behavioral rig rule defines a rig as an LP actor that added side-pool liquidity on at least five distinct first-half Pons launches within 24 hours of each launch. A live keeper that opens hookless X/Q pools on queued Pons launches operates in an overlapping mechanical class and went live on 3 October 2026 inside the Kingmakers main window. Keeping both in one tree invites misreading author activity as third-party evidence or treating the author as a studied third-party operator.

The split, the explicit scope rules in `SCOPE.md`, the attribution boundary in `record/45-attribution-boundary.md`, the Tier A / Tier B rubric in `record/55-evidence-tier-rubric.md`, and the published address firewall in `methods/author_firewall.py` establish a verifiable separation.

## Detection, not instruction

Files under `record/`, `methods/`, `scripts/`, and `forensics/` describe observed third-party events, read-only public-RPC collection, and fail-closed verification rules. They do not instruct a reader how to deploy or operate a rig, keeper, walker, or launch cursor.

## Citation of author operations

If a reviewer, researcher, journalist, or court requires disclosure of the author's own on-chain activity, that activity is disclosed in Kingmakers Section 11 (Section 10 in v1) and itemized in the address firewall in `methods/author_firewall.py`. Author operations are never cited as corroboration of any third-party finding in `record/`.
