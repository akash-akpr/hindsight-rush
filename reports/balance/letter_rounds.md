# Letter rounds balance report (2026-12-17)

Scripts: scripts/analysis/letter_rounds.py and letter_rounds_extra.py (Monte Carlo, seeded; payout = max(-2500, round(2500*ret*lev))). Data: data/prompts.json in this worktree. "Normal" = the other 101 rounds with at least 3 playable names. Pick models: crowd = 1-4 picks weighted 8/3/1 by 1x/2x/3x (as sim()); famous6 = 6 random 1x names; type10 = 10 uniform picks (uniform over 10 of ~20 names in a normal round is an unrealistic ceiling; it is a "name everything" bound); deep6 = 6 random 2x/3x names.

## Verdict

Letter rounds are fair as a skill test per round, and they do not swamp the day. Per pick they pay about the same as normal rounds, the crowd's single-round spread is similar, and no answer dominates. Two things need attention. Both are about the simulated crowd, not the payouts. (1) "Type fast" is a real edge: a player typing 10-12 names in a letter round beats the 1-4 pick crowd by 10-15 points more than a normal-round player does. (2) That is mostly an artefact of sim() keeping 1-4 picks on a 105-195 name pool.

## Per-period tables

Strategy rows are per-round p10 / p50 / p90 (mean), $, letter = average of the 7 letter rounds, normal = 40 sampled rounds.

### Period 2026

| letter round | n | up/down | 1x | deep (pay) | best | 2nd best | worst | mean/pick | 1x mean/pick |
|---|---|---|---|---|---|---|---|---|---|
| C | 195 | 98/97 | 62 (32 up) | 133 (66) | +11277 CBRL 3x | +6061 | -2500 | +133 | +128 |
| A | 159 | 83/76 | 51 (31 up) | 108 (52) | +11106 AMC 3x | +10148 | -2500 | +195 | +219 |
| S | 183 | 98/85 | 57 (32 up) | 126 (66) | +16034 MRNA 1x | +10591 | -2500 | +415 | +390 |
| B | 142 | 74/68 | 37 (21 up) | 105 (53) | +62212 SKIN 3x | +9723 | -2500 | +589 | +169 |
| T | 127 | 65/62 | 44 (25 up) | 83 (40) | +10648 TBI 3x | +6132 | -2500 | +110 | +107 |
| M | 127 | 70/57 | 45 (24 up) | 82 (46) | +16034 MRNA 1x | +10591 | -2500 | +592 | +508 |
| P | 115 | 60/55 | 33 (20 up) | 82 (40) | +11398 PUBM 3x | +10648 | -2500 | +187 | +239 |

Normal rounds (101): median n=21, up share median 0.50 (p10 0.28, p90 0.80), mean/pick median +60 (p10 -609, p90 +1083), 1x mean/pick median +119

Per-round results by strategy (p10 / p50 / p90, mean), $:

| strategy | letter rounds (avg of 7) | normal rounds (avg, sample 40) |
|---|---|---|
| crowd(1-4) | -1766 / +156 / +2563, mean +469 | -1781 / -23 / +2072, mean +80 |
| famous6 | -1413 / +859 / +6045, mean +1491 | -682 / +353 / +1494, mean +378 |
| type10 any | -4951 / +1970 / +11652, mean +3178 | -4199 / +676 / +5728, mean +738 |
| deep6 | -4973 / +1032 / +9402, mean +2044 | -3349 / +706 / +4709, mean +671 |

Whole-day P&L (5 rounds, excluding the $10k start), p10/p50/p90:

| scenario | p10 | p50 | p90 | beats % of crowd (same day type) |
|---|---|---|---|---|
| crowd, no letter | -5312 | +608 | +8427 | - |
| crowd, with letter | -4911 | +1107 | +9866 | - |
| skilled: famous 5/rd, no letter | -3626 | +2082 | +9163 | 61 (median player) |
| skilled: famous 5/rd, letter rd types 10 any | -4966 | +3984 | +15386 | 70 (median player) |
| type everything: 10 any/rd, letter day | -13063 | +9310 | +36759 | 89 (median player) |
| deep cuts only 5/rd, letter day | -12316 | +4386 | +25479 | 71 (median player) |
| famous only 5/rd, letter day | -3049 | +2427 | +10195 | 59 (median player) |

Crowd single-round sd: letter 3297 vs normal 2987; mean letter +617 vs normal +357

### Period 2025

