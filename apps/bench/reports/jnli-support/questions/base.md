# jnli-support

2026-12-17 · 210 labelled dev cases (entailment 70, contradiction 70, neutral 70) · split: stratified k-fold (no test case among these: CV numbers only) · source: JGLUE JNLI v1.3（Yahoo Japan, CC BY-SA 4.0）の validation から各ラベル 100 件

mo@vercel has the highest coverage at 95% accuracy, 100% [99, 100] (API cost $0.07 per 10k, p99 1468ms). Its interval overlaps with heygen-decision@openrouter, drex-max@openrouter: the objective cannot tell them apart; interval overlap does not establish equivalence. The highest raw accuracy (dev) is heygen-decision@openrouter's, 95% [92, 98]. Showing its sure accuracy is 95% or more takes about 2,566 more labels at the same error rate.

## Comparison

| model | scored | accuracy (all) | macro-F1 | AUROC | ECE | coverage | sure accuracy (lower bound) | refused | failed |
|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 210 | 92.9% [90, 96] | 0.93 | 0.99 | 0.05 | 96% [93, 98] | 95.5% (92.3%) | 0.0% (0/210) | 0/210 |
| clef-2@openrouter | 210 | 91.0% [87, 95] | 0.91 | 0.98 | 0.04 | 81% [76, 86] | 93.5% (89.5%) | 0.0% (0/210) | 0/210 |
| clef-flash@openrouter | 210 | 77.1% [72, 82] | 0.77 | 0.93 | 0.07 | 35% [29, 41] | 89.0% (81.1%) | 0.0% (0/210) | 0/210 |
| clef-omni@openrouter | 210 | 80.5% [75, 85] | 0.81 | 0.94 | 0.05 | 47% [40, 54] | 92.9% (87.1%) | 0.0% (0/210) | 0/210 |
| clef@openrouter | 210 | 86.2% [82, 90] | 0.86 | 0.98 | 0.07 | 76% [70, 81] | 94.3% (90.3%) | 0.0% (0/210) | 0/210 |
| d1-ultra@openrouter | 210 | 91.9% [89, 95] | 0.92 | 0.99 | 0.11 | 88% [84, 92] | 95.1% (91.7%) | 0.0% (0/210) | 0/210 |
| d1.2-ultra | 210 | 90.5% [86, 94] | 0.91 | 0.99 | 0.11 | 86% [81, 90] | 91.7% (87.5%) | 0.0% (0/210) | 0/210 |
| d1.2 | 210 | 89.5% [85, 94] | 0.90 | 0.99 | 0.14 | 87% [82, 91] | 93.4% (89.5%) | 0.0% (0/210) | 0/210 |
| d1.3-ultra | 210 | 91.0% [87, 95] | 0.91 | 0.99 | 0.08 | 92% [89, 96] | 94.3% (90.8%) | 0.0% (0/210) | 0/210 |
| decider-1.3@vercel | 210 | 91.0% [87, 95] | 0.91 | 0.99 | 0.03 | 87% [82, 91] | 94.5% (90.9%) | 0.0% (0/210) | 0/210 |
| decider-flash@openrouter | 210 | 91.4% [87, 95] | 0.91 | 0.98 | 0.05 | 84% [80, 89] | 94.9% (91.3%) | 0.0% (0/210) | 0/210 |
| decider@openrouter | 210 | 91.9% [88, 95] | 0.92 | 0.99 | 0.03 | 91% [87, 94] | 95.8% (92.6%) | 0.0% (0/210) | 0/210 |
| decision-1.1@openrouter | 210 | 83.3% [79, 88] | 0.83 | 0.98 | 0.04 | 70% [64, 76] | 93.2% (88.7%) | 0.0% (0/210) | 0/210 |
| decision-1@openrouter | 210 | 85.7% [81, 90] | 0.86 | 0.98 | 0.03 | 83% [78, 89] | 93.1% (89.1%) | 0.0% (0/210) | 0/210 |
| drex-max-1.2@vercel | 210 | 92.9% [89, 96] | 0.93 | 0.99 | 0.06 | 94% [91, 97] | 94.9% (91.6%) | 0.0% (0/210) | 0/210 |
| drex-max@openrouter | 210 | 94.3% [91, 97] | 0.94 | 0.99 | 0.03 | 96% [93, 99] | 95.5% (92.4%) | 0.0% (0/210) | 0/210 |
| elephant@openrouter | 210 | 89.0% [85, 93] | 0.89 | 0.98 | 0.04 | 86% [81, 90] | 95.0% (91.4%) | 0.0% (0/210) | 0/210 |
| gemini-decision-2@google | 210 | 86.7% [82, 91] | 0.87 | 0.99 | 0.05 | 56% [50, 63] | 94.9% (90.2%) | 0.0% (0/210) | 0/210 |
| gemini-decision@google | 210 | 88.1% [84, 92] | 0.88 | 0.98 | 0.06 | 75% [70, 81] | 93.7% (89.5%) | 0.0% (0/210) | 0/210 |
| groundhog@openrouter | 210 | 87.6% [83, 92] | 0.88 | 0.98 | 0.04 | 82% [77, 87] | 94.2% (90.4%) | 0.0% (0/210) | 0/210 |
| heygen-decision@openrouter | 210 | 95.2% [92, 98] | 0.95 | 1.00 | 0.10 | 99% [98, 100] | 95.7% (92.6%) | 0.0% (0/210) | 0/210 |
| jev:1.14 | 210 | 82.4% [78, 87] | 0.83 | 0.98 | 0.04 | 62% [56, 69] | 91.6% (86.5%) | 0.0% (0/210) | 0/210 |
| jev:1.16 | 210 | 86.2% [81, 91] | 0.86 | 0.98 | 0.06 | 76% [70, 81] | 94.3% (90.3%) | 0.0% (0/210) | 0/210 |
| joey@openrouter | 210 | 76.7% [70, 82] | 0.77 | 0.92 | 0.07 | 53% [47, 60] | 95.5% (90.8%) | 0.0% (0/210) | 0/210 |
| kev@openrouter | 210 | 81.9% [77, 87] | 0.82 | 0.94 | 0.07 | 32% [26, 38] | 91.0% (83.1%) | 0.0% (0/210) | 0/210 |
| lingdt-fast@openrouter | 210 | 76.2% [70, 81] | 0.75 | 0.94 | 0.15 | 51% [44, 58] | 94.4% (89.2%) | 0.0% (0/210) | 0/210 |
| luna@decisions | 210 | 76.2% [70, 82] | 0.76 | 0.93 | 0.13 | 19% [14, 25] | 92.5% (81.7%) | 0.0% (0/210) | 0/210 |
| mammoth@openrouter | 210 | 92.4% [89, 96] | 0.92 | 0.99 | 0.05 | 94% [91, 97] | 93.9% (90.4%) | 0.0% (0/210) | 0/210 |
| mo@vercel | 210 | 95.2% [92, 98] | 0.95 | 0.99 | 0.03 | 100% [99, 100] | 95.7% (92.6%) | 0.0% (0/210) | 0/210 |
| reflex@openrouter | 210 | 94.3% [91, 97] | 0.94 | 0.99 | 0.04 | 96% [93, 98] | 95.0% (91.7%) | 0.0% (0/210) | 0/210 |
| span@openrouter | 210 | 77.1% [71, 82] | 0.77 | 0.95 | 0.05 | 26% [20, 32] | 90.9% (81.8%) | 0.0% (0/210) | 0/210 |
| subq-snap-1.2@vercel | 210 | 90.5% [86, 95] | 0.91 | 0.99 | 0.03 | 83% [79, 88] | 94.9% (91.2%) | 0.0% (0/210) | 0/210 |

