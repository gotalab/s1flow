# enrico-screen

2026-12-17 · 154 labelled dev cases (form 9, gallery 9, menu 9, settings 9, bare 8, chat 8, editor 8, list 8, more) · split: stratified k-fold (no test case among these: CV numbers only) · source: Enrico (labels MIT) on Rico screenshots (CC BY 4.0): up to 12 screens per design topic, mislabelled ones replaced

mo@vercel has the highest coverage at 90% accuracy, 63% [55, 71] (API cost $0.31 per 10k, p99 3284ms). Its interval overlaps with decider-1.3@vercel, heygen-decision@openrouter, elephant@openrouter, decider@openrouter, drex-max-1.2@vercel, gemini-decision@google, groundhog@openrouter, jev, drex-max@openrouter, jev:1.14, bison@openrouter, mammoth@openrouter, clef-flash@openrouter, clef@openrouter, decider-flash@openrouter, subq-snap-1.2@vercel, gemini-decision-2@google, decision-1.1@openrouter, d1.2, d1-ultra@openrouter, d1.3-ultra, reflex@openrouter, d1.2-ultra: the objective cannot tell them apart; interval overlap does not establish equivalence. Ordered by task.py's tiebreak (accuracy (all)), decider-1.3@vercel comes first (API cost $0.15 per 10k, p99 1174ms). The highest raw accuracy (dev) is decider-1.3@vercel's, 75% [68, 82].

## Comparison

| model | scored | accuracy (all) | macro-F1 | AUROC | ECE | coverage | sure accuracy (lower bound) | refused | failed |
|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 154 | 70.8% [64, 78] | 0.71 | 0.98 | 0.07 | 58% [51, 66] | 90.0% (83.2%) | 0.0% (0/154) | 0/154 |
| clef-2@openrouter | 154 | 68.8% [62, 76] | 0.71 | 0.97 | 0.09 | 44% [36, 52] | 89.7% (81.5%) | 0.0% (0/154) | 0/154 |
| clef-flash@openrouter | 154 | 70.8% [63, 78] | 0.71 | 0.97 | 0.06 | 49% [42, 57] | 86.8% (78.7%) | 0.0% (0/154) | 0/154 |
| clef-omni@openrouter | 154 | 66.2% [59, 73] | 0.67 | 0.97 | 0.13 | 43% [35, 51] | 86.4% (77.4%) | 0.0% (0/154) | 0/154 |
| clef@openrouter | 154 | 70.8% [64, 77] | 0.71 | 0.98 | 0.06 | 47% [40, 55] | 91.8% (84.4%) | 0.0% (0/154) | 0/154 |
| d1-ultra@openrouter | 154 | 64.9% [57, 73] | 0.66 | 0.97 | 0.12 | 52% [44, 60] | 90.0% (82.7%) | 0.0% (0/154) | 0/154 |
| d1.2-ultra | 154 | 60.4% [53, 68] | 0.62 | 0.97 | 0.11 | 47% [40, 55] | 89.0% (81.1%) | 0.0% (0/154) | 0/154 |
| d1.2 | 154 | 66.2% [58, 74] | 0.68 | 0.97 | 0.11 | 49% [41, 56] | 88.0% (80.0%) | 0.0% (0/154) | 0/154 |
| d1.3-ultra | 154 | 64.9% [58, 73] | 0.66 | 0.97 | 0.11 | 52% [44, 60] | 88.8% (81.2%) | 0.0% (0/154) | 0/154 |
| decider-1.3@vercel | 154 | 75.3% [68, 82] | 0.76 | 0.99 | 0.07 | 58% [51, 66] | 90.0% (83.2%) | 0.0% (0/154) | 0/154 |
| decider-flash@openrouter | 154 | 70.1% [63, 77] | 0.72 | 0.98 | 0.05 | 53% [45, 61] | 90.2% (83.1%) | 0.0% (0/154) | 0/154 |
| decider@openrouter | 154 | 72.7% [65, 80] | 0.74 | 0.99 | 0.10 | 54% [46, 62] | 91.6% (84.7%) | 0.0% (0/154) | 0/154 |
| decision-1.1@openrouter | 154 | 68.2% [60, 75] | 0.69 | 0.98 | 0.04 | 49% [41, 57] | 88.2% (80.2%) | 0.0% (0/154) | 0/154 |
| drex-max-1.2@vercel | 154 | 71.4% [64, 79] | 0.72 | 0.98 | 0.06 | 60% [53, 68] | 89.2% (82.4%) | 0.0% (0/154) | 0/154 |
| drex-max@openrouter | 154 | 71.4% [64, 78] | 0.71 | 0.98 | 0.09 | 47% [40, 55] | 86.3% (77.9%) | 0.0% (0/154) | 0/154 |
| elephant@openrouter | 154 | 72.7% [66, 79] | 0.73 | 0.98 | 0.07 | 62% [54, 69] | 89.5% (82.8%) | 0.0% (0/154) | 0/154 |
| gemini-decision-2@google | 154 | 68.2% [61, 75] | 0.69 | 0.98 | 0.11 | 57% [49, 65] | 89.8% (82.8%) | 0.0% (0/154) | 0/154 |
| gemini-decision@google | 154 | 71.4% [64, 79] | 0.70 | 0.98 | 0.06 | 50% [42, 58] | 89.6% (82.0%) | 0.0% (0/154) | 0/154 |
| groundhog@openrouter | 154 | 71.4% [64, 79] | 0.72 | 0.98 | 0.08 | 49% [42, 57] | 90.8% (83.4%) | 0.0% (0/154) | 0/154 |
| heygen-decision@openrouter | 154 | 74.7% [68, 82] | 0.74 | 0.98 | 0.09 | 47% [40, 55] | 91.8% (84.4%) | 0.0% (0/154) | 0/154 |
| jev | 154 | 71.4% [64, 78] | 0.71 | 0.96 | 0.07 | 49% [41, 56] | 86.7% (78.4%) | 0.0% (0/154) | 0/154 |
| jev:1.14 | 154 | 71.4% [64, 79] | 0.71 | 0.96 | 0.09 | 47% [39, 55] | 89.0% (81.1%) | 0.0% (0/154) | 0/154 |
| jev:1.16 | 154 | 68.8% [61, 76] | 0.69 | 0.96 | 0.11 | 45% [38, 53] | 87.1% (78.6%) | 0.0% (0/154) | 0/154 |
| joey@openrouter | 154 | 57.8% [50, 66] | 0.59 | 0.95 | 0.15 | 29% [22, 36] | 88.6% (77.6%) | 0.0% (0/154) | 0/154 |
| luna@decisions | 154 | 69.5% [62, 77] | 0.70 | 0.95 | 0.19 | 27% [19, 34] | 85.4% (73.1%) | 0.0% (0/154) | 0/154 |
| mammoth@openrouter | 154 | 70.8% [64, 78] | 0.71 | 0.98 | 0.10 | 51% [43, 58] | 88.5% (80.7%) | 0.0% (0/154) | 0/154 |
| mo@vercel | 154 | 71.4% [64, 79] | 0.71 | 0.98 | 0.07 | 63% [55, 71] | 89.7% (83.1%) | 0.0% (0/154) | 0/154 |
| reflex@openrouter | 154 | 64.9% [57, 72] | 0.66 | 0.98 | 0.12 | 49% [41, 57] | 86.8% (78.7%) | 0.0% (0/154) | 0/154 |
| span@openrouter | 154 | 66.2% [59, 73] | 0.68 | 0.96 | 0.13 | 32% [25, 39] | 90.0% (80.1%) | 0.0% (0/154) | 0/154 |
| subq-snap-1.2@vercel | 154 | 69.5% [62, 76] | 0.71 | 0.98 | 0.05 | 61% [53, 69] | 88.3% (81.4%) | 0.0% (0/154) | 0/154 |

