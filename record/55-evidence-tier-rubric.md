# Evidence tiers for common-control claims on Robinhood Chain 4663

Analytical record, not legal advice. Not a finding that any two addresses share a key, a natural person, or a firm.

## Documented current state

Full 20-byte resident and counterparty addresses verified from primary repository JSONs (`../data/xgas_pools_classified.json`, `../data/xgas_beneficiaries.json`) via `../methods/expand_residents.py` (stored in [`results/resident-addresses.json`](results/resident-addresses.json)):

| Short name | Full 20-byte address | Pools | Initialize calls | Distinct tokens | Net USDG |
|---|---|---:|---:|---:|---:|
| `3e6b` | `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` | 894 | 869 | 532 | +2,713 |
| `7a62` | `0x7a62a31aa78c330a74d93b25ac7d376139fa4999` | 357 | 344 | 201 | +56 |
| `62a4` | `0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c` | 29 | 24 | 22 | +241 |

XGAS.DEV JIT counterparties verified in `../data/xgas_pools_classified.json`:
- `0578`: `0x05783022615f76de7e887aed81307ae39206aa95`
- `7af2`: `0x7af2fda13652abb00e02d1bc655fb3884498ac30`

Published links on the current record, all Tier B or weaker:

1. Shared multi-recipient gas venue (recorded prefix `53091256`, pending external `refiller_summary.json` lookup; 2,578 recipients in its last 5,000 transfers).
2. Shared use of OKX public DexRouter `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919`.
3. Appearance of Relay approval proxy `0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE`.
4. Temporal co-activation on XGAS.DEV and other launches.
5. Similar high-fee, zero-hook, JIT pool-birth shapes.

No Tier A result has been reported for any pair among `{3e6b, 7a62, 62a4, 0578, 7af2}`. Absence of a reported Tier A test is neither proof that a Tier A test would pass nor proof that it would fail. Run `../methods/tier_a_collect.py` read-only against public RPC and report negative results verbatim as negatives (`B_or_none`).

## The rubric

A claim of common control may assert only the highest tier supported by the cited artifact. A Tier B fact may appear alongside a Tier A fact only if explicitly labeled Tier B; silent upgrading is prohibited.

### Tier A: cryptographic or protocol-level identity

| Code | Test | What a positive result means | What it does not mean |
|---|---|---|---|
| A1 | Same EOA is `tx.from` for both addresses' decisive operations, or EIP-7702 delegation bytecode (`0xef0100` prefix) delegates both EOAs to the same private delegate | One signer or shared delegate | Still not a legal name or natural person |
| A2 | ECDSA signature reuse: identical `(r, s)` or repeated nonce `k` proving one key, or identical EIP-712 / Permit signer-owner across operations | One private key | Not motive, not closed PnL |
| A3 | Direct native ETH or ERC-20 transfer with `from` equal to one resident EOA, `to` equal to another resident EOA, `value > 0`, no intermediate contract, and neither side on the infrastructure allowlist | Direct funding edge between two EOAs | Does not automatically establish one operator; could be payment, settlement, or transfer |
| A4 | Same deployer EOA, same private CREATE2 salt family, and matching initcode for private contracts used exclusively by each address | Shared private deployment provenance | Public CREATE2 factories remain Tier B |
| A5 | Single multicall transaction from EOA X internally executes operations attributed to contracts Y and Z with X as inner `msg.sender` | X is the executing caller | Does not retroactively merge independent third-party EOAs |
| A6 | Interleaved nonces under a single authenticated sequencer or builder principal identity, confirmed across two independent sources | One authenticated venue principal | Single-source venue labels can be wrong |

### Tier A-minus: strong funding provenance, not cryptographic

| Code | Test | Limit |
|---|---|---|
| A-1 | A fresh EOA that funded only the resident set, and no unrelated addresses on chain, sent native ETH to two or more residents within a 10-block window | Exclusivity must be verified against the full transfer graph, not a 5,000-tx slice |
| A-2 | One resident deployed a private contract that serves as the sole `tx.origin`-preserving entrypoint used by another resident | Never applies to official PositionManager or PoolManager |

