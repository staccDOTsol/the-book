#!/usr/bin/env python3
"""Read-only Tier A common-control collector for Robinhood Chain 4663 residents.

Loads verified full 42-character addresses from
record/results/resident-addresses.json. Runs read-only public RPC and
Blockscout queries (no private keys, no signing, no broadcast).

Negative results are emitted verbatim as tier="B_or_none". This script never
upgrades a Tier B observation into a Tier A common-control claim.

Usage:
  RH_RPC=https://rpc.mainnet.chain.robinhood.com \
    python3 methods/tier_a_collect.py --out record/results/tier-a-residents.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "Mozilla/5.0 the-book-tier-a/2.0"

# Verified keccak256 event topics on Uniswap v4 PoolManager (chain 4663).
TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
INITIALIZE_TOPIC = "0xdd466e674ea557f56295e2d0218a125ea4b4f0f6f3307b95f85e6110838d6438"
MODIFY_LIQUIDITY_TOPIC = "0xf208f4912782fd25c7f114ca3723a2d5dd6f3bcc3ac8db5af63baa85f711d5ec"
SWAP_TOPIC = "0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f"


def rpc_call(rpc_url: str, method: str, params: list[Any], retries: int = 5) -> Any:
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode("utf-8")
    for attempt in range(retries):
        req = urllib.request.Request(
            rpc_url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if "error" in data:
                    raise RuntimeError(f"RPC error: {data['error']}")
                return data["result"]
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (2**attempt))


def http_get_json(url: str, params: dict[str, Any] | None = None) -> Any:
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_eip7702(rpc_url: str, addr: str) -> dict[str, Any]:
    code_hex = rpc_call(rpc_url, "eth_getCode", [addr, "latest"])
    raw = bytes.fromhex(code_hex[2:]) if code_hex and code_hex != "0x" else b""
    if len(raw) >= 23 and raw[:3] == bytes.fromhex("ef0100"):
        return {"address": addr, "code_len": len(raw), "eip7702": True, "delegate": "0x" + raw[3:23].hex()}
    return {"address": addr, "code_len": len(raw), "eip7702": False, "delegate": None}


def erc20_direct_edges(rpc_url: str, a: str, b: str, start: int, end: int, step: int = 5000) -> list[dict[str, Any]]:
    a_topic = "0x" + "0" * 24 + a[2:].lower()
    b_topic = "0x" + "0" * 24 + b[2:].lower()
    logs: list[dict[str, Any]] = []
    for frm, to in ((a_topic, b_topic), (b_topic, a_topic)):
        cur = start
        while cur <= end:
            hi = min(cur + step - 1, end)
            res = rpc_call(
                rpc_url,
                "eth_getLogs",
                [{"fromBlock": hex(cur), "toBlock": hex(hi), "topics": [TRANSFER_TOPIC, frm, to]}],
            )
            logs.extend(res or [])
            cur = hi + 1
            time.sleep(0.15)
    return logs


def native_direct_edges(a: str, b: str, start: int) -> list[dict[str, Any]]:
    edges: list[dict[str, Any]] = []
    base = "https://robinhoodchain.blockscout.com/api/v2/addresses/{}/transactions"
    for sender, receiver in ((a, b), (b, a)):
        params: dict[str, Any] = {"filter": "from", "items_count": 50}
        while True:
            payload = http_get_json(base.format(sender), params)
            items = payload.get("items", [])
            for item in items:
                to_obj = item.get("to") or {}
                to_hash = (to_obj.get("hash") or "").lower()
                val_raw = item.get("value", "0")
                try:
                    val_int = int(val_raw, 16) if isinstance(val_raw, str) and val_raw.startswith("0x") else int(val_raw or 0)
                except ValueError:
                    val_int = 0
                if to_hash == receiver.lower() and val_int > 0:
                    edges.append(
                        {
                            "from": sender,
                            "to": receiver,
                            "hash": item.get("hash"),
                            "value_wei": val_int,
                            "block": item.get("block_number"),
                            "timestamp": item.get("timestamp"),
                        }
                    )
            if items and int(items[-1].get("block_number") or 0) < start:
                break
            nxt = payload.get("next_page_params")
            if not nxt:
                break
            params = dict(nxt)
            params["filter"] = "from"
    return edges


def load_residents() -> tuple[dict[str, str], set[str]]:
    path = ROOT / "record/results/resident-addresses.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    target_keys = ("3e6b", "7a62", "62a4", "0578", "7af2")
    residents: dict[str, str] = {}
    for k in target_keys:
        entry = data["verified_addresses"].get(k, {})
        addr = entry.get("address")
        if not addr or len(addr) != 42:
            raise SystemExit(f"Missing verified 42-char address for {k} in {path}")
        residents[k] = addr.lower()
    infra = {v.lower() for v in data.get("infrastructure_allowlist", {}).values()}
    return residents, infra


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only Tier A collector for Robinhood Chain 4663 residents.")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--start-block", type=int, default=62_231_755)
    ap.add_argument("--end-block", type=int, default=87_700_165)
    args = ap.parse_args()

    residents, infra = load_residents()
    rpc_url = os.environ.get("RH_RPC", "https://rpc.mainnet.chain.robinhood.com")
    chain_id = int(rpc_call(rpc_url, "eth_chainId", []), 16)
    if chain_id != 4663:
        raise SystemExit(f"Expected chain_id 4663, got {chain_id}")

    delegations = {k: check_eip7702(rpc_url, a) for k, a in residents.items()}
    pairs = []
    for (na, aa), (nb, ab) in itertools.combinations(residents.items(), 2):
        tier_a_hits: list[dict[str, Any]] = []
        if delegations[na]["eip7702"] and delegations[nb]["eip7702"] and delegations[na]["delegate"] == delegations[nb]["delegate"]:
            tier_a_hits.append({"code": "A1", "delegate": delegations[na]["delegate"]})

        native = native_direct_edges(aa, ab, args.start_block)
        clean_native = [e for e in native if e["from"] not in infra and e["to"] not in infra]
        if clean_native:
            tier_a_hits.append({"code": "A3", "kind": "native", "count": len(clean_native)})

        erc20 = erc20_direct_edges(rpc_url, aa, ab, args.start_block, args.end_block)
        clean_erc20 = [l for l in erc20 if (l.get("address") or "").lower() not in infra]
        if clean_erc20:
            tier_a_hits.append({"code": "A3", "kind": "erc20", "count": len(clean_erc20)})

        pairs.append(
            {
                "pair": [na, nb],
                "addresses": [aa, ab],
                "tier": "A" if tier_a_hits else "B_or_none",
                "tier_a_hits": tier_a_hits,
                "native_direct_clean_count": len(clean_native),
                "erc20_direct_clean_count": len(clean_erc20),
            }
        )

    out = {
        "chain_id": chain_id,
        "start_block": args.start_block,
        "end_block": args.end_block,
        "residents": residents,
        "infrastructure_allowlist": sorted(infra),
        "delegations": delegations,
        "pairs": pairs,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
