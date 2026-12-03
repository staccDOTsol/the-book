#!/usr/bin/env python3
"""Deterministically extract full 42-character Ethereum addresses from primary
cold-record JSON datasets and emit record/results/resident-addresses.json.

Fails closed if any locally verifiable address cannot be uniquely resolved to a
42-character 0x-prefixed hex string. Never fabricates missing suffixes for
external-scratchpad addresses not present in this repository.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_FILES = [
    ROOT / "data/xgas_pools_classified.json",
    ROOT / "data/xgas_beneficiaries.json",
    ROOT / "data/factory_logs.json",
    ROOT / "data/hook_pool_matches.json",
]

# Prefixes verified directly inside the tracked primary JSON datasets.
VERIFIED_PREFIXES: dict[str, tuple[str, str]] = {
    "3e6b": ("0x3e6bc0ec", "Resident EOA (532 tokens in 50-cluster.md; 8 XGAS.DEV pools)"),
    "7a62": ("0x7a62a31a", "Resident EOA (201 tokens in 50-cluster.md; 11 XGAS.DEV pools)"),
    "62a4": ("0x62a4ec1f", "Resident EOA (22 tokens in 50-cluster.md; 6 XGAS.DEV pools)"),
    "0578": ("0x05783022", "XGAS.DEV JIT counterparty (2 XGAS.DEV pools)"),
    "7af2": ("0x7af2fda1", "XGAS.DEV JIT counterparty (1 XGAS.DEV pool in xgas_pools_classified.json)"),
    "hub": ("0xcc4bc788", "Recorded Relay funding hub address in xgas_beneficiaries.json"),
    "relay_solver": ("0xf70da978", "Relay solver address in xgas_beneficiaries.json"),
    "second_hook": ("0xe337e5c4", "Second XGAS.DEV hook deployed in factory_logs.json"),
    "second_hook_creator": ("0xe1a72d04", "Deployer of second XGAS.DEV hook in factory_logs.json and xgas_pools_classified.json"),
}

# Fixed public infrastructure and reference contract addresses on Robinhood Chain 4663.
INFRASTRUCTURE_ADDRESSES: dict[str, str] = {
    "okx_dex_router": "0x6e2a35a7ad683cf634d91492d73bb7ff774c6919",
    "relay_approval_proxy": "0xccc88a9d1b4ed6b0eaba998850414b24f1c315be",
    "uniswap_v4_pool_manager": "0x8366a39cc670b4001a1121b8f6a443a643e40951",
    "uniswap_v4_position_manager": "0x58daec3116aae6d93017baaea7749052e8a04fa7",
    "pons_v2_factory": "0x7ed598bcef8bd9edd8c97a195c6d13f40801ec7e",
    "pons_v2_meme_hook": "0xe5e702641ea86f4ae6cc3cdaed2b886f976be044",
    "permit2": "0x000000000022d473030f116ddee9f6b43ac78ba3",
    "robinhood_weth": "0x0bd7d308f8e1639fab988df18a8011f41eacad73",
    "xgas_dev_token": "0x006d2d9e65f847e8b5f5053c9eb3a7824ec7dfa3",
    "launch_token": "0x6c7c3113bfa9eef3e716a4912d9b0dc47aefe796",
}

# External-scratchpad prefixes referenced in 50-cluster.md whose full 20-byte
# strings are not present in this repository's local JSON files. Recorded as
# null rather than invented.
EXTERNAL_SCRATCHPAD_PENDING: dict[str, dict[str, Any]] = {
    "refiller": {
        "address": None,
        "recorded_prefix": "53091256",
        "status": "pending_external_scratchpad",
        "required_source": "refiller_summary.json or Robinhood Chain 4663 RPC/Blockscout",
        "note": "Multi-recipient gas hot wallet (2,578 recipients in last 5,000 transfers); Tier B infrastructure.",
    },
    "funder_a": {
        "address": None,
        "recorded_prefix": "80bd8d9f6e",
        "status": "pending_external_scratchpad",
        "required_source": "cluster_etherscan.json or Robinhood Chain 4663 RPC/Blockscout",
        "note": "Upstream sender of 2.53 ETH in Tier B gas funding chain.",
    },
    "funder_b": {
        "address": None,
        "recorded_prefix": "1786dc58",
        "recorded_suffix": "9617b6",
        "status": "pending_external_scratchpad",
        "required_source": "cluster_etherscan.json or Robinhood Chain 4663 RPC/Blockscout",
        "note": "Intermediate sender to refiller in Tier B gas funding chain.",
    },
    "okx_deployer": {
        "address": None,
        "recorded_prefix": "eb33b04b",
        "status": "pending_external_scratchpad",
        "required_source": "OKX DexRouter creation tx on Robinhood Chain 4663",
        "note": "Public infrastructure deployer; never common-control evidence for router callers.",
    },
}

HEX40_RE = re.compile(r"^0x[0-9a-f]{40}$")
PADDED_TOPIC_RE = re.compile(r"^0x0{24}([0-9a-f]{40})$")


def collect_addresses(obj: Any, source: str, out: dict[str, set[str]]) -> None:
    if isinstance(obj, str):
        s = obj.lower()
        if HEX40_RE.match(s):
            out.setdefault(s, set()).add(source)
        else:
            m = PADDED_TOPIC_RE.match(s)
            if m:
                out.setdefault("0x" + m.group(1), set()).add(source)
    elif isinstance(obj, dict):
        for v in obj.values():
            collect_addresses(v, source, out)
    elif isinstance(obj, list):
        for v in obj:
            collect_addresses(v, source, out)


def main() -> int:
    found: dict[str, set[str]] = {}
    for p in DATA_FILES:
        if not p.exists():
            print(f"ERROR: missing primary data file {p.relative_to(ROOT)}", file=sys.stderr)
            return 1
        data = json.loads(p.read_text(encoding="utf-8"))
        collect_addresses(data, str(p.relative_to(ROOT)), found)

    residents: dict[str, dict[str, Any]] = {}
    for label, (prefix, role) in VERIFIED_PREFIXES.items():
        hits = sorted(addr for addr in found if addr.startswith(prefix.lower()))
        if len(hits) != 1:
            print(
                f"ERROR: expected exactly 1 full 42-char address for {label} ({prefix}), got {hits}",
                file=sys.stderr,
            )
            return 1
        addr = hits[0]
        if not HEX40_RE.match(addr):
            print(f"ERROR: invalid address length/format for {label}: {addr}", file=sys.stderr)
            return 1
        residents[label] = {
            "address": addr,
            "role": role,
            "sources": sorted(found[addr]),
            "status": "verified_from_repo_data",
        }

    for k, addr in INFRASTRUCTURE_ADDRESSES.items():
        if not HEX40_RE.match(addr.lower()):
            print(f"ERROR: invalid infrastructure address for {k}: {addr}", file=sys.stderr)
            return 1

    payload = {
        "chain_id": 4663,
        "network": "Robinhood Chain",
        "generated_by": "methods/expand_residents.py",
        "verified_addresses": residents,
        "infrastructure_allowlist": {k: v.lower() for k, v in INFRASTRUCTURE_ADDRESSES.items()},
        "external_scratchpad_pending": EXTERNAL_SCRATCHPAD_PENDING,
    }

    dest = ROOT / "record/results/resident-addresses.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"expand_residents ok: wrote {len(residents)} verified addresses to {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