### Tier B: behavioral co-occurrence and shared public infrastructure

| Code | Observation | Explicitly does not prove |
|---|---|---|
| B1 | Both called OKX DexRouter `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` | Common ownership; public router |
| B2 | Both received gas from venue hot wallet (recorded prefix `53091256`) | Common ownership; multi-recipient hot wallet |
| B3 | Both appear in a call path using Relay proxy `0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE` | Common ownership; public proxy |
| B4 | Both used Uniswap v4 PositionManager `0x58daec3116aae6D93017bAAea7749052E8a04fA7` | Anything; default v4 LP path |
| B5 | Same-block or same-token activity | Coordination, shared key, or shared operator |
| B6 | Similar high static fee tiers (70% to 99%) or JIT `+dL` / `-dL` timing | Common owner; independent copybots exist |
| B7 | Similar hook bytecode | Common owner; public forks exist |
| B8 | Large single-address touch counts (532 or 201 distinct tokens) | Group property; touch count is a single-address metric |

### Tier C: retracted or prohibited claims

| Code | Claim | Status |
|---|---|---|
| C1 | "`0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` is a private cross-chain helper" | Retracted 2026-10-03; OKX public DexRouter |
| C2 | "JESTER4 counterparties are the XGAS launch-bundle cohort" | Retracted; author operations removed from cold record |
| C3 | "Author demonstration wallets are the XGAS operators" | Prohibited; author firewall confirms zero overlap |
| C4 | "532 touched tokens means essentially every launch on chain 4663" | Prohibited; Pons emitted 58,430 launches in the Kingmakers main window |
| C5 | "*Aguilar v. Baton* defendants control `3e6b`, `7a62`, or `62a4`" | Unsupported; no artifact in this repository joins chain 4663 to S.D.N.Y. 1:25-cv-00880 |

## Decision rule for prose

| If the artifact is | The sentence may say | The sentence may not say |
|---|---|---|
| Tier A only | "Address X and address Y show a [A-code] link on chain 4663." | "the rig", "the operator", "he", "she", or a natural-person attribution |
| Tier B only | "Address X and address Y both [fact]. That fact is Tier B and does not establish common control." | "the same operator", "the cluster's owner", "one bot army", "quiet cabal" |
| Mixed | Lead with the Tier A statement and explicitly tag the Tier B fact as Tier B. | Silent upgrade of Tier B to Tier A |
| No Tier A test run | "No Tier A test has been reported for this pair." | Prohibited: "clearly the same actor" or "obviously one operator" |

## Kingmakers 259 versus the XGAS resident EOAs

The Kingmakers frozen rig rule is behavioral: an LP actor that added side-pool liquidity on at least five distinct first-half Pons launches within 24 hours of each launch. That rule is Tier B by construction. It does not require and does not establish a Tier A common-control link among the 259 addresses. Whether `0x3e6bc0ec610a0241e2c63362798885a7d387c99a`, `0x7a62a31aa78c330a74d93b25ac7d376139fa4999`, or `0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c` appears in the frozen 259 list is an empirical join against the external `2026-10-13.json` frozen file and must never be asserted without running that join.

## Infrastructure allowlist (never a common-control link)

Any edge passing through these contracts is treated as shared public infrastructure, never as identity or common control:

| Role | Full 20-byte address |
|---|---|
| OKX DexRouter (Robinhood Chain 4663) | `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` |
| Relay approval proxy | `0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE` |
| Uniswap v4 PoolManager | `0x8366a39CC670B4001A1121B8F6A443A643e40951` |
| Uniswap v4 PositionManager | `0x58daec3116aae6D93017bAAea7749052E8a04fA7` |
| Pons V2 factory | `0x7eD598BcEf8bd9Edd8C97A195C6d13f40801EC7e` |
| Pons V2 Meme Hook | `0xE5e702641Ea86F4ae6cC3cDaeD2B886f976Be044` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` |
| Robinhood WETH | `0x0Bd7D308f8E1639FAb988df18A8011f41EAcAD73` |
| Multi-recipient gas venue (refiller) | Pending external scratchpad expansion (recorded prefix `53091256`; see `results/resident-addresses.json`) |