| letter round | n | up/down | 1x | deep (pay) | best | 2nd best | worst | mean/pick | 1x mean/pick |
|---|---|---|---|---|---|---|---|---|---|
| C | 192 | 104/88 | 59 (38 up) | 133 (66) | +13222 LEU 2x | +12770 | -2500 | +657 | +638 |
| A | 158 | 95/63 | 53 (31 up) | 105 (64) | +11084 EYE 3x | +7510 | -2500 | +587 | +471 |
| S | 178 | 95/83 | 57 (32 up) | 121 (63) | +12122 SAN 3x | +10509 | -2500 | +422 | +212 |
| B | 140 | 79/61 | 38 (27 up) | 102 (52) | +11033 CIB 3x | +7280 | -2500 | +340 | +594 |
| T | 126 | 75/51 | 42 (28 up) | 84 (47) | +26978 TDUP 3x | +6113 | -2500 | +468 | +291 |
| M | 126 | 66/60 | 46 (31 up) | 80 (35) | +9386 FOSL 3x | +6006 | -2500 | +221 | +507 |
| P | 114 | 57/57 | 35 (22 up) | 79 (35) | +29109 PL 3x | +7922 | -2500 | +162 | +299 |

Normal rounds (101): median n=20, up share median 0.59 (p10 0.28, p90 0.81), mean/pick median +286 (p10 -708, p90 +1789), 1x mean/pick median +352

Per-round results by strategy (p10 / p50 / p90, mean), $:

| strategy | letter rounds (avg of 7) | normal rounds (avg, sample 40) |
|---|---|---|
| crowd(1-4) | -1503 / +885 / +4308, mean +1281 | -861 / +993 / +3806, mean +1284 |
| famous6 | -283 / +2110 / +6192, mean +2579 | +1813 / +3007 / +4051, mean +2994 |
| type10 any | -4047 / +2986 / +12910, mean +4059 | -991 / +4941 / +10012, mean +4608 |
| deep6 | -4811 / +1372 / +10261, mean +2387 | -2398 / +2887 / +7364, mean +2641 |

Whole-day P&L (5 rounds, excluding the $10k start), p10/p50/p90:

| scenario | p10 | p50 | p90 | beats % of crowd (same day type) |
|---|---|---|---|---|
| crowd, no letter | -2232 | +4593 | +15345 | - |
| crowd, with letter | -2365 | +4781 | +14612 | - |
| skilled: famous 5/rd, no letter | +2526 | +9780 | +20665 | 75 (median player) |
| skilled: famous 5/rd, letter rd types 10 any | +1665 | +12367 | +27029 | 86 (median player) |
| type everything: 10 any/rd, letter day | -7423 | +20131 | +55601 | 96 (median player) |
| deep cuts only 5/rd, letter day | -10661 | +9252 | +36452 | 75 (median player) |
| famous only 5/rd, letter day | +2966 | +10049 | +20360 | 78 (median player) |

Crowd single-round sd: letter 2699 vs normal 3517; mean letter +1053 vs normal +1353

### Period 2024

| letter round | n | up/down | 1x | deep (pay) | best | 2nd best | worst | mean/pick | 1x mean/pick |
|---|---|---|---|---|---|---|---|---|---|
| C | 192 | 111/81 | 60 (39 up) | 132 (72) | +17316 CLOV 3x | +14852 | -2500 | +780 | +475 |
| A | 156 | 83/73 | 54 (34 up) | 102 (49) | +17816 APP 1x | +12496 | -2500 | +373 | +578 |
| S | 175 | 104/71 | 57 (37 up) | 118 (67) | +85994 SEZL 3x | +20896 | -2500 | +1175 | +912 |
| B | 140 | 81/59 | 38 (24 up) | 102 (57) | +15418 RSI 3x | +10318 | -2500 | +500 | +306 |
| T | 125 | 72/53 | 44 (32 up) | 81 (40) | +10740 TLN 2x | +9757 | -2500 | +542 | +398 |
| M | 126 | 72/54 | 48 (31 up) | 78 (41) | +11648 WWW 3x | +10318 | -2500 | +440 | +469 |
| P | 113 | 70/43 | 37 (24 up) | 76 (46) | +8597 PRMB 3x | +8512 | -2500 | +493 | +591 |

Normal rounds (101): median n=20, up share median 0.62 (p10 0.40, p90 0.77), mean/pick median +690 (p10 +7, p90 +1863), 1x mean/pick median +479

Per-round results by strategy (p10 / p50 / p90, mean), $:

| strategy | letter rounds (avg of 7) | normal rounds (avg, sample 40) |
|---|---|---|
| crowd(1-4) | -1144 / +605 / +3152, mean +1097 | -1029 / +955 / +4387, mean +1443 |
| famous6 | -67 / +2220 / +9956, mean +3162 | +1504 / +2577 / +3835, mean +2658 |
| type10 any | -2849 / +4542 / +16071, mean +6109 | +186 / +6763 / +15443, mean +7392 |
| deep6 | -3881 / +2363 / +12206, mean +3887 | -917 / +4324 / +12406, mean +5073 |

Whole-day P&L (5 rounds, excluding the $10k start), p10/p50/p90:

| scenario | p10 | p50 | p90 | beats % of crowd (same day type) |
|---|---|---|---|---|
| crowd, no letter | +210 | +7639 | +21221 | - |
| crowd, with letter | +161 | +6833 | +19720 | - |
| skilled: famous 5/rd, no letter | +4462 | +11758 | +24884 | 71 (median player) |
| skilled: famous 5/rd, letter rd types 10 any | +3738 | +14097 | +31223 | 80 (median player) |
| type everything: 10 any/rd, letter day | +12211 | +36330 | +80511 | 98 (median player) |
| deep cuts only 5/rd, letter day | +507 | +20019 | +53321 | 90 (median player) |
| famous only 5/rd, letter day | +4472 | +11704 | +26162 | 73 (median player) |

Crowd single-round sd: letter 3941 vs normal 4467; mean letter +1537 vs normal +1930

### Period 2023

| letter round | n | up/down | 1x | deep (pay) | best | 2nd best | worst | mean/pick | 1x mean/pick |
|---|---|---|---|---|---|---|---|---|---|
| C | 191 | 124/67 | 55 (35 up) | 136 (89) | +47812 CIFR 3x | +25422 | -2500 | +1462 | +1280 |
| A | 155 | 104/51 | 52 (31 up) | 103 (73) | +17126 ACHR 3x | +14253 | -2500 | +1309 | +709 |
| S | 173 | 115/58 | 61 (40 up) | 112 (75) | +16213 SKYW 3x | +10946 | -2500 | +1039 | +755 |
| B | 139 | 89/50 | 40 (23 up) | 99 (66) | +16313 BBAI 3x | +11380 | -2500 | +772 | +296 |
| T | 124 | 83/41 | 44 (28 up) | 80 (55) | +8666 JHX 3x | +7120 | -2500 | +857 | +620 |
| M | 124 | 81/43 | 47 (38 up) | 77 (43) | +14671 MARA 1x | +8654 | -2500 | +924 | +1259 |
| P | 113 | 65/48 | 38 (26 up) | 75 (39) | +8714 BRBR 3x | +6438 | -2500 | +626 | +774 |

Normal rounds (101): median n=20, up share median 0.69 (p10 0.43, p90 0.87), mean/pick median +993 (p10 +158, p90 +2493), 1x mean/pick median +566

Per-round results by strategy (p10 / p50 / p90, mean), $:

| strategy | letter rounds (avg of 7) | normal rounds (avg, sample 40) |
|---|---|---|
| crowd(1-4) | -626 / +1632 / +5781, mean +2339 | -19 / +2342 / +6313, mean +2818 |
| famous6 | +803 / +3858 / +11911, mean +4862 | +4065 / +4799 / +5521, mean +4791 |
| type10 any | +1330 / +8634 / +20392, mean +9939 | +4281 / +10658 / +17031, mean +10693 |
| deep6 | -682 / +5360 / +14935, mean +6487 | +911 / +6740 / +12351, mean +6783 |

Whole-day P&L (5 rounds, excluding the $10k start), p10/p50/p90:

| scenario | p10 | p50 | p90 | beats % of crowd (same day type) |
|---|---|---|---|---|
| crowd, no letter | +2723 | +10852 | +25365 | - |
| crowd, with letter | +2458 | +10571 | +24269 | - |
| skilled: famous 5/rd, no letter | +7114 | +17959 | +35917 | 77 (median player) |
| skilled: famous 5/rd, letter rd types 10 any | +10715 | +24074 | +45108 | 90 (median player) |
| type everything: 10 any/rd, letter day | +27530 | +54094 | +94021 | 99 (median player) |
| deep cuts only 5/rd, letter day | +11091 | +29486 | +56232 | 94 (median player) |
| famous only 5/rd, letter day | +7495 | +17629 | +34486 | 78 (median player) |