Answered by: bison@openrouter = baseten/bison-1-20261120; clef-2@openrouter = cloudflare/clef-2-20261211; clef-flash@openrouter = cloudflare/clef-flash; clef-omni@openrouter = cloudflare/clef-omni-20261009; clef@openrouter = cloudflare/clef; d1-ultra@openrouter = liquid/d1-ultra-20261015; d1.2-ultra = d1.2-ultra; d1.2 = d1.2; d1.3-ultra = d1.3-ultra; decider-1.3@vercel = perplexity/pplx-decider-v1.3; decider-flash@openrouter = perplexity/pplx-decider-flash-v1.2-20261016; decider@openrouter = perplexity/pplx-decider-v1.2-20261016; decision-1.1@openrouter = microsoft/microsoft-decision-1.1-20261117; drex-max-1.2@vercel = nace-ai/drex-max-v1.2; drex-max@openrouter = nace-ai/drex-max-20261016; elephant@openrouter = baseten/elephant-1-20261021; gemini-decision-2@google = gemini-decision-2; gemini-decision@google = gemini-decision-1; groundhog@openrouter = baseten/groundhog-1-20261120; heygen-decision@openrouter = heygen/heygen-decision-1-20261112; jev = jev-1.14.0; jev:1.14 = jev-1.14.0; jev:1.16 = jev-1.16.0; joey@openrouter = baseten/joey-1-20261029; luna@decisions = gpt-6-luna; mammoth@openrouter = baseten/mammoth-1-20261021; mo@vercel = modaic/mo; reflex@openrouter = morph/reflex-20261103; span@openrouter = respan/span-02-20261015; subq-snap-1.2@vercel = subquadratic/subq-snap-1.2. To compare versions, run each by name: `s1flow run <task> --models jev:1.14`.

## Objectives and constraints