Answered by: bison@openrouter = baseten/bison-1-20261120; clef-2@openrouter = cloudflare/clef-2-20261211; clef-flash@openrouter = cloudflare/clef-flash; clef-omni@openrouter = cloudflare/clef-omni-20261009; clef@openrouter = cloudflare/clef; d1-ultra@openrouter = liquid/d1-ultra-20261015; d1.2-ultra = d1.2-ultra; d1.2 = d1.2; d1.3-ultra = d1.3-ultra; decider-1.3@vercel = perplexity/pplx-decider-v1.3; decider-flash@openrouter = perplexity/pplx-decider-flash-v1.2-20261016; decider@openrouter = perplexity/pplx-decider-v1.2-20261016; decision-1.1@openrouter = microsoft/microsoft-decision-1.1-20261117; decision-1@openrouter = microsoft/microsoft-decision-1-20261009; drex-max-1.2@vercel = nace-ai/drex-max-v1.2; drex-max@openrouter = nace-ai/drex-max-20261016; elephant@openrouter = baseten/elephant-1-20261021; gemini-decision-2@google = gemini-decision-2; gemini-decision@google = gemini-decision-1; groundhog@openrouter = baseten/groundhog-1-20261120; heygen-decision@openrouter = heygen/heygen-decision-1-20261112; jev:1.14 = jev-1.14.0; jev:1.16 = jev-1.16.0; joey@openrouter = baseten/joey-1-20261029; kev@openrouter = jaredpalmer/kev-4b-20260924; lingdt-fast@openrouter = antdigital/lingdt-decision-fast-1.0-20261126; luna@decisions = gpt-6-luna; mammoth@openrouter = baseten/mammoth-1-20261021; mo@vercel = modaic/mo; reflex@openrouter = morph/reflex-20261103; span@openrouter = respan/span-02-20261015; subq-snap-1.2@vercel = subquadratic/subq-snap-1.2. To compare versions, run each by name: `s1flow run <task> --models jev:1.14`.

## Objectives and constraints

| model | coverage at 95% accuracy | accuracy (all) | rule | constraints |
|---|---|---|---|---|
| mo@vercel = | 100% [99, 100] | 95% [92, 98] | 0.45 | met |
| heygen-decision@openrouter = | 99% [98, 100] | 95% [92, 98] | 0.42 | met |
| drex-max@openrouter = | 96% [93, 99] | 94% [91, 97] | 0.55 | met |
| reflex@openrouter | 96% [93, 98] | 94% [91, 97] | 0.74 | met |
| bison@openrouter | 96% [93, 98] | 93% [90, 96] | 0.56 | met |
| drex-max-1.2@vercel | 94% [91, 97] | 93% [89, 96] | 0.53 | met |
| mammoth@openrouter | 94% [91, 97] | 92% [89, 96] | 0.62 | met |
| d1.3-ultra | 92% [89, 96] | 91% [87, 95] | 0.62 | met |
| decider@openrouter | 91% [87, 94] | 92% [88, 95] | 0.64 | met |
| d1-ultra@openrouter | 88% [84, 92] | 92% [89, 95] | 0.62 | met |
| decider-1.3@vercel | 87% [82, 91] | 91% [87, 95] | 0.70 | met |
| d1.2 | 87% [82, 91] | 90% [85, 94] | 0.57 | met |
| d1.2-ultra | 86% [81, 90] | 90% [86, 94] | 0.66 | met |
| elephant@openrouter | 86% [81, 90] | 89% [85, 93] | 0.65 | met |
| decider-flash@openrouter | 84% [80, 89] | 91% [87, 95] | 0.69 | met |
| subq-snap-1.2@vercel | 83% [79, 88] | 90% [86, 95] | 0.75 | met |
| decision-1@openrouter | 83% [78, 89] | 86% [81, 90] | 0.77 | met |
| groundhog@openrouter | 82% [77, 87] | 88% [83, 92] | 0.79 | met |
| clef-2@openrouter | 81% [76, 86] | 91% [87, 95] | 0.80 | met |
| clef@openrouter | 76% [70, 81] | 86% [82, 90] | 0.71 | met |
| jev:1.16 | 76% [70, 81] | 86% [81, 91] | 0.85 | met |
| gemini-decision@google | 75% [70, 81] | 88% [84, 92] | 0.74 | met |
| decision-1.1@openrouter | 70% [64, 76] | 83% [79, 88] | 0.83 | met |
| jev:1.14 | 62% [56, 69] | 82% [78, 87] | 0.88 | met |
| gemini-decision-2@google | 56% [50, 63] | 87% [82, 91] | 0.93 | met |
| joey@openrouter | 53% [47, 60] | 77% [70, 82] | 0.75 | met |
| lingdt-fast@openrouter | 51% [44, 58] | 76% [70, 81] | 0.98 | met |
| clef-omni@openrouter | 47% [40, 54] | 80% [75, 85] | 0.85 | met |
| clef-flash@openrouter | 35% [29, 41] | 77% [72, 82] | 0.86 | met |
| kev@openrouter | 32% [26, 38] | 82% [77, 87] | 0.99 | met |
| span@openrouter | 26% [20, 32] | 77% [71, 82] | 0.94 | met |
| luna@decisions | 19% [14, 25] | 76% [70, 82] | 0.99 | met |

