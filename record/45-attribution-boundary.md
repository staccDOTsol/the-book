# Attribution boundary

One table. Read it before relying on any other file in this record. Analytical read, not legal advice.

The evidence in this repository spans distinct chains, public infrastructure contracts, third-party addresses, author disclosures, and a separate public civil docket. Collapsing rows across this boundary produced the error retracted on 2026-10-03 regarding the OKX public DEX Router. Do not repeat those collapses.

## Ten-row boundary table

| Row | Actor or venue | Chain | What the artifact shows | What it does not show | Controlling files |
|---|---|---|---|---|---|
| 1 | Robinhood Chain (chain ID 4663) | 4663 | Public settlement layer and RPC log source (`https://rpc.mainnet.chain.robinhood.com`, Blockscout `https://robinhoodchain.blockscout.com`) for files 40, 50, 60, 70, 90, 95, and 120 | Does not identify EOA operators. Does not place Robinhood on the *Aguilar* docket | `40-onchain-xgasdev.md`, `50-cluster.md`, `120-pons-hook-and-burst-universe.md` |
| 2 | Pons V2 launchpad | 4663 | Factory `0x7eD598BcEf8bd9Edd8C97A195C6d13f40801EC7e`; curve immutables (`phantomQuote` 1.68 ETH, fee 100 bps, creator tax 200 bps, graduation 4.2 ETH); Meme Hook `0xE5e702641Ea86F4ae6cC3cDaeD2B886f976Be044` | Pons is not the third-party high-fee side-pool operator. Pons hook fees are not outsider LP income | `120-pons-hook-and-burst-universe.md`, `190-kingmakers-abstract.md` |
| 3 | OKX public DEX Router | 4663 (deterministic cross-chain address) | `0x6e2a35a7ad683cf634d91492d73bb7ff774c6919` is listed by OKX as `DexRouter` and labeled so on Robinhood Blockscout; multiple wallets routed swaps through it | Not a private cross-chain helper. Not common control. Router internal transfers can be swap outputs or refunds, not funding from a common controller. Deployer (recorded prefix `eb33b04b`, pending external lookup) is not the owner of callers | `50-cluster.md` (2026-10-03 correction), `40-onchain-xgasdev.md` |
| 4 | Relay approval proxy | Multiple | `0xCcC88a9d1B4ED6b0EABA998850414b24f1c315bE` has verified `RelayApprovalProxyV3` source on Polygon and matching cross-chain deployment | Not an ownership link to pool initiators | `50-cluster.md`, `55-evidence-tier-rubric.md` |
| 5 | Venue gas hot wallet ("refiller") | 4663 | Multi-recipient gas wallet (recorded prefix `53091256`, full 20-byte form pending external `refiller_summary.json` lookup) sent gas top-ups to `3e6b`, `7a62`, and ~20 others among 2,578 recipients in its last 5,000 transfers | Not a shared private operator; analogous to two people using the same bank | `50-cluster.md`, `55-evidence-tier-rubric.md`, `results/resident-addresses.json` |
| 6 | Third-party resident EOAs and XGAS counterparties | 4663 | Verified full addresses in `results/resident-addresses.json`: `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` (532 tokens), `0x7a62a31aa78c330a74d93b25ac7d376139fa4999` (201), `0x62a4ec1fa3f770a13b425b48e0e31e4a5e98bf0c` (22); JIT counterparties `0x05783022615f76de7e887aed81307ae39206aa95` and `0x7af2fda13652abb00e02d1bc655fb3884498ac30` | Not proven to be one person, firm, or single operator (no published Tier A link). Not the author. Not Pons. Not OKX. Not *Aguilar* defendants | `40-onchain-xgasdev.md`, `50-cluster.md`, `55-evidence-tier-rubric.md`, `results/resident-addresses.json` |
| 7 | Kingmakers 259 behavioral cohort | 4663 (Pons) | Behavioral filter: LP actors adding side-pool liquidity on at least 5 distinct first-half Pons launches within 24 hours of launch (frozen 2026-10-13 on the external Kingmakers archive) | Not a proven cartel, firm, or single operator. Not identical to the three XGAS resident EOAs unless an overlap join against the frozen JSON is published | `190-kingmakers-abstract.md`, `55-evidence-tier-rubric.md` |
| 8 | Author (`staccoverflow`) | 4663 and Solana | Owner EOA `0x26e8134ecc3af5cce32f34b03e7bd2f318b25158` and 19 associated contract/token addresses published in `../methods/author_firewall.py` (JESTER, JESTER4, Q / `the-book-q-keeper`, six main-window launches disclosed in Kingmakers Section 11, Section 10 in v1). Zero overlap with XGAS resident addresses | Not a third-party XGAS resident. Author operations were removed from this repository and are never third-party evidence | `../BOUNDARY.md`, `../methods/author_firewall.py` |
| 9 | Solana `pump.fun` calibration dataset | Solana | `../data/pumpfun_shape_scores.json` (201 scored Solana tokens) and `../data/pumpfun_birth_shapes_normalized.json`: descriptive cross-chain calibration for indicator false-positive testing | Different chain, different venue, different actors. Does not enter Robinhood Chain 4663 tables or Kingmakers Table 1. High zero-liquidity share is not 199 XGAS rigs | `../SCOPE.md`, `../data/pumpfun_shape_scores.json` |
| 10 | *Aguilar v. Baton*, No. 1:25-cv-00880 (S.D.N.Y.) | Solana `pump.fun` allegations | Public docket summary: Dkt. 184 (2026-08-31) dismissed gambling predicates, held 18 U.S.C. § 1960 did not proximately cause execution/1% fee losses, and allowed pleading-stage wire-fraud RICO counts for Carnahan and Okafor against Baton, Cohen, Kerler, and Tweedale; Dkt. 190 (2026-10-15) is the Baton Defendants' Answer | This repository is not a filing or brief. No artifact joins Robinhood Chain 4663 EOAs to *Aguilar*. Not legal advice | `20-litigation.md` |

## Forbidden collapses

| Forbidden claim | Why it is prohibited |
|---|---|
| "The author is the XGAS operator" | Row 8 is not Row 6; `../methods/author_firewall.py` confirms zero overlap |
| "The three resident EOAs are one bot or one person" | Row 6 has no published Tier A common-control link |
| "OKX router use proves common ownership" | Row 3 is public infrastructure; retracted 2026-10-03 |
| "Pons runs the high-fee side pools" | Row 2 is the launchpad factory/hook, not Row 6 or Row 7 |
| "Kingmakers 259 are the XGAS three" | Row 7 is a larger behavioral filter; overlap requires joining the frozen list |
| "This record proves the *Aguilar* RICO enterprise" | Row 10 is a Solana civil docket; this record is Robinhood Chain 4663 |
| "532 tokens means every launch on chain 4663" | Row 6 single-address touch count is not a Pons factory census (58,430 main-window launches) |
| "Net USDG near zero means retail was unharmed" | Missing transfers, hedges, and off-venue flows mean closed-book PnL is unidentified |
| "99% zero-liquidity pools on Solana means 199 XGAS rigs" | Row 9 is Solana calibration; modal shape is a two-pool dust template, not XGAS |

## How to cite a finding from this record

Always state the row, the chain, the full 20-byte address (when verified), and the evidence tier.

- **Allowed:** "On Robinhood Chain 4663, EOA `0x3e6bc0ec610a0241e2c63362798885a7d387c99a` touched 532 distinct tokens in under 30 days (Row 6, single-address activity fact, no common-control claim)."
- **Prohibited:** "The industrialized bot operation running every launch on Robinhood is the same operator behind Solana `pump.fun`."
