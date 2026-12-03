# Reproduce and verify the cold record

This repository is designed for deterministic, offline verification of file integrity, address expansion, attribution hygiene, and cross-chain calibration, plus optional read-only public-RPC collection on Robinhood Chain 4663.

## 1. Cold-record hygiene and boundary checks (offline)

Run all fail-closed hygiene and address checks from repository root:

```sh
python3 scripts/lint_cold_record.py
python3 methods/expand_residents.py
python3 methods/author_firewall.py
```

- `scripts/lint_cold_record.py` exits `0` only if no quarantined operator files, unhedged single-operator claims, truncated hex addresses, disallowed prose dashes, or private-data leaks appear in the cold record, and if `record/20-litigation.md` and `record/results/resident-addresses.json` pass structural checks.
- `methods/expand_residents.py` deterministically derives `record/results/resident-addresses.json` from `data/xgas_pools_classified.json`, `data/xgas_beneficiaries.json`, and `data/factory_logs.json`.
- `methods/author_firewall.py` checks case-insensitive 20-byte overlap between published author-operated contracts/EOAs and the cold-record resident addresses (and accepts `--frozen <path>` when testing against an external Kingmakers frozen rig list).

## 2. Read-only forensic screen tests (offline)

```sh
python3 -m unittest discover -s forensics -p "test_*.py" -v
```

## 3. Optional public-RPC Tier A collector (read-only, chain 4663)

No private keys or transaction signing are used. Public RPC endpoint: `https://rpc.mainnet.chain.robinhood.com` (chain ID `4663`, rate-limited; supply a standard browser `User-Agent`).

```sh
RH_RPC=https://rpc.mainnet.chain.robinhood.com \
  python3 methods/tier_a_collect.py --out record/results/tier-a-residents.json
```

Negative Tier A results are recorded verbatim as `B_or_none` and are never upgraded to common-control claims in prose.