= marks the models whose interval on the primary objective (leftmost) overlaps the best one's; task.py's tiebreak orders them (its objectives read the way the primary sets; latency is p90, compared only when all were measured alike; API cost per 10k, the Calls section), and without one they are listed by name. Every objective is measured on the answers. The threshold is the min probability (Coverage) or P(positive) cut (on a yes/no question, every objective but Coverage and AUROC) the primary objective sets, among those that keep the task's floors (min_precision, min_recall) where it sets any; their shares are out of fold, so they can pass a floor a little.

## Calls (latency and API cost)

| model | calls | p50 | p90 | p99 | max | spread (p99/p50) | retried | concurrency | API cost per 10k | source | frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 210 | 222 ms | 249 ms | 370 ms | 618 ms | 1.7 | 0 | 2 | $0.18 | billed |  |
| clef-2@openrouter | 210 | 233 ms | 391 ms | 580 ms | 984 ms | 2.5 | 0 | 4 | $0.52 | billed |  |
| clef-flash@openrouter | 210 | 270 ms | 447 ms | 912 ms | 1103 ms | 3.4 | 0 | 4 | $0.05 | billed |  |
| clef-omni@openrouter | 210 | 194 ms | 305 ms | 661 ms | 812 ms | 3.4 | 0 | 4 | $0.35 | billed |  |
| clef@openrouter | 210 | 254 ms | 512 ms | 2337 ms | 2866 ms | 9.2 | 0 | 4 | $0.47 | billed |  |
| d1-ultra@openrouter | 210 | 206 ms | 287 ms | 471 ms | 1195 ms | 2.3 | 0 | 4 | $0.06 | billed | ○ |
| d1.2-ultra | 210 | 118 ms | 184 ms | 461 ms | 531 ms | 3.9 | 0 | 4 | $0.06 | billed |  |
| d1.2 | 210 | 117 ms | 167 ms | 404 ms | 433 ms | 3.5 | 0 | 4 | $0.03 | billed | ○ |
| d1.3-ultra | 210 | 158 ms | 195 ms | 511 ms | 1098 ms | 3.2 | 0 | 4 | $0.06 | billed | ○ |
| decider-1.3@vercel | 210 | 398 ms | 793 ms | 1070 ms | 1470 ms | 2.7 | 1 | 4 | $0.03 | billed |  |
| decider-flash@openrouter | 0 | — | — | — | — | — | — | — | $0.02 | billed | ○ |
| decider@openrouter | 210 | 212 ms | 322 ms | 537 ms | 553 ms | 2.5 | 57 | 4 | $0.03 | billed | ○ |
| decision-1.1@openrouter | 210 | 225 ms | 324 ms | 509 ms | 589 ms | 2.3 | 0 | 4 | $0.05 | billed |  |
| decision-1@openrouter | 210 | 249 ms | 357 ms | 565 ms | 929 ms | 2.3 | 0 | 4 | $0.05 | billed |  |
| drex-max-1.2@vercel | 210 | 381 ms | 475 ms | 651 ms | 763 ms | 1.7 | 0 | 4 | $0.05 | billed | ○ |
| drex-max@openrouter | 210 | 238 ms | 336 ms | 587 ms | 1439 ms | 2.5 | 0 | 4 | $0.10 | billed | ○ |
| elephant@openrouter | 210 | 175 ms | 240 ms | 494 ms | 523 ms | 2.8 | 0 | 4 | $0.06 | billed |  |
| gemini-decision-2@google | 210 | 139 ms | 263 ms | 416 ms | 577 ms | 3.0 | 0 | 4 | $0.16 | estimated |  |
| gemini-decision@google | 210 | 242 ms | 376 ms | 486 ms | 491 ms | 2.0 | 0 | 4 | $0.18 | estimated |  |
| groundhog@openrouter | 210 | 223 ms | 265 ms | 528 ms | 674 ms | 2.4 | 0 | 2 | $0.06 | billed |  |
| heygen-decision@openrouter | 210 | 354 ms | 916 ms | 2102 ms | 3537 ms | 5.9 | 0 | 4 | $0.24 | billed |  |
| jev:1.14 | 210 | 96 ms | 116 ms | 387 ms | 505 ms | 4.0 | 0 | 4 | $0.19 | estimated |  |
| jev:1.16 | 210 | 97 ms | 117 ms | 164 ms | 379 ms | 1.7 | 0 | 4 | $0.19 | estimated | ○ |
| joey@openrouter | 210 | 172 ms | 225 ms | 466 ms | 478 ms | 2.7 | 0 | 4 | $0.02 | billed | ○ |
| kev@openrouter | 210 | 6188 ms | 7728 ms | 8162 ms | 8256 ms | 1.3 | 0 | 4 | $0.04 | billed |  |
| lingdt-fast@openrouter | 210 | 1030 ms | 1136 ms | 1536 ms | 2328 ms | 1.5 | 0 | 2 | $0.0000 | billed | ○ |
| luna@decisions | 210 | 212 ms | 360 ms | 634 ms | 696 ms | 3.0 | 1 | 4 | $0.22 | estimated |  |
| mammoth@openrouter | 210 | 184 ms | 340 ms | 516 ms | 685 ms | 2.8 | 0 | 4 | $0.17 | billed |  |
| mo@vercel | 210 | 356 ms | 441 ms | 1468 ms | 1749 ms | 4.1 | 0 | 4 | $0.07 | billed | ○ |
| reflex@openrouter | 210 | 165 ms | 219 ms | 319 ms | 442 ms | 1.9 | 0 | 4 | $0.07 | billed | ○ |
| span@openrouter | 210 | 560 ms | 707 ms | 918 ms | 964 ms | 1.6 | 0 | 4 | $0.02 | billed |  |
| subq-snap-1.2@vercel | 210 | 198 ms | 264 ms | 378 ms | 396 ms | 1.9 | 0 | 4 | $0.07 | billed | ○ |