| model | coverage at 90% accuracy | accuracy (all) | rule | constraints |
|---|---|---|---|---|
| decider-1.3@vercel = | 58% [51, 66] | 75% [68, 82] | 0.66 | met |
| heygen-decision@openrouter = | 47% [40, 55] | 75% [68, 82] | 0.87 | met |
| elephant@openrouter = | 62% [54, 69] | 73% [66, 79] | 0.73 | met |
| decider@openrouter = | 54% [46, 62] | 73% [65, 80] | 0.64 | met |
| mo@vercel = | 63% [55, 71] | 71% [64, 79] | 0.72 | met |
| drex-max-1.2@vercel = | 60% [53, 68] | 71% [64, 79] | 0.60 | met |
| gemini-decision@google = | 50% [42, 58] | 71% [64, 79] | 0.70 | met |
| groundhog@openrouter = | 49% [42, 57] | 71% [64, 79] | 0.88 | met |
| jev = | 49% [41, 56] | 71% [64, 78] | 0.82 | met |
| drex-max@openrouter = | 47% [40, 55] | 71% [64, 78] | 0.85 | met |
| jev:1.14 = | 47% [39, 55] | 71% [64, 79] | 0.82 | met |
| bison@openrouter = | 58% [51, 66] | 71% [64, 78] | 0.72 | met |
| mammoth@openrouter = | 51% [43, 58] | 71% [64, 78] | 0.81 | met |
| clef-flash@openrouter = | 49% [42, 57] | 71% [63, 78] | 0.77 | met |
| clef@openrouter = | 47% [40, 55] | 71% [64, 77] | 0.73 | met |
| decider-flash@openrouter = | 53% [45, 61] | 70% [63, 77] | 0.66 | met |
| subq-snap-1.2@vercel = | 61% [53, 69] | 69% [62, 76] | 0.62 | met |
| gemini-decision-2@google = | 57% [49, 65] | 68% [61, 75] | 0.62 | met |
| decision-1.1@openrouter = | 49% [41, 57] | 68% [60, 75] | 0.75 | met |
| d1.2 = | 49% [41, 56] | 66% [58, 74] | 0.56 | met |
| d1-ultra@openrouter = | 52% [44, 60] | 65% [57, 73] | 0.59 | met |
| d1.3-ultra = | 52% [44, 60] | 65% [58, 73] | 0.52 | met |
| reflex@openrouter = | 49% [41, 57] | 65% [57, 72] | 0.83 | met |
| d1.2-ultra = | 47% [40, 55] | 60% [53, 68] | 0.60 | met |
| jev:1.16 | 45% [38, 53] | 69% [61, 76] | 0.92 | met |
| clef-2@openrouter | 44% [36, 52] | 69% [62, 76] | 0.85 | met |
| clef-omni@openrouter | 43% [35, 51] | 66% [59, 73] | 0.68 | met |
| span@openrouter | 32% [25, 39] | 66% [59, 73] | 0.89 | met |
| joey@openrouter | 29% [22, 36] | 58% [50, 66] | 0.88 | met |
| luna@decisions | 27% [19, 34] | 69% [62, 77] | 1.00 | met |

= marks the models whose interval on the primary objective (leftmost) overlaps the best one's; task.py's tiebreak orders them (its objectives read the way the primary sets; latency is p90, compared only when all were measured alike; API cost per 10k, the Calls section), and without one they are listed by name. Every objective is measured on the answers. The threshold is the min probability (Coverage) or P(positive) cut (on a yes/no question, every objective but Coverage and AUROC) the primary objective sets, among those that keep the task's floors (min_precision, min_recall) where it sets any; their shares are out of fold, so they can pass a floor a little.

## Calls (latency and API cost)

