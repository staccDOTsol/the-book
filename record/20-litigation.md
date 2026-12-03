# Litigation: Aguilar v. Baton Corporation Ltd.

Analytical read, not legal advice. This file summarizes primary public docket entries in a Solana `pump.fun` putative class action in the Southern District of New York. It is not a brief, not a legal opinion, not a prediction of liability, and not a submission to any court. Nothing in this file joins *Aguilar v. Baton* to Robinhood Chain 4663, Pons V2, XGAS.DEV, LAUNCH, OKX infrastructure, or any third-party address recorded in `40-onchain-xgasdev.md` and `50-cluster.md`. The author of this repository is not a party, not counsel, and not a named witness in this case.

All factual descriptions of plaintiffs' claims below describe what the complaint alleges at the pleading stage; a motion-to-dismiss ruling accepts well-pleaded allegations as true solely for Rule 12(b)(6) testing and makes no factual findings after discovery or trial.

**Case:** *Diego Aguilar, Kendall Carnahan, and Michael Okafor, on behalf of themselves and all others similarly situated v. Baton Corporation Ltd., d/b/a Pump.Fun, et al.*, No. 1:25-cv-00880-CM-BCM (S.D.N.Y.)  
**Judge:** Senior United States District Judge Colleen McMahon  
**Plaintiffs' counsel:** Burwick Law  
**Defense counsel (per Dkt. 190):** Brown Rudnick LLP (for Baton Corporation Ltd.); Cahill Gordon & Reindel LLP (for Alon Cohen, Dylan Kerler, and Noah Bernhard Hugo Tweedale)  
**Author of this repository:** not a party

## Verified posture timeline

| Date | Event | Docket |
|---|---|---|
| 2025-01-30 | Initial complaint filed (noted in Dkt. 184 p. 78) | [1] |
| 2026-01-08 | Second Amended Consolidated Class Action Complaint ("SAC", 653 numbered allegations noted in Dkt. 184 p. 77 n.8 and p. 78) | [129] |
| 2026 | Amended RICO Case Statement (47 pages, cited in Dkt. 184 p. 77 n.8) | [149] |
| 2026-08-31 | Decision and Order granting in part and denying in part motions to dismiss (79 pages) | [184] |
| 2026-09-08 | Baton Defendants' letter motion requesting extension of Answer deadline from 2026-09-14 to 2026-10-15 | [186] |
| 2026-09-10 | Plaintiffs' response to Rule 4(m) Order to Show Cause regarding Lead KOL Doe Defendants 1 to 25, seeking extension and targeted identification discovery | [187] |
| 2026-09-11 | Memo-endorsed order on Baton Defendants' extension request | [188] |
| 2026-09-17 | Baton Defendants' opposition to Plaintiffs' request for extension to serve Doe Defendants and expedited identification discovery | [189] |
| 2026-10-15 | Baton Defendants' Answer to Second Amended Consolidated Class Action Complaint (78 pages, 24 affirmative defenses) | [190] |

## Dkt. 184 (2026-08-31): verified pleading-stage holdings

Dkt. 184 is a 79-page Rule 12(b)(6) opinion, not a trial verdict. Earlier summaries in this repository erroneously lumped wire fraud, illegal gambling, and 18 U.S.C. § 1960 together as one undifferentiated surviving predicate set and omitted Dkt. 190. Primary review of Dkt. 184 shows four distinct legal rulings that must not be merged.

### 1. Gambling predicates: DISMISSED (Dkt. 184 pp. 49-50)

The complaint alleges that Pump.fun constituted unlawful gambling under 18 U.S.C. § 1955 and New York Penal Law §§ 225.05 and 225.10. Judge McMahon rejected every gambling predicate as a matter of law:

- Second-degree promoting gambling under N.Y. Penal Law § 225.05 is a class A misdemeanor carrying a maximum sentence of 364 days, not "more than one year," and therefore cannot qualify as racketeering activity under 18 U.S.C. § 1961(1)(A) (Dkt. 184 p. 49).
- First-degree promoting gambling under N.Y. Penal Law § 225.10 failed because trading memecoins is not unlawful betting or bookmaking: *"As we have seen, the purchase and sale of memecoins, chancy though it be, is not the placing of a bet in violation of any section of New York's Penal Law. It is not unlawful gambling activity."* (Dkt. 184 p. 49).
- Operative holding (Dkt. 184 p. 50): *"Accordingly, neither § 1955 nor any of the New York gambling offenses identified by Plaintiffs supplies a predicate act of racketeering against any moving Defendant."*

### 2. Unlicensed money transmission, 18 U.S.C. § 1960: pleaded as a predicate act, but held NOT proximate cause of surviving injuries (Dkt. 184 pp. 50-55, 60, 62, 65)

Under 18 U.S.C. § 1964(c), a civil RICO plaintiff must plead injury to business or property "by reason of" the alleged RICO violation, requiring direct proximate causation under *Holmes v. Securities Investor Protection Corp.*, 503 U.S. 258 (1992), and *Anza v. Ideal Steel Supply Corp.*, 547 U.S. 451 (2006) (Dkt. 184 p. 54). Analytical read of Judge McMahon's two-step treatment of § 1960:

- **Predicate adequacy (pp. 50-53, 65):** The complaint alleges that Pump.fun's bonding-curve smart contracts repeatedly received SOL and transmitted tokens (and vice versa) for a one-percent fee without FinCEN registration under 31 U.S.C. § 5330 and 31 C.F.R. § 1022.380. Citing *United States v. Goklu*, 173 F.4th 16, 24-27 (2d Cir. 2026), the Court held Plaintiffs adequately pleaded a domestic § 1960(b)(1)(B) predicate against Baton, Alon Cohen, Dylan Kerler, and Noah Tweedale (Dkt. 184 pp. 52-53, 65). The Court dismissed § 1960 as to all Solana Defendants under the network-access exclusion of 31 C.F.R. § 1010.100(ff)(5)(ii)(A) and FinCEN guidance FIN-2019-G001 (pp. 51-53).
- **No proximate cause for any of the three asserted injury theories (pp. 55, 60, 62):**
  - *Trading losses (p. 55):* *"Plaintiffs' § 1960 unlicensed-money-transmission theory does not account for the alleged inflation and subsequent collapse of token prices; operating the same money-transmitting mechanism with every required registration would not have changed the pre-positioning, promotion, purchases, or sales that allegedly moved those prices. The predicate activity alleged to have caused Plaintiffs' trading losses is, therefore, wire fraud, and only wire fraud."*
  - *Execution losses (p. 60):* *"The § 1960 money transmission predicate did not cause these losses. Plaintiffs do not allege that Pump.fun's failure to obtain the required federal registration affected transaction order or execution price; the same execution system could have operated even if Baton had been registered."*
  - *One-percent transaction fees (p. 62):* *"However, the § 1960 unlicensed money transmission predicate did not proximately cause any transaction fee loss. Plaintiffs do not allege that they paid Baton's transaction fee because Pump.fun was unregistered. Had Baton operated precisely the same platform, charged precisely the same fee, and possessed every registration required by law, Plaintiffs would have incurred the same fee on any transaction they chose to make."*
- **Role in the surviving pleading (p. 54):** Citing *Baisch v. Gallina*, 346 F.3d 366, 373 (2d Cir. 2003), the Court noted that if an adequately pleaded wire-fraud act directly caused injury, another adequately pleaded predicate forming part of the same alleged pattern may still be considered in evaluating whether a "pattern of racketeering activity" was pleaded. Section 1960 therefore survived solely as a pleaded pattern predicate, not as a proximate cause of plaintiffs' surviving injuries.

### 3. Wire fraud, 18 U.S.C. § 1343: ONLY predicate held to proximately cause surviving pleading-stage injuries (Dkt. 184 pp. 54-62)

Analytical read of how Dkt. 184 resolved the three injury theories under 18 U.S.C. § 1343 and § 1964(c):

- **Trading losses failed proximate cause (pp. 55-59):** The complaint alleges that insider pre-positioning, deceptive "fair launch" promotions, and insider sales caused retail buyers to lose money on declining token prices. Relying on *Anza*, *Hemi Group, LLC v. City of New York*, 559 U.S. 1 (2010), and *In re Tether & Bitfinex Crypto Asset Litigation*, 576 F. Supp. 3d 55 (S.D.N.Y. 2021), the Court held that realized trading losses depended on independent buy/sell timing decisions by numerous market participants (the complaint itself alleged approximately 60% of relevant wallets ended net negative, implying roughly 40% did not, p. 57): *"Plaintiffs' trading-loss theory fails for the same reason. The alleged wire fraud may have affected demand, but Plaintiffs' realized losses depended on subsequent purchases and sales by numerous market participants. The asserted connection is therefore too indirect to satisfy § 1964(c)."* (Dkt. 184 p. 59).
- **Execution losses survived at the pleading stage as to Kerler's alleged wire-fraud predicate (pp. 59-60):** The complaint alleges Kerler built priority execution pathways favoring preferred participants over retail traders, causing inferior fills and slippage. Accepting those allegations as true on Rule 12(b)(6), the Court held: *"Plaintiffs therefore adequately allege that Kerler's wire-fraud predicate directly caused a cognizable RICO injury in the form of execution losses."* (Dkt. 184 p. 60).
- **One-percent transaction fees survived at the pleading stage as to Baton, Cohen, and Tweedale on wire fraud (pp. 60-61):** The complaint alleges that deceptive "fair launch" and "even playing field" representations induced Plaintiffs to transact on Pump.fun when they otherwise would not have traded at all, directly triggering Baton's automatic one-percent fee. Citing *Baisch* and *Bridge v. Phoenix Bond & Indemnity Co.*, 553 U.S. 639, 649, 658 (2008), the Court held: *"Plaintiffs have alleged that direct relationship as to Baton, Cohen, and Tweedale. As discussed above, Plaintiffs adequately plead wire fraud against each of them, and allege that the deceptive 'fair launch' scheme caused Plaintiffs to transact and thereby incur Baton's automatic fee. These allegations are sufficient at the pleading stage to satisfy § 1964(c)."* (Dkt. 184 p. 61).