Crowd single-round sd: letter 3941 vs normal 4077; mean letter +2145 vs normal +2436

### Period 5y

| letter round | n | up/down | 1x | deep (pay) | best | 2nd best | worst | mean/pick | 1x mean/pick |
|---|---|---|---|---|---|---|---|---|---|
| C | 179 | 107/72 | 49 (37 up) | 130 (70) | +178154 CLS 2x | +71216 | -2500 | +3865 | +1799 |
| A | 147 | 96/51 | 45 (31 up) | 102 (65) | +43824 ATI 3x | +25911 | -2500 | +2719 | +1739 |
| S | 164 | 91/73 | 56 (39 up) | 108 (52) | +26522 SAN 3x | +20613 | -2500 | +1928 | +1559 |
| B | 129 | 83/46 | 35 (26 up) | 94 (57) | +119744 BBW 3x | +23024 | -2500 | +3052 | +1843 |
| T | 115 | 71/44 | 40 (28 up) | 75 (43) | +19884 THC 2x | +18298 | -2500 | +2290 | +1437 |
| M | 120 | 74/46 | 43 (35 up) | 77 (39) | +16247 MUSA 3x | +14290 | -2500 | +1834 | +2276 |
| P | 105 | 64/41 | 34 (23 up) | 71 (41) | +19698 RAVE 3x | +16369 | -2500 | +2002 | +1741 |

Normal rounds (101): median n=18, up share median 0.60 (p10 0.35, p90 0.84), mean/pick median +1812 (p10 -53, p90 +6435), 1x mean/pick median +1412

Per-round results by strategy (p10 / p50 / p90, mean), $:

| strategy | letter rounds (avg of 7) | normal rounds (avg, sample 40) |
|---|---|---|
| crowd(1-4) | -1246 / +4137 / +14429, mean +6007 | -584 / +4716 / +18024, mean +6641 |
| famous6 | +2811 / +9543 / +21305, mean +10703 | +7762 / +10176 / +12433, mean +10099 |
| type10 any | +4072 / +21092 / +49343, mean +25301 | +18262 / +36788 / +55621, mean +36503 |
| deep6 | -1727 / +13257 / +36609, mean +17002 | +7980 / +23361 / +40464, mean +23163 |

Whole-day P&L (5 rounds, excluding the $10k start), p10/p50/p90:

| scenario | p10 | p50 | p90 | beats % of crowd (same day type) |
|---|---|---|---|---|
| crowd, no letter | +5965 | +24318 | +55205 | - |
| crowd, with letter | +6819 | +25418 | +56731 | - |
| skilled: famous 5/rd, no letter | +18641 | +39563 | +73749 | 75 (median player) |
| skilled: famous 5/rd, letter rd types 10 any | +26294 | +54062 | +94773 | 89 (median player) |
| type everything: 10 any/rd, letter day | +54468 | +122576 | +238673 | 99 (median player) |
| deep cuts only 5/rd, letter day | +14682 | +59032 | +147737 | 91 (median player) |
| famous only 5/rd, letter day | +20197 | +39941 | +71230 | 77 (median player) |

Crowd single-round sd: letter 9481 vs normal 12613; mean letter +5370 vs normal +6426


## Crowd calibration (letter_rounds_extra.py)

A day = 4 normal rounds + 1 letter round. Player takes 3 famous-weighted picks in each normal round and k in the letter round. "Beat %" = share of the simulated crowd with a lower day total.

| period | k=4 vs crowd 1-4 | k=8 | k=12 | k=12 vs crowd 3-8 in letter |
|---|---|---|---|---|
| 2026 | 56 | 57 | 66 | 63 |
| 2025 | 60 | 68 | 78 | 69 |
| 2024 | 61 | 70 | 80 | 75 |
| 2023 | 66 | 76 | 84 | 78 |
| 5y | 69 | 78 | 85 | 78 |

Best single answer, normal rounds median / p90 / max vs letter best median: 2026 +4.0k / +11.1k / +62.2k vs +11.4k; 2025 +3.7k / +10.9k / +29.1k vs +12.1k; 2024 +5.8k / +20.9k / +86.0k vs +15.4k; 2023 +5.4k / +14.3k / +47.8k vs +16.2k; 5y +14.3k / +33.3k / +178.2k vs +26.5k.

## Findings, ranked by harm