| model | calls | p50 | p90 | p99 | max | spread (p99/p50) | retried | concurrency | API cost per 10k | source | frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 154 | 446 ms | 527 ms | 640 ms | 679 ms | 1.4 | 0 | 2 | $0.90 | billed |  |
| clef-2@openrouter | 154 | 474 ms | 796 ms | 1229 ms | 1419 ms | 2.6 | 0 | 4 | $2.42 | billed |  |
| clef-flash@openrouter | 154 | 403 ms | 586 ms | 990 ms | 1196 ms | 2.5 | 0 | 4 | $0.27 | billed |  |
| clef-omni@openrouter | 154 | 344 ms | 585 ms | 876 ms | 2387 ms | 2.5 | 0 | 4 | $1.51 | billed |  |
| clef@openrouter | 154 | 405 ms | 711 ms | 1074 ms | 1093 ms | 2.7 | 0 | 4 | $2.19 | billed |  |
| d1-ultra@openrouter | 154 | 2354 ms | 7364 ms | 9577 ms | 9983 ms | 4.1 | 16 | 4 | $0.39 | billed |  |
| d1.2-ultra | 154 | 232 ms | 431 ms | 1628 ms | 2592 ms | 7.0 | 0 | 4 | $0.39 | billed |  |
| d1.2 | 154 | 221 ms | 444 ms | 2600 ms | 7199 ms | 11.8 | 0 | 4 | $0.19 | billed |  |
| d1.3-ultra | 154 | 201 ms | 269 ms | 552 ms | 615 ms | 2.7 | 0 | 4 | $0.39 | billed |  |
| decider-1.3@vercel | 154 | 464 ms | 662 ms | 1174 ms | 1949 ms | 2.5 | 0 | 4 | $0.15 | billed | ○ |
| decider-flash@openrouter | 154 | 212 ms | 282 ms | 429 ms | 451 ms | 2.0 | 0 | 4 | $0.08 | billed | ○ |
| decider@openrouter | 154 | 323 ms | 500 ms | 962 ms | 1109 ms | 3.0 | 0 | 4 | $0.15 | billed | ○ |
| decision-1.1@openrouter | 154 | 399 ms | 462 ms | 766 ms | 867 ms | 1.9 | 0 | 4 | $0.19 | billed |  |
| drex-max-1.2@vercel | 154 | 708 ms | 894 ms | 1209 ms | 1360 ms | 1.7 | 0 | 4 | $0.23 | billed | ○ |
| drex-max@openrouter | 154 | 534 ms | 782 ms | 1306 ms | 1727 ms | 2.4 | 0 | 4 | $0.46 | billed |  |
| elephant@openrouter | 154 | 249 ms | 320 ms | 384 ms | 457 ms | 1.5 | 0 | 4 | $0.31 | billed | ○ |
| gemini-decision-2@google | 154 | 804 ms | 1113 ms | 1642 ms | 1919 ms | 2.0 | 0 | 4 | $1.37 | estimated |  |
| gemini-decision@google | 154 | 693 ms | 1051 ms | 1526 ms | 1774 ms | 2.2 | 0 | 4 | $1.37 | estimated |  |
| groundhog@openrouter | 154 | 420 ms | 503 ms | 690 ms | 744 ms | 1.6 | 0 | 2 | $0.32 | billed |  |
| heygen-decision@openrouter | 154 | 735 ms | 1337 ms | 2999 ms | 4239 ms | 4.1 | 0 | 4 | $1.61 | billed |  |
| jev | 154 | 141 ms | 187 ms | 447 ms | 575 ms | 3.2 | 0 | 4 | $0.84 | estimated |  |
| jev:1.14 | 154 | 139 ms | 184 ms | 311 ms | 341 ms | 2.2 | 0 | 4 | $0.84 | estimated | ○ |
| jev:1.16 | 154 | 116 ms | 150 ms | 301 ms | 340 ms | 2.6 | 0 | 4 | $0.84 | estimated | ○ |
| joey@openrouter | 154 | 259 ms | 321 ms | 451 ms | 1799 ms | 1.7 | 0 | 4 | $0.09 | billed |  |
| luna@decisions | 154 | 299 ms | 603 ms | 865 ms | 884 ms | 2.9 | 0 | 4 | $0.80 | estimated |  |
| mammoth@openrouter | 154 | 280 ms | 337 ms | 395 ms | 448 ms | 1.4 | 0 | 4 | $0.88 | billed |  |
| mo@vercel | 154 | 667 ms | 929 ms | 3284 ms | 3668 ms | 4.9 | 0 | 4 | $0.31 | billed | ○ |
| reflex@openrouter | 154 | 756 ms | 971 ms | 1105 ms | 1121 ms | 1.5 | 0 | 4 | $0.33 | billed |  |
| span@openrouter | 154 | 655 ms | 882 ms | 1062 ms | 1090 ms | 1.6 | 0 | 4 | $0.05 | billed | ○ |
| subq-snap-1.2@vercel | 154 | 390 ms | 620 ms | 786 ms | 813 ms | 2.0 | 0 | 4 | $0.31 | billed |  |