Measured on the calls, not the answers: never an objective, only the constraints and the order of candidates the objectives tie (the p90 of each case's slowest call, then API cost). Frontier ○: no other model beats it on all three of the primary objective, API cost per 10k and p99.
Latency is the time from sending to receiving one call that answered (the round trip from here included), without retries or the wait before them. Many calls at once read slower, from the provider's load and this machine's connections: to compare models, measure every candidate again at the same concurrency (`s1flow run <task> --fresh --concurrency N`, the same N for all).
Where the API costs come from: billed: bison@openrouter, clef-2@openrouter, clef-flash@openrouter, clef-omni@openrouter, clef@openrouter, d1-ultra@openrouter, d1.2-ultra, d1.2, d1.3-ultra, decider-1.3@vercel, decider-flash@openrouter, decider@openrouter, decision-1.1@openrouter, decision-1@openrouter, drex-max-1.2@vercel, drex-max@openrouter, elephant@openrouter, groundhog@openrouter, heygen-decision@openrouter, joey@openrouter, kev@openrouter, lingdt-fast@openrouter, mammoth@openrouter, mo@vercel, reflex@openrouter, span@openrouter, subq-snap-1.2@vercel; estimated (recorded tokens times a list price: s1flow.toml's where dated, else the LLM price table's; not a bill): gemini-decision-2@google (list price of 2026-12-16), gemini-decision@google (list price of 2026-11-12), jev:1.14 (list price of 2026-10-03), jev:1.16 (list price of 2026-10-03), luna@decisions (list price of 2026-10-09). Billed and estimated API costs sit side by side, so their differences do not compare as they are.

## API cost and time for these cases

| model | API cost, total | time | per 10k (estimate) | concurrency |
|---|---|---|---|---|
| bison@openrouter | $0.0038 | 24 s (estimated, 210 calls) | 19 min | 2 |
| clef-2@openrouter | $0.01 | 14 s (estimated, 210 calls) | 11 min | 4 |
| clef-flash@openrouter | $0.0011 | 16 s (estimated, 210 calls) | 13 min | 4 |
| clef-omni@openrouter | $0.0073 | 12 s (estimated, 210 calls) | 9 min | 4 |
| clef@openrouter | $0.0099 | 19 s (estimated, 210 calls) | 15 min | 4 |
| d1-ultra@openrouter | $0.0012 | 12 s (estimated, 210 calls) | 9 min | 4 |
| d1.2-ultra | $0.0012 | 7 s (estimated, 210 calls) | 6 min | 4 |
| d1.2 | $0.0006 | 7 s (estimated, 210 calls) | 6 min | 4 |
| d1.3-ultra | $0.0012 | 9 s (estimated, 210 calls) | 7 min | 4 |
| decider-1.3@vercel | $0.0007 | 25 s (estimated, 210 calls) | 20 min | 4 |
| decider@openrouter | $0.0007 | 13 s (estimated, 210 calls) | 10 min | 4 |
| decision-1.1@openrouter | $0.0011 | 13 s (estimated, 210 calls) | 10 min | 4 |
| decision-1@openrouter | $0.0010 | 15 s (estimated, 210 calls) | 12 min | 4 |
| drex-max-1.2@vercel | $0.0011 | 21 s (estimated, 210 calls) | 17 min | 4 |
| drex-max@openrouter | $0.0021 | 13 s (estimated, 210 calls) | 11 min | 4 |
| elephant@openrouter | $0.0013 | 10 s (estimated, 210 calls) | 8 min | 4 |
| gemini-decision-2@google | $0.0033 | 9 s (estimated, 210 calls) | 7 min | 4 |
| gemini-decision@google | $0.0038 | 14 s (estimated, 210 calls) | 11 min | 4 |
| groundhog@openrouter | $0.0013 | 25 s (estimated, 210 calls) | 20 min | 2 |
| heygen-decision@openrouter | $0.0051 | 25 s (estimated, 210 calls) | 20 min | 4 |
| jev:1.14 | $0.0040 | 5 s (estimated, 210 calls) | 4 min | 4 |
| jev:1.16 | $0.0040 | 5 s (estimated, 210 calls) | 4 min | 4 |
| joey@openrouter | $0.0004 | 10 s (estimated, 210 calls) | 8 min | 4 |
| kev@openrouter | $0.0009 | 5 min (estimated, 210 calls) | 4.0 h | 4 |
| lingdt-fast@openrouter | $0.0000 | 2 min (estimated, 210 calls) | 87 min | 2 |
| luna@decisions | $0.0047 | 13 s (estimated, 210 calls) | 10 min | 4 |
| mammoth@openrouter | $0.0036 | 11 s (estimated, 210 calls) | 9 min | 4 |
| mo@vercel | $0.0015 | 21 s (estimated, 210 calls) | 16 min | 4 |
| reflex@openrouter | $0.0015 | 9 s (estimated, 210 calls) | 7 min | 4 |
| span@openrouter | $0.0004 | 29 s (estimated, 210 calls) | 23 min | 4 |
| subq-snap-1.2@vercel | $0.0014 | 11 s (estimated, 210 calls) | 9 min | 4 |

Measured: the wall time of a run that called every case. When every answer came from the cache, estimated as the calls' time summed and divided by the concurrency. The time depends more on the concurrency and the provider's rate limit than on the model.

Coverage: answering the most probable first, the largest share whose sure accuracy keeps the target 95%. The cut is chosen on each CV fold's fit side and measured on its eval side. The lower bound is a one-sided 95% Clopper-Pearson; [ ] is a 95% bootstrap interval.
Scored: every labelled dev case the model answered or refused; held-out test results come only when a candidate is adopted. Refused: the share of the scored cases the model refused or does not support, each counted as no answer (wrong, and never sure). Failed counts calls.

## Wrong at a high probability (0.9 or more)

**bison@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p108 | contradiction | neutral | 0.90 | 広場のゾウの像に女の子が乗っています。 |

**clef-2@openrouter** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1392 | contradiction | entailment | 0.96 | 駅のプラットホームに電車が停車するところでず。 |
| p1106 | entailment | neutral | 0.95 | 冬の雪山をスキーヤーが滑っています。 |

**clef-flash@openrouter** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1106 | entailment | neutral | 0.92 | 冬の雪山をスキーヤーが滑っています。 |
| p2094 | contradiction | neutral | 0.92 | 青い靴を履いた男性の集団がいます。 |

**clef-omni@openrouter** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p57 | contradiction | neutral | 0.91 | バットを振り下ろしたバッターがいます。 |
| p670 | contradiction | neutral | 0.91 | たくさんの人が凧を見上げています。 |
| p1857 | contradiction | neutral | 0.90 | お皿には数種類のフルーツが盛られています。 |

**clef@openrouter** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p66 | neutral | entailment | 0.91 | 駅のホームに止まった列車の横に人が立っています。 |
| p1851 | contradiction | neutral | 0.90 | 小鳥たちが道に落ちたパンをつついています。 |

**d1.3-ultra** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1106 | entailment | neutral | 0.92 | 冬の雪山をスキーヤーが滑っています。 |

**decider-flash@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1852 | contradiction | neutral | 0.92 | 小鳥たちが道に落ちたパンをつついています。 |

**decider@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1392 | contradiction | entailment | 0.92 | 駅のプラットホームに電車が停車するところでず。 |

**decision-1.1@openrouter** (4)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p108 | contradiction | neutral | 0.99 | 広場のゾウの像に女の子が乗っています。 |
| p1106 | entailment | neutral | 0.99 | 冬の雪山をスキーヤーが滑っています。 |
| p1852 | contradiction | neutral | 0.96 | 小鳥たちが道に落ちたパンをつついています。 |
| p1160 | contradiction | neutral | 0.96 | 帽子 が木の枝の上でぶら下がっています。 |

**decision-1@openrouter** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1106 | entailment | neutral | 0.99 | 冬の雪山をスキーヤーが滑っています。 |
| p1852 | contradiction | neutral | 0.92 | 小鳥たちが道に落ちたパンをつついています。 |
| p1933 | entailment | neutral | 0.92 | 広い草原の中に２頭の象が歩いている。 |

**drex-max@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1392 | contradiction | entailment | 0.94 | 駅のプラットホームに電車が停車するところでず。 |

**elephant@openrouter** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1106 | entailment | neutral | 0.98 | 冬の雪山をスキーヤーが滑っています。 |
| p1852 | contradiction | neutral | 0.95 | 小鳥たちが道に落ちたパンをつついています。 |

**gemini-decision-2@google** (8)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p108 | contradiction | neutral | 0.97 | 広場のゾウの像に女の子が乗っています。 |
| p1106 | entailment | neutral | 0.96 | 冬の雪山をスキーヤーが滑っています。 |
| p417 | entailment | neutral | 0.94 | 時計台の屋根に風見鶏が付いています。 |
| p1707 | entailment | neutral | 0.93 | 砂浜を一匹の犬がゆっくりと歩いています。 |
| p1670 | contradiction | neutral | 0.93 | オリーブなどを乗せた焼かれたお好み焼きがあります。 |
| p2152 | entailment | neutral | 0.93 | お札にハサミで切れ込みを入れています。 |
| p1852 | contradiction | neutral | 0.92 | 小鳥たちが道に落ちたパンをつついています。 |
| p1366 | contradiction | neutral | 0.92 | 2頭のシロクマが水の中であばれています。 |

**gemini-decision@google** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1852 | contradiction | neutral | 0.93 | 小鳥たちが道に落ちたパンをつついています。 |

**groundhog@openrouter** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1106 | entailment | neutral | 0.99 | 冬の雪山をスキーヤーが滑っています。 |
| p108 | contradiction | neutral | 0.95 | 広場のゾウの像に女の子が乗っています。 |
| p1851 | contradiction | neutral | 0.92 | 小鳥たちが道に落ちたパンをつついています。 |

**jev:1.14** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1852 | contradiction | neutral | 0.99 | 小鳥たちが道に落ちたパンをつついています。 |
| p1106 | entailment | neutral | 0.98 | 冬の雪山をスキーヤーが滑っています。 |
| p2094 | contradiction | neutral | 0.98 | 青い靴を履いた男性の集団がいます。 |
| p108 | contradiction | neutral | 0.96 | 広場のゾウの像に女の子が乗っています。 |
| p224 | entailment | neutral | 0.92 | 机上に携帯電話が四つ置かれています。 |

**jev:1.16** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1106 | entailment | neutral | 0.99 | 冬の雪山をスキーヤーが滑っています。 |
| p108 | contradiction | neutral | 0.91 | 広場のゾウの像に女の子が乗っています。 |
| p909 | contradiction | neutral | 0.91 | 洗面所にバッグを持った女の子がいます。 |
| p2094 | contradiction | neutral | 0.90 | 青い靴を履いた男性の集団がいます。 |
| p2152 | entailment | neutral | 0.90 | お札にハサミで切れ込みを入れています。 |

**kev@openrouter** (11)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1106 | entailment | neutral | 0.99 | 冬の雪山をスキーヤーが滑っています。 |
| p1852 | contradiction | neutral | 0.99 | 小鳥たちが道に落ちたパンをつついています。 |
| p1160 | contradiction | neutral | 0.98 | 帽子 が木の枝の上でぶら下がっています。 |
| p1159 | contradiction | neutral | 0.98 | 傘 が木の枝の上でぶら下がっています。 |
| p224 | entailment | neutral | 0.96 | 机上に携帯電話が四つ置かれています。 |
| p108 | contradiction | neutral | 0.94 | 広場のゾウの像に女の子が乗っています。 |
| p1857 | contradiction | neutral | 0.94 | お皿には数種類のフルーツが盛られています。 |
| p1068 | neutral | entailment | 0.93 | 机の上にパソコンや本などがあります。 |

**lingdt-fast@openrouter** (19)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1085 | neutral | contradiction | 1.00 | クマがコンクリートの上に座っています。 |
| p896 | neutral | entailment | 1.00 | 吹雪の中で傘をさした人々が立っています。 |
| p825 | neutral | entailment | 1.00 | 女性が３人傘をさしています。 |
| p2299 | neutral | entailment | 0.99 | テニスコートで男性がボールを打ち返そうとしています。 |
| p1089 | neutral | entailment | 0.99 | 食べ終わったお皿の向こうで犬がテーブルに顎を乗せています。 |
| p1170 | neutral | entailment | 0.98 | テーブルの上に皿に盛られたドーナツが置かれています。 |
| p1199 | neutral | entailment | 0.98 | トレーの上に、ホットドッグやライスなどを乗せたお皿が乗っています。 |
| p66 | neutral | entailment | 0.96 | 駅のホームに止まった列車の横に人が立っています。 |

**luna@decisions** (22)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1119 | contradiction | neutral | 0.99 | １台のバスが停留所を去りました。 |
| p108 | contradiction | neutral | 0.99 | 広場のゾウの像に女の子が乗っています。 |
| p1366 | contradiction | neutral | 0.98 | 2頭のシロクマが水の中であばれています。 |
| p1106 | entailment | neutral | 0.97 | 冬の雪山をスキーヤーが滑っています。 |
| p20 | contradiction | neutral | 0.97 | ソファーに座っている女の子の前で、犬が座っています。 |
| p1852 | contradiction | neutral | 0.97 | 小鳥たちが道に落ちたパンをつついています。 |
| p1857 | contradiction | neutral | 0.97 | お皿には数種類のフルーツが盛られています。 |
| p936 | contradiction | neutral | 0.97 | スキーで雪山を登っている人がいます。 |

**mammoth@openrouter** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1852 | contradiction | neutral | 0.91 | 小鳥たちが道に落ちたパンをつついています。 |
| p108 | contradiction | neutral | 0.90 | 広場のゾウの像に女の子が乗っています。 |

**mo@vercel** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p825 | neutral | entailment | 0.97 | 女性が３人傘をさしています。 |
| p1392 | contradiction | entailment | 0.97 | 駅のプラットホームに電車が停車するところでず。 |
| p1106 | entailment | neutral | 0.95 | 冬の雪山をスキーヤーが滑っています。 |

**reflex@openrouter** (7)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1392 | contradiction | entailment | 1.00 | 駅のプラットホームに電車が停車するところでず。 |
| p1106 | entailment | neutral | 0.99 | 冬の雪山をスキーヤーが滑っています。 |
| p909 | contradiction | entailment | 0.99 | 洗面所にバッグを持った女の子がいます。 |
| p1852 | contradiction | neutral | 0.98 | 小鳥たちが道に落ちたパンをつついています。 |
| p825 | neutral | entailment | 0.97 | 女性が３人傘をさしています。 |
| p2238 | neutral | entailment | 0.96 | 野球の選手が、ハイタッチをしています。 |
| p1830 | entailment | neutral | 0.90 | 扉のそばの壁に五つの掛け時計が掛かっています。 |

**span@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p108 | contradiction | neutral | 0.97 | 広場のゾウの像に女の子が乗っています。 |
| p1106 | entailment | neutral | 0.96 | 冬の雪山をスキーヤーが滑っています。 |
| p1851 | contradiction | neutral | 0.94 | 小鳥たちが道に落ちたパンをつついています。 |
| p2094 | contradiction | neutral | 0.94 | 青い靴を履いた男性の集団がいます。 |
| p1852 | contradiction | neutral | 0.93 | 小鳥たちが道に落ちたパンをつついています。 |

**subq-snap-1.2@vercel** (4)

| id | label | answer | probability | case |
|---|---|---|---|---|
| p1392 | contradiction | entailment | 0.97 | 駅のプラットホームに電車が停車するところでず。 |
| p1106 | entailment | neutral | 0.94 | 冬の雪山をスキーヤーが滑っています。 |
| p1707 | entailment | neutral | 0.92 | 砂浜を一匹の犬がゆっくりと歩いています。 |
| p1516 | entailment | neutral | 0.92 | 貨物列車が山の前の線路の上にいます。 |


## Wrong, or right under 0.9

- bison@openrouter: 15 wrong, 58 right under 0.9, of 210
- clef-2@openrouter: 19 wrong, 65 right under 0.9, of 210
- clef-flash@openrouter: 48 wrong, 124 right under 0.9, of 210
- clef-omni@openrouter: 41 wrong, 126 right under 0.9, of 210
- clef@openrouter: 29 wrong, 87 right under 0.9, of 210
- d1-ultra@openrouter: 17 wrong, 133 right under 0.9, of 210
- d1.2-ultra: 20 wrong, 122 right under 0.9, of 210
- d1.2: 22 wrong, 150 right under 0.9, of 210
- d1.3-ultra: 19 wrong, 102 right under 0.9, of 210
- decider-1.3@vercel: 19 wrong, 60 right under 0.9, of 210
- decider-flash@openrouter: 18 wrong, 74 right under 0.9, of 210
- decider@openrouter: 17 wrong, 54 right under 0.9, of 210
- decision-1.1@openrouter: 35 wrong, 51 right under 0.9, of 210
- decision-1@openrouter: 30 wrong, 41 right under 0.9, of 210
- drex-max-1.2@vercel: 15 wrong, 78 right under 0.9, of 210
- drex-max@openrouter: 12 wrong, 39 right under 0.9, of 210
- elephant@openrouter: 23 wrong, 59 right under 0.9, of 210
- gemini-decision-2@google: 28 wrong, 57 right under 0.9, of 210
- gemini-decision@google: 25 wrong, 88 right under 0.9, of 210
- groundhog@openrouter: 26 wrong, 46 right under 0.9, of 210
- heygen-decision@openrouter: 10 wrong, 84 right under 0.9, of 210
- jev:1.14: 37 wrong, 62 right under 0.9, of 210
- jev:1.16: 29 wrong, 39 right under 0.9, of 210
- joey@openrouter: 49 wrong, 122 right under 0.9, of 210
- kev@openrouter: 38 wrong, 60 right under 0.9, of 210
- lingdt-fast@openrouter: 50 wrong, 32 right under 0.9, of 210
- luna@decisions: 50 wrong, 61 right under 0.9, of 210
- mammoth@openrouter: 16 wrong, 56 right under 0.9, of 210
- mo@vercel: 10 wrong, 35 right under 0.9, of 210
- reflex@openrouter: 12 wrong, 15 right under 0.9, of 210
- span@openrouter: 48 wrong, 97 right under 0.9, of 210
- subq-snap-1.2@vercel: 20 wrong, 45 right under 0.9, of 210

Each one, with the label, the answer, its probability and the three likeliest answers: `unsure_or_wrong` in the JSON beside this file; `cases` there holds each case's state and its rationale.

## Cases the models disagree on (12 of 132)

| id | label | bison@openrouter | clef-2@openrouter | clef-flash@openrouter | clef-omni@openrouter | clef@openrouter | d1-ultra@openrouter | d1.2-ultra | d1.2 | d1.3-ultra | decider-1.3@vercel | decider-flash@openrouter | decider@openrouter | decision-1.1@openrouter | decision-1@openrouter | drex-max-1.2@vercel | drex-max@openrouter | elephant@openrouter | gemini-decision-2@google | gemini-decision@google | groundhog@openrouter | heygen-decision@openrouter | jev:1.14 | jev:1.16 | joey@openrouter | kev@openrouter | lingdt-fast@openrouter | luna@decisions | mammoth@openrouter | mo@vercel | reflex@openrouter | span@openrouter | subq-snap-1.2@vercel | case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| p1127 | neutral | neutral (0.94) | neutral (0.93) | neutral (0.76) | neutral (0.78) | neutral (0.92) | neutral (0.86) | neutral (0.93) | neutral (0.78) | neutral (0.91) | neutral (0.98) | neutral (0.94) | neutral (0.98) | neutral (0.99) | neutral (0.98) | neutral (0.96) | neutral (0.96) | neutral (0.96) | neutral (0.97) | neutral (0.90) | neutral (0.97) | neutral (0.94) | neutral (1.00) | neutral (0.99) | neutral (0.87) | neutral (0.96) | entailment (0.68) | neutral (1.00) | neutral (0.84) | neutral (0.94) | neutral (0.99) | neutral (0.92) | neutral (1.00) | お皿の上にたくさんのフライドポテトとハンバーガーが盛り付けられています。 |
| p1179 | contradiction | contradiction (0.97) | neutral (0.80) | contradiction (0.97) | contradiction (0.89) | contradiction (0.96) | contradiction (0.94) | contradiction (0.73) | contradiction (0.88) | contradiction (0.93) | contradiction (0.99) | contradiction (0.99) | contradiction (1.00) | contradiction (0.97) | contradiction (1.00) | contradiction (0.99) | contradiction (1.00) | contradiction (1.00) | contradiction (0.95) | contradiction (0.99) | contradiction (0.99) | contradiction (0.99) | contradiction (0.88) | contradiction (0.50) | contradiction (0.71) | contradiction (0.98) | contradiction (1.00) | contradiction (0.51) | contradiction (0.99) | contradiction (1.00) | contradiction (1.00) | contradiction (0.82) | contradiction (1.00) | 野球のユニフォームを着た二人の男性がベンチに座っています。 |
| p1325 | neutral | neutral (0.99) | neutral (0.91) | neutral (0.83) | neutral (0.76) | neutral (0.88) | neutral (0.87) | neutral (0.88) | neutral (0.84) | neutral (0.81) | neutral (0.99) | neutral (0.95) | neutral (0.97) | neutral (1.00) | neutral (0.99) | neutral (0.91) | neutral (0.98) | neutral (0.98) | neutral (0.97) | neutral (0.95) | neutral (0.99) | neutral (0.97) | neutral (1.00) | neutral (1.00) | neutral (0.86) | neutral (0.76) | contradiction (0.95) | neutral (0.99) | neutral (0.98) | neutral (0.99) | neutral (1.00) | neutral (0.96) | neutral (1.00) | 白いキッチンの窓から光が差し込んでいる。 |
| p1359 | neutral | neutral (0.98) | neutral (0.94) | neutral (0.94) | neutral (0.93) | neutral (0.96) | neutral (0.91) | neutral (0.91) | neutral (0.88) | neutral (0.91) | neutral (0.99) | neutral (0.94) | neutral (0.99) | neutral (1.00) | neutral (1.00) | neutral (0.97) | neutral (0.99) | neutral (0.96) | neutral (0.96) | neutral (0.90) | neutral (0.99) | neutral (0.94) | neutral (1.00) | neutral (1.00) | neutral (0.75) | neutral (0.96) | contradiction (0.94) | neutral (0.99) | neutral (0.95) | neutral (0.99) | neutral (1.00) | neutral (0.95) | neutral (1.00) | サンドイッチとナイフが置いてあります。 |
| p140 | contradiction | contradiction (0.72) | contradiction (0.86) | contradiction (0.78) | contradiction (0.92) | contradiction (0.94) | contradiction (0.75) | neutral (0.65) | contradiction (0.65) | contradiction (0.74) | contradiction (0.69) | contradiction (0.98) | contradiction (0.80) | neutral (0.58) | contradiction (0.97) | contradiction (0.80) | contradiction (0.95) | contradiction (0.99) | contradiction (0.50) | contradiction (0.90) | contradiction (0.95) | contradiction (0.70) | contradiction (0.51) | contradiction (0.78) | contradiction (0.83) | contradiction (0.98) | contradiction (1.00) | neutral (0.91) | contradiction (0.85) | contradiction (0.98) | contradiction (1.00) | neutral (0.55) | contradiction (0.64) | 女の子の前に３枚のトーストが置いてあります。 |
| p1538 | neutral | neutral (0.99) | neutral (0.94) | neutral (0.90) | neutral (0.83) | neutral (0.85) | neutral (0.90) | neutral (0.83) | neutral (0.91) | neutral (0.93) | neutral (0.99) | neutral (0.95) | neutral (0.98) | neutral (1.00) | neutral (1.00) | neutral (0.98) | neutral (0.97) | neutral (0.99) | neutral (0.98) | neutral (0.88) | neutral (0.99) | neutral (0.95) | neutral (1.00) | neutral (0.99) | neutral (0.76) | neutral (0.98) | contradiction (0.63) | neutral (0.94) | neutral (0.99) | neutral (0.99) | neutral (1.00) | neutral (0.95) | neutral (1.00) | 黒いマグカップの横に、マウスが置いてあります。 |
| p1559 | neutral | neutral (0.97) | neutral (0.79) | neutral (0.84) | neutral (0.89) | neutral (0.92) | neutral (0.86) | neutral (0.73) | neutral (0.86) | neutral (0.62) | neutral (0.78) | neutral (0.92) | neutral (0.58) | neutral (1.00) | neutral (1.00) | neutral (0.53) | neutral (0.54) | neutral (0.97) | neutral (0.97) | neutral (0.95) | neutral (0.99) | neutral (0.92) | neutral (0.99) | neutral (1.00) | neutral (0.83) | neutral (0.96) | contradiction (0.67) | neutral (1.00) | neutral (0.92) | neutral (0.62) | neutral (0.98) | neutral (0.98) | contradiction (0.70) | 木でできた部屋にある長方形の窓から、大きな木が見えます。 |
| p1721 | contradiction | contradiction (0.83) | contradiction (0.93) | contradiction (0.77) | contradiction (0.91) | contradiction (0.63) | contradiction (0.80) | contradiction (0.53) | contradiction (0.78) | contradiction (0.77) | contradiction (0.76) | contradiction (0.96) | contradiction (0.88) | neutral (0.57) | contradiction (0.97) | contradiction (0.80) | contradiction (0.95) | contradiction (0.99) | contradiction (0.70) | contradiction (0.77) | contradiction (0.94) | contradiction (0.88) | contradiction (0.61) | neutral (0.60) | contradiction (0.92) | contradiction (0.80) | contradiction (1.00) | contradiction (0.59) | contradiction (0.88) | contradiction (0.95) | contradiction (0.99) | contradiction (0.79) | contradiction (0.91) | ソファーの上に猫と布と枕があります。 |
| p1763 | contradiction | contradiction (0.99) | contradiction (0.91) | neutral (0.54) | contradiction (0.87) | contradiction (0.74) | contradiction (0.87) | contradiction (0.88) | contradiction (0.80) | contradiction (0.86) | contradiction (0.99) | contradiction (0.97) | contradiction (0.98) | contradiction (1.00) | contradiction (1.00) | contradiction (0.91) | contradiction (0.99) | contradiction (0.98) | contradiction (0.94) | contradiction (0.80) | contradiction (0.99) | contradiction (0.84) | contradiction (0.95) | contradiction (0.99) | contradiction (0.87) | contradiction (0.97) | contradiction (1.00) | contradiction (0.73) | contradiction (1.00) | contradiction (0.98) | contradiction (1.00) | contradiction (0.94) | contradiction (0.97) | 雪の上をフライングディスクを咥えた犬が走っています。 |
| p1877 | entailment | entailment (1.00) | entailment (0.98) | entailment (0.89) | entailment (0.87) | entailment (0.95) | entailment (0.90) | entailment (0.93) | entailment (0.89) | entailment (0.91) | entailment (0.97) | entailment (0.95) | entailment (0.96) | entailment (0.92) | entailment (0.95) | entailment (0.91) | entailment (0.97) | entailment (0.95) | entailment (0.94) | entailment (0.99) | entailment (0.96) | entailment (0.97) | entailment (0.96) | entailment (0.99) | entailment (0.95) | entailment (0.84) | entailment (0.96) | entailment (1.00) | entailment (0.97) | entailment (0.99) | entailment (1.00) | contradiction (0.46) | entailment (0.99) | テーブルの上にひまわりで飾られた花瓶が置いてあります。 |
| p1961 | neutral | neutral (0.93) | neutral (0.96) | neutral (0.65) | neutral (0.87) | neutral (0.97) | neutral (0.90) | neutral (0.91) | neutral (0.83) | neutral (0.95) | neutral (0.99) | neutral (0.94) | neutral (0.98) | neutral (0.99) | neutral (0.99) | neutral (0.96) | neutral (0.98) | neutral (0.97) | neutral (0.98) | neutral (0.98) | neutral (0.97) | neutral (0.99) | neutral (1.00) | neutral (1.00) | neutral (0.89) | neutral (0.97) | entailment (0.57) | neutral (1.00) | neutral (0.96) | neutral (0.99) | neutral (1.00) | neutral (0.95) | neutral (0.99) | ドーナツ屋さんのショーウインドーには、色とりどりのドーナツが並んでいる。 |
| p1975 | contradiction | contradiction (0.99) | contradiction (0.96) | contradiction (0.93) | contradiction (0.92) | contradiction (0.93) | contradiction (0.93) | contradiction (0.96) | contradiction (0.88) | contradiction (0.96) | contradiction (0.98) | contradiction (0.94) | contradiction (0.98) | contradiction (0.99) | contradiction (1.00) | contradiction (0.92) | contradiction (0.98) | contradiction (0.99) | contradiction (0.99) | contradiction (0.99) | contradiction (0.99) | contradiction (0.95) | contradiction (0.99) | contradiction (1.00) | contradiction (0.48) | contradiction (0.97) | neutral (0.65) | contradiction (0.99) | contradiction (1.00) | contradiction (0.99) | contradiction (1.00) | contradiction (0.91) | contradiction (1.00) | 森の中で、１頭の牛が立ち、もう１頭の牛が横たわっています。 |