### 4. Surviving parties, domestic injury, and dismissed counts (Dkt. 184 pp. 62-66, 77-79)

- **Surviving claims and parties (p. 77):** *"Counts I and II, for substantive RICO and RICO conspiracy under 18 U.S.C. §§ 1962(c) and (d), remain pending only as asserted by Kendall Carnahan and Michael Okafor against Baton Corporation Ltd., Alon Cohen, Dylan Kerler, and Noah Tweedale."* Both Carnahan and Okafor alleged U.S. transactions sufficient to plead domestic injury under *RJR Nabisco, Inc. v. European Community*, 579 U.S. 325 (2016), and *Yegiazaryan v. Smagin*, 599 U.S. 533 (2023) (Dkt. 184 pp. 65-66).
- **Diego Aguilar dismissed (pp. 66, 77):** Aguilar's individual RICO claims were dismissed for failure to plead a domestic injury under § 1964(c) because the complaint did not allege where he resided, transacted, or suffered injury.
- **All Solana Defendants dismissed (p. 77):** All claims against Solana Labs, Inc., the Solana Foundation, Anatoly Yakovenko, Raj Gokal, Dan Albert, Austin Federa, and Lily Liu were dismissed.
- **Securities Act and unjust enrichment dismissed (p. 77):** Count III (Securities Act §§ 5 and 12(a)(1)) and Count IV (Section 15 control-person liability) were dismissed under Rule 12(b)(6) as to FRED and GRIFFAIN and for lack of class standing as to the other eighteen Pump Tokens. Count V (unjust enrichment) was dismissed under Rule 12(b)(6) as to every moving Defendant. All Rule 12(b)(6) dismissals were with prejudice.
- **Lead KOL Doe Defendants 1 to 25 (pp. 77-79):** None had been identified or served as of Dkt. 184; the Court ordered Plaintiffs to show cause by September 10, 2026 why claims against them should not be dismissed under FRCP 4(m). (Plaintiffs responded at Dkt. 187; Baton Defendants opposed at Dkt. 189.)

### What Dkt. 184 is not

Dkt. 184 is a motion-to-dismiss opinion testing legal sufficiency of allegations under Rule 12(b)(6). It is not a finding of liability or fact after discovery. It does not involve Robinhood Chain 4663, Pons V2, XGAS.DEV, LAUNCH, OKX infrastructure, or any on-chain address documented in this repository.

## Dkt. 190 (2026-10-15): Baton Defendants' Answer

On October 15, 2026, following the extension requested at Dkt. 186 and endorsed at Dkt. 188, Baton Corporation Ltd., Alon Cohen, Dylan Kerler, and Noah Bernhard Hugo Tweedale filed their 78-page Answer to the SAC (Dkt. 190) through counsel (Brown Rudnick LLP and Cahill Gordon & Reindel LLP).

- Footnote 1 (Dkt. 190 p. 1) states the Baton Defendants' position that Pump.fun is a blockchain-based protocol comprised of smart contracts on Solana, not a company, and disclaims any admission that Baton is Pump.fun or does business as "Pump.fun."
- The Answer pleads 24 affirmative defenses, including defenses contesting RICO proximate causation (Twenty-Second Defense), class standing (Twenty-Third Defense), and § 1960 applicability (Twenty-Fourth Defense, Dkt. 190 p. 77).
- Analytical read, not legal advice: an unverified Answer signed by counsel is the ordinary federal civil responsive pleading under FRCP 7 and FRCP 11. It is neither void, nor sworn testimony, nor a confession. Answer denials do not constitute admissions of underlying facts, and affirmative assertions in an Answer are pleading positions rather than adjudicated facts.

## Additional historical docket references

| Docket | Reference |
|---|---|
| [78] | RICO exhibits (identification only) |
| [108] | Jito defendants dismissed without settlement payment |
| [140], [141] | 2026-01-13 conference transcript |
| [143] to [147] | Sealed affidavit and protective order (2026-01-23), withdrawn 2026-02-03 |
| [149] | Amended RICO Case Statement (47 pages) |
| [181] | Defendants' notice regarding citations in plaintiffs' brief |
| [184] | Motion-to-dismiss Decision and Order (2026-08-31) |
| [186], [188] | Answer extension request (2026-09-08) and order (2026-09-11) |
| [187], [189] | Plaintiffs' Rule 4(m) Doe response (2026-09-10) and Baton Defendants' opposition (2026-09-17) |
| [190] | Baton Defendants' Answer to SAC (2026-10-15) |

## Citation rules for this file

1. Never state that a court found any defendant liable on the merits based on Dkt. 184; Dkt. 184 is a Rule 12(b)(6) pleading-stage decision.
2. Never merge gambling (dismissed), 18 U.S.C. § 1960 (pleaded pattern predicate, not proximate cause of surviving injuries), and wire fraud (sole predicate held to proximately cause surviving execution-loss and 1% fee injuries for Carnahan and Okafor).
3. Never import *Aguilar* allegations or holdings into Robinhood Chain 4663 XGAS.DEV, LAUNCH, or Kingmakers tables. Different chains, different actors, different proceedings.
