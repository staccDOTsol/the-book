# Kingmakers: v2 abstract and archive pin

**Paper title:** *Kingmakers: Liquidity Rigs and Which Identical Charts Run*  
**Author:** Jarett Dunn (Independent researcher)  
**DOI:** `10.5281/zenodo.24758966`  
**Version:** `2.0.0` (superseding the October 2026 preprint whose PDF header read "No DOI assigned" and omitted keywords)  
**Study archive branch pins at freeze:** `kingmaker-test`, commits `5311e50` and `9838e55`  
**Frozen rig-list provenance:** `2026-10-13.json` archived on the `kingmaker-test` release (not duplicated or fabricated inside this branch; verify SHA-256 directly against that release artifact before relying on downstream tables)  
**Author-address firewall:** [`../methods/author_firewall.py`](../methods/author_firewall.py)

## Abstract (version 2 pin)

On the Pons launchpad on Robinhood Chain (chain 4663), launches that share four curve parameters (`phantomQuote` 1.68 ETH, fee 100 bps, creator tax 200 bps, graduation threshold 4.2 ETH) trade on identical bonding-curve mathematics, so curve math alone cannot explain why one chart runs and another does not. The study tests whether liquidity rigs, defined behaviorally as wallets that add side-pool liquidity on at least five distinct first-half launches within 24 hours of launch, are associated with which identical charts graduate.

Across 58,430 factory launches in the main window (45,770 ETH-quoted; 40,113 traded; 12,871 identical-math traded launches), 2,671,304 curve events, and 131,156 positive side-pool liquidity additions, an outcome-free rule identifies 259 rigs on the first half of launches, freezes the list, and tests the held-out second half. Risk-set matching on pre-touch curve progress, retail buyer count, and creator spend associates rig liquidity with graduation of 12.0% versus 5.6% for matched controls (+6.4 percentage points, 95% creator-clustered bootstrap interval 1.6 to 11.2, p = 0.004). The frozen list replicates on an earlier untouched holdout window of 181,768 factory launches (36,023 identical-math launches): 13.4% versus 10.0% (+3.4 points, 95% interval 0.9 to 6.0, p = 0.003); re-applying the frozen rule inside the holdout gives 12.7% versus 7.6% (+5.1 points, 95% interval 2.1 to 8.1, p = 0.0002).

Two identification facts qualify interpretation. Same-day matched pairs, which remove the multi-day rig rule, show no reliable difference (-1.5, +0.4, and +2.0 points across the three samples). Charts about to be touched already exhibit higher prior-minute curve progress in two of three lead checks. The pooled estimate is therefore reported as an association surviving pre-treatment state matching, not as a fully unconfounded causal estimate. On the 153 held-out graduated launches, observed event principal (372.70 ETH in graduated pools, 26.43 ETH curve fees, 42.98 ETH creator tax, -0.20 ETH rig curve flow) cannot identify closed retail loss because transfers, hook fees, and hedges are missing from the archive.

The 259 addresses are a behavioral cohort, not a proven cartel, firm, or single operator. Common control is not established and is not required for Table 1. Solana `pump.fun` pool-shape scores in `../data/pumpfun_shape_scores.json` provide a strictly separated descriptive calibration and false-positive guardrail; no Solana row enters Robinhood Chain 4663 estimators.

**Keywords:** bonding curves; liquidity provision; launchpads; automated market makers; causal inference; risk-set matching; launchpad forensics; Robinhood Chain; Pons