Measured on the calls, not the answers: never an objective, only the constraints and the order of candidates the objectives tie (the p90 of each case's slowest call, then API cost). Frontier ○: no other model beats it on all three of the primary objective, API cost per 10k and p99.
Latency is the time from sending to receiving one call that answered (the round trip from here included), without retries or the wait before them. Many calls at once read slower, from the provider's load and this machine's connections: to compare models, measure every candidate again at the same concurrency (`s1flow run <task> --fresh --concurrency N`, the same N for all).
Where the API costs come from: billed: bison@openrouter, clef-2@openrouter, clef-flash@openrouter, clef-omni@openrouter, clef@openrouter, d1-ultra@openrouter, d1.2-ultra, d1.2, d1.3-ultra, decider-1.3@vercel, decider-flash@openrouter, decider@openrouter, decision-1.1@openrouter, drex-max-1.2@vercel, drex-max@openrouter, elephant@openrouter, groundhog@openrouter, heygen-decision@openrouter, joey@openrouter, mammoth@openrouter, mo@vercel, reflex@openrouter, span@openrouter, subq-snap-1.2@vercel; estimated (recorded tokens times a list price: s1flow.toml's where dated, else the LLM price table's; not a bill): gemini-decision-2@google (list price of 2026-12-16), gemini-decision@google (list price of 2026-11-12), jev (list price of 2026-10-03), jev:1.14 (list price of 2026-10-03), jev:1.16 (list price of 2026-10-03), luna@decisions (list price of 2026-10-09). Billed and estimated API costs sit side by side, so their differences do not compare as they are.

## API cost and time for these cases

| model | API cost, total | time | per 10k (estimate) | concurrency |
|---|---|---|---|---|
| bison@openrouter | $0.01 | 35 s (estimated, 154 calls) | 38 min | 2 |
| clef-2@openrouter | $0.04 | 21 s (estimated, 154 calls) | 23 min | 4 |
| clef-flash@openrouter | $0.0041 | 16 s (estimated, 154 calls) | 18 min | 4 |
| clef-omni@openrouter | $0.02 | 15 s (estimated, 154 calls) | 17 min | 4 |
| clef@openrouter | $0.03 | 17 s (estimated, 154 calls) | 19 min | 4 |
| d1-ultra@openrouter | $0.0060 | 2 min (estimated, 154 calls) | 2.5 h | 4 |
| d1.2-ultra | $0.0060 | 12 s (estimated, 154 calls) | 13 min | 4 |
| d1.2 | $0.0029 | 13 s (estimated, 154 calls) | 15 min | 4 |
| d1.3-ultra | $0.0060 | 8 s (estimated, 154 calls) | 9 min | 4 |
| decider-1.3@vercel | $0.0023 | 19 s (estimated, 154 calls) | 21 min | 4 |
| decider-flash@openrouter | $0.0012 | 9 s (estimated, 154 calls) | 10 min | 4 |
| decider@openrouter | $0.0024 | 14 s (estimated, 154 calls) | 15 min | 4 |
| decision-1.1@openrouter | $0.0029 | 16 s (estimated, 154 calls) | 17 min | 4 |
| drex-max-1.2@vercel | $0.0036 | 28 s (estimated, 154 calls) | 30 min | 4 |
| drex-max@openrouter | $0.0072 | 22 s (estimated, 154 calls) | 23 min | 4 |
| elephant@openrouter | $0.0047 | 10 s (estimated, 154 calls) | 11 min | 4 |
| gemini-decision-2@google | $0.02 | 33 s (estimated, 154 calls) | 36 min | 4 |
| gemini-decision@google | $0.02 | 28 s (estimated, 154 calls) | 31 min | 4 |
| groundhog@openrouter | $0.0049 | 33 s (estimated, 154 calls) | 36 min | 2 |
| heygen-decision@openrouter | $0.02 | 32 s (estimated, 154 calls) | 35 min | 4 |
| jev | $0.01 | 6 s (estimated, 154 calls) | 6 min | 4 |
| jev:1.14 | $0.01 | 6 s (estimated, 154 calls) | 6 min | 4 |
| jev:1.16 | $0.01 | 5 s (estimated, 154 calls) | 5 min | 4 |
| joey@openrouter | $0.0014 | 11 s (estimated, 154 calls) | 12 min | 4 |
| luna@decisions | $0.01 | 14 s (estimated, 154 calls) | 15 min | 4 |
| mammoth@openrouter | $0.01 | 11 s (estimated, 154 calls) | 12 min | 4 |
| mo@vercel | $0.0048 | 29 s (estimated, 154 calls) | 31 min | 4 |
| reflex@openrouter | $0.0051 | 29 s (estimated, 154 calls) | 32 min | 4 |
| span@openrouter | $0.0008 | 25 s (estimated, 154 calls) | 28 min | 4 |
| subq-snap-1.2@vercel | $0.0047 | 17 s (estimated, 154 calls) | 18 min | 4 |

Measured: the wall time of a run that called every case. When every answer came from the cache, estimated as the calls' time summed and divided by the concurrency. The time depends more on the concurrency and the provider's rate limit than on the model.

Coverage: answering the most probable first, the largest share whose sure accuracy keeps the target 90%. The cut is chosen on each CV fold's fit side and measured on its eval side. The lower bound is a one-sided 95% Clopper-Pearson; [ ] is a 95% bootstrap interval.
Scored: every labelled dev case the model answered or refused; held-out test results come only when a candidate is adopted. Refused: the share of the scored cases the model refused or does not support, each counted as no answer (wrong, and never sure). Failed counts calls.

## Wrong at a high probability (0.9 or more)

**bison@openrouter** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-54536 | list | menu | 0.96 | rico-54536 |
| rico-37922 | profile | form | 0.95 | rico-37922 |
| rico-35591 | mediaplayer | gallery | 0.92 | rico-35591 |

**clef-2@openrouter** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.97 | rico-37922 |
| rico-6918 | search | list | 0.93 | rico-6918 |

**clef-omni@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-66373 | modal | profile | 0.91 | rico-66373 |

**decider-1.3@vercel** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.92 | rico-37922 |

**decision-1.1@openrouter** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-54536 | list | menu | 0.97 | rico-54536 |
| rico-37922 | profile | form | 0.95 | rico-37922 |
| rico-41068 | terms | modal | 0.90 | rico-41068 |

**drex-max@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-35591 | mediaplayer | gallery | 0.96 | rico-35591 |
| rico-66373 | modal | profile | 0.94 | rico-66373 |
| rico-54536 | list | menu | 0.94 | rico-54536 |
| rico-37922 | profile | form | 0.91 | rico-37922 |
| rico-30542 | calculator | other | 0.91 | rico-30542 |

**elephant@openrouter** (4)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.99 | rico-37922 |
| rico-54536 | list | menu | 0.99 | rico-54536 |
| rico-66373 | modal | profile | 0.97 | rico-66373 |
| rico-35591 | mediaplayer | gallery | 0.96 | rico-35591 |

**gemini-decision@google** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-54536 | list | menu | 0.93 | rico-54536 |
| rico-37922 | profile | form | 0.93 | rico-37922 |

**groundhog@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.98 | rico-37922 |
| rico-54536 | list | menu | 0.97 | rico-54536 |
| rico-29704 | chat | list | 0.94 | rico-29704 |
| rico-66373 | modal | profile | 0.90 | rico-66373 |
| rico-35591 | mediaplayer | gallery | 0.90 | rico-35591 |

**heygen-decision@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.99 | rico-37922 |
| rico-61045 | list | settings | 0.94 | rico-61045 |
| rico-54536 | list | menu | 0.94 | rico-54536 |
| rico-66995 | login | bare | 0.93 | rico-66995 |
| rico-69718 | other | news | 0.92 | rico-69718 |

**jev** (6)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-54536 | list | menu | 0.99 | rico-54536 |
| rico-35591 | mediaplayer | gallery | 0.97 | rico-35591 |
| rico-37073 | gallery | form | 0.97 | rico-37073 |
| rico-37922 | profile | form | 0.97 | rico-37922 |
| rico-66373 | modal | profile | 0.92 | rico-66373 |
| rico-12581 | bare | maps | 0.91 | rico-12581 |

**jev:1.14** (6)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-54536 | list | menu | 0.99 | rico-54536 |
| rico-37073 | gallery | form | 0.98 | rico-37073 |
| rico-35591 | mediaplayer | gallery | 0.98 | rico-35591 |
| rico-37922 | profile | form | 0.96 | rico-37922 |
| rico-12581 | bare | maps | 0.92 | rico-12581 |
| rico-66373 | modal | profile | 0.91 | rico-66373 |

**jev:1.16** (8)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 1.00 | rico-37922 |
| rico-37073 | gallery | form | 0.98 | rico-37073 |
| rico-57024 | form | calculator | 0.98 | rico-57024 |
| rico-35573 | editor | bare | 0.97 | rico-35573 |
| rico-41068 | terms | modal | 0.94 | rico-41068 |
| rico-54536 | list | menu | 0.94 | rico-54536 |
| rico-69718 | other | news | 0.91 | rico-69718 |
| rico-66373 | modal | profile | 0.91 | rico-66373 |

**joey@openrouter** (4)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-35591 | mediaplayer | gallery | 0.97 | rico-35591 |
| rico-18483 | chat | news | 0.94 | rico-18483 |
| rico-27717 | other | gallery | 0.93 | rico-27717 |
| rico-24196 | editor | gallery | 0.92 | rico-24196 |

**luna@decisions** (21)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-18483 | chat | list | 1.00 | rico-18483 |
| rico-25255 | other | list | 1.00 | rico-25255 |
| rico-54536 | list | menu | 1.00 | rico-54536 |
| rico-68494 | news | list | 1.00 | rico-68494 |
| rico-39118 | other | list | 0.99 | rico-39118 |
| rico-52658 | other | camera | 0.99 | rico-52658 |
| rico-41068 | terms | modal | 0.99 | rico-41068 |
| rico-35591 | mediaplayer | gallery | 0.98 | rico-35591 |

**mammoth@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.97 | rico-37922 |

**mo@vercel** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.97 | rico-37922 |
| rico-54536 | list | menu | 0.95 | rico-54536 |
| rico-35591 | mediaplayer | gallery | 0.95 | rico-35591 |

**reflex@openrouter** (4)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-54536 | list | menu | 0.97 | rico-54536 |
| rico-37922 | profile | form | 0.97 | rico-37922 |
| rico-65338 | profile | other | 0.93 | rico-65338 |
| rico-66373 | modal | profile | 0.91 | rico-66373 |

**span@openrouter** (3)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-66373 | modal | profile | 0.97 | rico-66373 |
| rico-54536 | list | menu | 0.91 | rico-54536 |
| rico-39118 | other | news | 0.90 | rico-39118 |

**subq-snap-1.2@vercel** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| rico-37922 | profile | form | 0.91 | rico-37922 |


## Wrong, or right under 0.9

- bison@openrouter: 45 wrong, 49 right under 0.9, of 154
- clef-2@openrouter: 48 wrong, 62 right under 0.9, of 154
- clef-flash@openrouter: 45 wrong, 77 right under 0.9, of 154
- clef-omni@openrouter: 52 wrong, 98 right under 0.9, of 154
- clef@openrouter: 45 wrong, 75 right under 0.9, of 154
- d1-ultra@openrouter: 54 wrong, 75 right under 0.9, of 154
- d1.2-ultra: 61 wrong, 80 right under 0.9, of 154
- d1.2: 52 wrong, 94 right under 0.9, of 154
- d1.3-ultra: 54 wrong, 89 right under 0.9, of 154
- decider-1.3@vercel: 38 wrong, 68 right under 0.9, of 154
- decider-flash@openrouter: 46 wrong, 70 right under 0.9, of 154
- decider@openrouter: 42 wrong, 74 right under 0.9, of 154
- decision-1.1@openrouter: 49 wrong, 53 right under 0.9, of 154
- drex-max-1.2@vercel: 44 wrong, 75 right under 0.9, of 154
- drex-max@openrouter: 44 wrong, 55 right under 0.9, of 154
- elephant@openrouter: 42 wrong, 46 right under 0.9, of 154
- gemini-decision-2@google: 49 wrong, 89 right under 0.9, of 154
- gemini-decision@google: 44 wrong, 65 right under 0.9, of 154
- groundhog@openrouter: 44 wrong, 48 right under 0.9, of 154
- heygen-decision@openrouter: 39 wrong, 52 right under 0.9, of 154
- jev: 44 wrong, 53 right under 0.9, of 154
- jev:1.14: 44 wrong, 53 right under 0.9, of 154
- jev:1.16: 48 wrong, 41 right under 0.9, of 154
- joey@openrouter: 65 wrong, 53 right under 0.9, of 154
- luna@decisions: 47 wrong, 25 right under 0.9, of 154
- mammoth@openrouter: 45 wrong, 58 right under 0.9, of 154
- mo@vercel: 44 wrong, 48 right under 0.9, of 154
- reflex@openrouter: 54 wrong, 44 right under 0.9, of 154
- span@openrouter: 52 wrong, 63 right under 0.9, of 154
- subq-snap-1.2@vercel: 47 wrong, 57 right under 0.9, of 154

Each one, with the label, the answer, its probability and the three likeliest answers: `unsure_or_wrong` in the JSON beside this file; `cases` there holds each case's state and its rationale.

## Cases the models disagree on (12 of 103)

| id | label | bison@openrouter | clef-2@openrouter | clef-flash@openrouter | clef-omni@openrouter | clef@openrouter | d1-ultra@openrouter | d1.2-ultra | d1.2 | d1.3-ultra | decider-1.3@vercel | decider-flash@openrouter | decider@openrouter | decision-1.1@openrouter | drex-max-1.2@vercel | drex-max@openrouter | elephant@openrouter | gemini-decision-2@google | gemini-decision@google | groundhog@openrouter | heygen-decision@openrouter | jev | jev:1.14 | jev:1.16 | joey@openrouter | luna@decisions | mammoth@openrouter | mo@vercel | reflex@openrouter | span@openrouter | subq-snap-1.2@vercel | case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rico-10522 | editor | editor (0.99) | editor (0.98) | editor (0.90) | editor (0.82) | editor (0.98) | editor (0.96) | editor (0.88) | editor (0.91) | editor (0.91) | editor (0.97) | editor (0.96) | editor (0.97) | editor (0.99) | editor (0.94) | editor (0.99) | editor (1.00) | editor (0.92) | editor (0.99) | editor (0.99) | editor (0.99) | editor (1.00) | editor (1.00) | editor (1.00) | news (0.50) | editor (0.99) | editor (0.99) | editor (0.99) | editor (0.99) | editor (0.92) | editor (0.98) | rico-10522 |
| rico-1281 | profile | profile (0.98) | profile (0.90) | profile (0.90) | list (0.38) | profile (0.95) | profile (0.92) | profile (0.73) | profile (0.70) | profile (0.75) | profile (0.94) | profile (0.92) | profile (0.92) | profile (0.97) | profile (0.89) | profile (0.96) | profile (0.98) | profile (0.89) | profile (0.98) | profile (0.96) | profile (0.99) | profile (0.98) | profile (0.97) | profile (0.98) | news (0.44) | profile (1.00) | profile (0.97) | profile (0.88) | other (0.52) | profile (0.95) | profile (0.96) | rico-1281 |
| rico-18483 | chat | news (0.52) | list (0.67) | news (0.73) | list (0.49) | news (0.69) | news (0.45) | news (0.38) | other (0.44) | list (0.35) | news (0.76) | news (0.42) | news (0.50) | list (0.58) | news (0.51) | news (0.76) | news (0.77) | list (0.60) | list (0.50) | list (0.61) | news (0.81) | list (0.65) | list (0.62) | list (0.61) | news (0.94) | list (1.00) | list (0.62) | news (0.85) | news (0.81) | news (0.86) | news (0.66) | rico-18483 |
| rico-21050 | profile | profile (0.94) | profile (0.83) | profile (0.77) | list (0.29) | profile (0.95) | profile (0.91) | profile (0.78) | profile (0.69) | profile (0.68) | profile (0.96) | profile (0.92) | profile (0.95) | profile (0.83) | profile (0.94) | profile (0.87) | profile (0.94) | profile (0.88) | profile (0.98) | profile (0.90) | profile (0.99) | profile (0.96) | profile (0.97) | profile (0.98) | news (0.81) | profile (1.00) | profile (0.98) | profile (0.88) | profile (0.67) | profile (0.78) | profile (0.97) | rico-21050 |
| rico-24880 | form | form (0.89) | form (0.91) | form (0.82) | form (0.68) | form (0.79) | login (0.50) | form (0.61) | form (0.54) | login (0.53) | form (0.80) | form (0.87) | form (0.79) | form (0.85) | form (0.89) | form (0.81) | form (0.83) | form (0.63) | form (0.89) | form (0.94) | form (0.67) | form (0.90) | form (0.89) | form (0.93) | form (0.73) | form (1.00) | form (0.73) | form (0.92) | form (0.89) | form (0.68) | form (0.85) | rico-24880 |
| rico-25255 | other | list (0.68) | list (0.68) | news (0.57) | list (0.60) | list (0.40) | other (0.41) | news (0.38) | news (0.32) | news (0.26) | news (0.37) | news (0.29) | list (0.30) | news (0.38) | other (0.40) | other (0.47) | news (0.57) | list (0.35) | news (0.38) | news (0.51) | list (0.49) | list (0.53) | list (0.55) | list (0.84) | gallery (0.35) | list (1.00) | list (0.72) | news (0.53) | other (0.55) | news (0.73) | news (0.28) | rico-25255 |
| rico-3942 | list | list (0.92) | list (0.90) | list (0.52) | list (0.58) | list (0.44) | news (0.73) | news (0.57) | other (0.26) | news (0.63) | list (0.66) | list (0.44) | list (0.62) | list (0.94) | list (0.53) | list (0.45) | list (0.94) | list (0.73) | list (0.69) | list (0.87) | list (0.61) | list (0.86) | list (0.89) | list (0.95) | news (0.36) | list (1.00) | list (0.87) | list (0.59) | list (0.88) | news (0.85) | list (0.63) | rico-3942 |
| rico-52193 | list | list (0.87) | list (0.95) | list (0.75) | list (0.71) | list (0.73) | list (0.42) | list (0.47) | list (0.44) | list (0.46) | list (0.79) | list (0.80) | list (0.75) | list (0.94) | list (0.59) | list (0.69) | list (0.97) | list (0.84) | list (0.75) | list (0.96) | list (0.91) | list (0.96) | list (0.96) | list (1.00) | news (0.53) | list (1.00) | list (0.83) | list (0.89) | list (0.60) | list (0.73) | list (0.86) | rico-52193 |
| rico-54536 | list | menu (0.96) | menu (0.89) | menu (0.73) | menu (0.80) | menu (0.79) | menu (0.58) | menu (0.60) | menu (0.72) | menu (0.59) | menu (0.66) | menu (0.77) | menu (0.64) | menu (0.97) | menu (0.77) | menu (0.94) | menu (0.99) | modal (0.45) | menu (0.93) | menu (0.97) | menu (0.94) | menu (0.99) | menu (0.99) | menu (0.94) | menu (0.57) | menu (1.00) | menu (0.76) | menu (0.95) | menu (0.97) | menu (0.91) | menu (0.54) | rico-54536 |
| rico-58529 | menu | menu (1.00) | menu (0.82) | menu (0.85) | menu (0.75) | menu (0.88) | menu (0.84) | menu (0.72) | menu (0.71) | menu (0.80) | menu (0.89) | menu (0.89) | menu (0.90) | menu (0.96) | menu (0.94) | menu (0.92) | menu (0.97) | menu (0.81) | menu (0.94) | menu (0.96) | menu (0.82) | menu (0.99) | menu (0.99) | menu (0.99) | profile (0.35) | menu (1.00) | menu (0.95) | menu (0.98) | menu (0.97) | menu (0.75) | menu (0.94) | rico-58529 |
| rico-63576 | tutorial | tutorial (0.90) | tutorial (0.94) | tutorial (0.62) | tutorial (0.54) | tutorial (0.67) | tutorial (0.84) | tutorial (0.80) | tutorial (0.92) | tutorial (0.86) | tutorial (0.86) | search (0.54) | tutorial (0.89) | tutorial (0.60) | tutorial (0.84) | tutorial (0.87) | tutorial (0.95) | tutorial (0.88) | tutorial (0.58) | tutorial (0.83) | search (0.65) | tutorial (0.86) | tutorial (0.91) | tutorial (0.86) | tutorial (0.52) | tutorial (1.00) | tutorial (0.81) | tutorial (0.93) | tutorial (0.93) | search (0.69) | tutorial (0.96) | rico-63576 |
| rico-67717 | list | list (0.97) | list (0.95) | list (0.83) | list (0.72) | list (0.73) | news (0.52) | news (0.39) | list (0.34) | news (0.38) | list (0.83) | list (0.80) | list (0.85) | list (0.91) | list (0.69) | list (0.65) | list (1.00) | list (0.83) | list (0.78) | list (0.94) | list (0.94) | list (0.98) | list (0.99) | list (0.99) | news (0.29) | list (1.00) | list (0.96) | list (0.89) | list (0.83) | news (0.46) | list (0.95) | rico-67717 |
