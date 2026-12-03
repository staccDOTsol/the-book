#!/usr/bin/env python3
"""Published author-address firewall for staccDOTsol/the-book and Kingmakers.

Matching is case-insensitive on full 20-byte (42-character) addresses.
Verifies zero overlap between disclosed author-operated addresses and the
third-party resident addresses in record/results/resident-addresses.json
(and optionally an external Kingmakers frozen rig JSON passed via --frozen).

Read-only. Never reads private keys, seeds, or environment credentials.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEX40_RE = re.compile(r"^0x[0-9a-f]{40}$")

# Disclosed author-operated addresses on Robinhood Chain 4663 removed from this
# cold-record tree during the P0 separation (from former REVELATIONS.md,
# JESTER4.md, jester2-loop.sh, and forensics/launch_cursor/live-deployment.md).
AUTHOR_OPERATED_ADDRESSES: dict[str, str] = {
    "staccoverflow_owner_eoa": "0x26e8134ecc3af5cce32f34b03e7bd2f318b25158",
    "q_corrected_token": "0x623b5374c4cb838da24ee9f48f08664337936a06",
    "q_superseded_token_v1": "0x0e34d0792032ffc54c058751cf048da347193472",
    "q_superseded_unlaunched": "0xa4054a5bfd747fcdac0aecb1380c4edbfccc912b",
    "hookless_lp_executor": "0x42287032a1994a77caf22c2a3e7eaa98fd05a315",
    "position_inspector": "0xffbc7a0bc356d85e5196de34d00e3555c24f1124",
    "price_guard": "0x9755b28b7f69b105599691e220da7a7f582faf07",
    "settlement_router": "0x94af2c81c7b2520146652d69171bbbf4892d8116",
    "q_usdg_v3_pool": "0xbe8dc1ef3f78b00050247267619517a1d22d1589",
    "q_usdg_bootstrap_orchestrator": "0x88c20e286e5b12fa4e7ffe71559bde03140d7f98",
    "price_configurator": "0xa52da6820d7289ab4673d86b82f89f9db7c0957f",
    "exit_configurator": "0x4f9543ea44fa2f925d7c74f3367711b5894708d6",
    "wizards_fanout": "0x1b88a6c6516fd2918905186f21bb9f5caa1a15c8",
    "orchestrator_v7": "0x895887ab3c8b93d5a087a1dd8c9756b56dc9ffc0",
    "jester_token": "0x2fc40cad97217ed3c2fdf911faa6aa3f503bfdd5",
    "jester_pons_curve": "0x261654f35fd7b4b7f9edaf400a8c8924584da578",
    "jester_desk": "0xba85ec82cd97300312d95e430d2c6ee729cea0bb",
    "jester_claim": "0xd3afeb2a57f70ef218aa82451c51b2fb0416ac9e",
    "jester4_token": "0xf23b20b7db023ca94f1274927fbf9ff64aa6ec76",
    "jester4_curve": "0xc4717d9d0a88a73d2ea697b2534be0c83da9bf3d",
}

# Note: Kingmakers v1 Section 10 references 49 author-associated addresses
# screened on the external kingmaker-test archive. Only addresses verified in
# this repository's split history are listed above; additional archived author
# addresses may be supplied via --extra-author-list when checking frozen lists.


def norm_set(addrs: list[str]) -> set[str]:
    out = set()
    for a in addrs:
        al = a.strip().lower()
        if not HEX40_RE.match(al):
            raise ValueError(f"invalid 20-byte hex address: {a!r}")
        out.add(al)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify author-address firewall separation.")
    ap.add_argument("--frozen", type=Path, default=None, help="Optional Kingmakers frozen JSON path.")
    ap.add_argument(
        "--extra-author-list",
        type=Path,
        default=None,
        help="Optional newline-delimited file of additional archived author addresses.",
    )
    args = ap.parse_args()

    firewall = norm_set(list(AUTHOR_OPERATED_ADDRESSES.values()))
    if args.extra_author_list is not None:
        lines = [
            line.strip()
            for line in args.extra_author_list.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        firewall |= norm_set(lines)

    res_path = ROOT / "record/results/resident-addresses.json"
    if not res_path.exists():
        print(f"ERROR: missing {res_path.relative_to(ROOT)}; run methods/expand_residents.py first", file=sys.stderr)
        return 1

    res_data = json.loads(res_path.read_text(encoding="utf-8"))
    resident_addrs = {
        k: v["address"].lower()
        for k, v in res_data.get("verified_addresses", {}).items()
        if v.get("address")
    }
    res_overlap = sorted(set(resident_addrs.values()) & firewall)
    if res_overlap:
        print(f"FIREWALL FAILURE: overlap with cold-record resident addresses: {res_overlap}", file=sys.stderr)
        return 1

    pools_path = ROOT / "data/xgas_pools_classified.json"
    pools = json.loads(pools_path.read_text(encoding="utf-8"))
    pool_creators = {p["creator"].lower() for p in pools if p.get("creator")}
    pool_overlap = sorted(pool_creators & firewall)
    if pool_overlap:
        print(f"FIREWALL FAILURE: overlap with XGAS.DEV pool creators: {pool_overlap}", file=sys.stderr)
        return 1

    report = {
        "firewall_address_count": len(firewall),
        "resident_address_count": len(resident_addrs),
        "xgas_pool_creator_count": len(pool_creators),
        "resident_overlap": res_overlap,
        "xgas_creator_overlap": pool_overlap,
        "frozen_overlap": None,
    }

    if args.frozen is not None:
        frozen = json.loads(args.frozen.read_text(encoding="utf-8"))
        rigs = {a.lower() for a in frozen.get("rigs", [])}
        frozen_overlap = sorted(rigs & firewall)
        report["frozen_overlap"] = frozen_overlap
        if frozen_overlap:
            print(f"FIREWALL WARNING: overlap with frozen rig list: {frozen_overlap}", file=sys.stderr)
            return 1

    print(json.dumps(report, indent=2))
    print("author firewall ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
