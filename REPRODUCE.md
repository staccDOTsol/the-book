# Reproduce and verify the cold record

This repository is designed for deterministic, offline verification of file integrity, address expansion, attribution hygiene, and cross-chain calibration, plus optional read-only public-RPC collection on Robinhood Chain 4663.

## 1. Cold-record hygiene, manifest verification, and calibration checks (offline)

Run all fail-closed hygiene, schema, manifest, calibration, and detector checks from repository root:

```sh
python3 scripts/lint_cold_record.py
python3 scripts/verify.py -o outputs/verify_report.json
python3 scripts/calibrate_pumpfun.py -o outputs/pumpfun_calibration_results.json
python3 detection/detector.py -o outputs/detector_summary.json
python3 methods/expand_residents.py
python3 methods/author_firewall.py
shasum -a 256 -c data/SHA256SUMS
```

- `scripts/lint_cold_record.py` exits `0` only if no quarantined operator files, unhedged single-operator claims, truncated hex addresses, disallowed prose dashes, broken local links, or private-data leaks appear in the cold record, and if `record/20-litigation.md` and `record/results/resident-addresses.json` pass structural checks.
- `scripts/verify.py` validates `MANIFEST.json` against `schemas/manifest.schema.json` and checks SHA-256 digests, Draft 2020-12 JSON schemas (`schemas/*.json`), locked metrics, and resident/infrastructure crosswalks across all cold-record datasets (exit `0` pass, `1` required check failure, `2` manifest/schema error).
- `scripts/calibrate_pumpfun.py` computes exact descriptive calibration metrics from `data/pumpfun_shape_scores.json` and `data/pumpfun_birth_shapes_normalized.json` (Solana calibration only; strictly separate from Robinhood Chain 4663 findings).
- `detection/detector.py` evaluates the five-indicator anomaly specification (`detection/SPEC.md`, `detection/rules.json`) against real Solana snapshot and Robinhood Chain 4663 datasets without fabricating unavailable indicators.
- `methods/expand_residents.py` deterministically derives `record/results/resident-addresses.json` from `data/xgas_pools_classified.json`, `data/xgas_beneficiaries.json`, and `data/factory_logs.json`.
- `methods/author_firewall.py` checks case-insensitive 20-byte overlap between published author-operated contracts/EOAs and the cold-record resident addresses (and accepts `--frozen <path>` when testing against an external Kingmakers frozen rig list).

## 2. False-positive detector and forensic screen test suites (offline)

```sh
python3 -m unittest discover -s tests -p "test_*.py" -v
python3 -m unittest discover -s forensics -p "test_*.py" -v
```

## 3. Optional public-RPC Tier A collector (read-only, chain 4663)

No private keys or transaction signing are used. Public RPC endpoint: `https://rpc.mainnet.chain.robinhood.com` (chain ID `4663`, rate-limited; supply a standard browser `User-Agent`).

```sh
RH_RPC=https://rpc.mainnet.chain.robinhood.com \
  python3 methods/tier_a_collect.py --out record/results/tier-a-residents.json
```

Negative Tier A results are recorded verbatim as `B_or_none` and are never upgraded to common-control claims in prose.