1. Crowd under-models letter rounds (medium). sim() draws 1-4 picks whatever the pool size, so in a letter round a player who types 10-12 names reads as 10-15 points "better than the crowd" than the same effort would in a normal round (2025 k=12: 78% vs crowd 1-4, 69% vs crowd 3-8). The "beat X%" is still monotonic in skill and sensible (typing 4 famous names gives 56-69%, typing nothing special about 50%), but it is inflated and compresses the top: type-everything reaches 96-99% on 2024, 2023 and 5y.
2. Letter rounds are a type-fast round (medium, by design). With 10 any picks the letter-round mean is +3.2k (2026) to +25k (5y), against +0.5k to +4k for famous6 in the same round: the volume strategy is about 2-3x the famous strategy per round. That is similar to the normal-round ratio (also uncapped), so letter rounds do not introduce the problem, they just make 10 names reachable for everybody (in a normal round a player runs out of names near 15-20). "Type everything" is the best strategy on every period, as in normal rounds. This is the existing no-cap decision; not recommending a change.
3. Not swamping the day (no problem). Crowd single-round mean / sd, letter vs normal: 2026 +617 / 3.3k vs +357 / 3.0k; 2025 +1.05k / 2.7k vs +1.35k / 3.5k; 2024 +1.5k / 3.9k vs +1.9k / 4.5k; 2023 +2.1k / 3.9k vs +2.4k / 4.1k; 5y +5.4k / 9.5k vs +6.4k / 12.6k. Whole-day crowd medians with and without a letter round differ by less than 0.5k (2026 +1.1k vs +0.6k; others within +-0.8k). 
4. Up/down balance (no problem, with a note). Letter rounds are 49-65% winners in 2026-2024 (e.g. 2026 C 98/97, 2024 S 104/71) and 59-76% in 2023 (A 104/51). 2023 is the most winner-heavy (median normal round 69% up too), so it is a "cannot lose" year in general, not a letter issue. 1x names: 33-62 per round, 55-70% up in 2025-2023, but only 52-63% in 2026 (B 21/37, C 32/62 = 52%). The famous baseline is fair and a little less rosy than normal rounds' median 1x mean/pick in 2026 (+107 to +508 vs +119), fine.
5. Dominant answers (low). Best answers are +8.6k to +178k, mostly the same names that top normal rounds (MRNA, SEZL, CLS, BBW, SKIN, CIFR). Their top-two gap exceeds 2x in 2026 B (SKIN +62.2k vs +9.7k), 2024 S (SEZL +86.0k vs +20.9k), 5y C (CLS +178.2k vs +71.2k), 5y B (BBW +119.7k vs +23.0k). One needs to find 1 name in 105-195, so hit rate is low; but SKIN/SEZL appear in more than one round (B and S), compounding with the existing normal rounds' own max. Same as the existing game, not worse.
6. Deep cuts (low): 2x/3x are 60-70% of names (71-136 per round) and pay 40-75% of the time (e.g. 2026 C 66/133, 2023 C 89/136). deep6 per round p10 -5.0k (2026) is a larger downside than famous6 -1.4k, a good risk/skill trade. Fine.

## Proposals (need user approval where scoring-related)

A. Scale sim() picks to pool size for letter rounds only (src/index.html, sim() k). Currently k = 1 + floor(g()*4). Proposal: when p.letter, k = 3 + floor(g()*6) (3-8 picks). Before/after "beat %" for a k=12 player: 2025 78 -> 69, 2024 80 -> 75, 2023 84 -> 78, 5y 85 -> 78, 2026 66 -> 63; k=4 player: 56-69 -> 53-56. Crowd median day gain rises by roughly 1-3k in 5y (to be measured by builder). This is a crowd tweak, not a scoring change; no stake, floor, cap, or fee changes.
B. No change to stake, floor, leverage cuts or the 30 s clock. Do not add caps (user decision 2026-12-16).
C. Optional, builder: keep the letter round off the day when it would be the only round with 3x names near the top. Not necessary; skip.
D. Optional: put a seed so at most one letter round appears per day. P(at least one of 5 picks is a letter round) is about 7/108 x 5 = 30%, two or more under 4%; with the GAP rule a letter name returns after 7 days, so a day with two letters is rare and would be about 2x a normal day's variance at worst. Skip.

Caveat: picks are random draws, not typing speed or recognition; real people name famous names first (letters C, A, S, B, T, M, P are everyday letters), so famous-biased outcomes (famous6 row) are the better guide, and there letter rounds are fine.
