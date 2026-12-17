# massive-ja-intent

2026-12-17 · 201 labelled dev cases (social_post 5, play_audiobook 5, email_query 5, general_quirky 5, qa_maths 5, iot_hue_lightoff 5, audio_volume_mute 5, datetime_convert 4, more) · split: stratified k-fold (no test case among these: CV numbers only) · source: MASSIVE 1.1 ja-JP test（Amazon, CC BY 4.0）から各意図 5 件まで

bison@openrouter has the highest coverage at 95% accuracy, 94% [91, 97] (API cost $0.90 per 10k, p99 361ms). Its interval overlaps with decider-1.3@vercel, drex-max-1.2@vercel, decider@openrouter, subq-snap-1.2@vercel, heygen-decision@openrouter, clef-2@openrouter, mammoth@openrouter, decision-1@openrouter, clef@openrouter, drex-max@openrouter, d1.2-ultra: the objective cannot tell them apart; interval overlap does not establish equivalence. Ordered by task.py's tiebreak (accuracy (all)), decider-1.3@vercel comes first (API cost $0.15 per 10k, p99 852ms). The highest raw accuracy (dev) is decider-1.3@vercel's, 92% [88, 95].

## Comparison

| model | scored | accuracy (all) | macro-F1 | AUROC | ECE | coverage | sure accuracy (lower bound) | refused | failed |
|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 201 | 91.0% [87, 95] | 0.88 | 1.00 | 0.02 | 94% [91, 97] | 94.2% (90.6%) | 0.0% (0/201) | 0/201 |
| clef-2@openrouter | 201 | 90.5% [86, 95] | 0.87 | 1.00 | 0.05 | 90% [86, 94] | 95.0% (91.5%) | 0.0% (0/201) | 0/201 |
| clef-omni@openrouter | 201 | 90.0% [86, 94] | 0.87 | 0.99 | 0.16 | 81% [76, 86] | 93.9% (89.8%) | 0.0% (0/201) | 0/201 |
| clef@openrouter | 201 | 89.1% [85, 93] | 0.84 | 1.00 | 0.04 | 90% [86, 94] | 95.0% (91.5%) | 0.0% (0/201) | 0/201 |
| d1-ultra@openrouter | 201 | 86.6% [82, 91] | 0.82 | 0.99 | 0.05 | 77% [71, 83] | 95.5% (91.7%) | 0.0% (0/201) | 0/201 |
| d1.2-ultra | 201 | 88.1% [84, 92] | 0.83 | 1.00 | 0.06 | 89% [84, 93] | 94.9% (91.3%) | 0.0% (0/201) | 0/201 |
| d1.2 | 201 | 86.6% [82, 91] | 0.82 | 1.00 | 0.06 | 80% [75, 86] | 95.0% (91.2%) | 0.0% (0/201) | 0/201 |
| d1.3-ultra | 201 | 87.6% [83, 92] | 0.84 | 1.00 | 0.06 | 83% [78, 88] | 94.6% (90.8%) | 0.0% (0/201) | 0/201 |
| decider-1.3@vercel | 201 | 91.5% [88, 95] | 0.88 | 1.00 | 0.05 | 90% [86, 94] | 94.4% (90.8%) | 0.0% (0/201) | 0/201 |
| decider-flash@openrouter | 201 | 86.1% [82, 91] | 0.82 | 1.00 | 0.04 | 78% [71, 84] | 95.5% (91.7%) | 0.0% (0/201) | 0/201 |
| decider@openrouter | 201 | 91.0% [87, 95] | 0.88 | 1.00 | 0.04 | 93% [89, 96] | 95.2% (91.7%) | 0.0% (0/201) | 0/201 |
| decision-1.1@openrouter | 201 | 89.1% [85, 93] | 0.85 | 1.00 | 0.05 | 82% [76, 87] | 95.7% (92.1%) | 0.0% (0/201) | 0/201 |
| decision-1@openrouter | 201 | 89.6% [85, 94] | 0.86 | 1.00 | 0.05 | 87% [82, 91] | 94.8% (91.1%) | 0.0% (0/201) | 0/201 |
| drex-max-1.2@vercel | 201 | 91.5% [88, 95] | 0.88 | 1.00 | 0.05 | 86% [82, 91] | 95.4% (91.8%) | 0.0% (0/201) | 0/201 |
| drex-max@openrouter | 201 | 89.1% [85, 93] | 0.85 | 1.00 | 0.05 | 87% [82, 92] | 94.3% (90.5%) | 0.0% (0/201) | 0/201 |
| elephant@openrouter | 201 | 90.5% [87, 94] | 0.87 | 1.00 | 0.06 | 83% [77, 88] | 94.0% (90.0%) | 0.0% (0/201) | 0/201 |
| gemini-decision-2@google | 201 | 88.6% [84, 93] | 0.86 | 1.00 | 0.04 | 81% [76, 86] | 95.1% (91.3%) | 0.0% (0/201) | 0/201 |
| gemini-decision@google | 201 | 89.1% [85, 93] | 0.86 | 0.99 | 0.04 | 81% [75, 86] | 94.4% (90.5%) | 0.0% (0/201) | 0/201 |
| groundhog@openrouter | 201 | 88.6% [84, 93] | 0.83 | 1.00 | 0.05 | 84% [78, 89] | 94.0% (90.1%) | 0.0% (0/201) | 0/201 |
| heygen-decision@openrouter | 201 | 91.0% [87, 95] | 0.88 | 1.00 | 0.02 | 90% [85, 94] | 95.6% (92.1%) | 0.0% (0/201) | 0/201 |
| jev:1.14 | 201 | 84.6% [80, 89] | 0.81 | 0.98 | 0.04 | 79% [73, 84] | 94.9% (91.0%) | 0.0% (0/201) | 0/201 |
| jev:1.16 | 201 | 87.1% [83, 92] | 0.83 | 0.98 | 0.06 | 78% [72, 84] | 93.6% (89.4%) | 0.0% (0/201) | 0/201 |
| joey@openrouter | 201 | 84.1% [79, 89] | 0.80 | 0.99 | 0.06 | 68% [62, 75] | 94.9% (90.6%) | 0.0% (0/201) | 0/201 |
| kev@openrouter | 201 | 75.6% [70, 81] | 0.70 | 0.98 | 0.21 | 49% [42, 56] | 93.9% (88.4%) | 0.0% (0/201) | 0/201 |
| lingdt-fast@openrouter | 201 | 80.6% [75, 86] | 0.75 | 0.96 | 0.15 | 62% [55, 68] | 92.7% (87.7%) | 0.0% (0/201) | 0/201 |
| luna@decisions | 201 | 86.1% [81, 91] | 0.82 | 0.98 | 0.06 | 68% [61, 74] | 94.1% (89.6%) | 0.0% (0/201) | 0/201 |
| mammoth@openrouter | 201 | 89.6% [85, 94] | 0.86 | 1.00 | 0.05 | 90% [86, 94] | 93.9% (90.1%) | 0.0% (0/201) | 0/201 |
| mo@vercel | 201 | 85.1% [80, 90] | 0.82 | 0.99 | 0.08 | 76% [70, 82] | 94.8% (90.8%) | 0.0% (0/201) | 0/201 |
| reflex@openrouter | 201 | 85.6% [81, 90] | 0.82 | 0.99 | 0.07 | 69% [62, 75] | 94.2% (89.8%) | 0.0% (0/201) | 0/201 |
| span@openrouter | 201 | 87.6% [83, 92] | 0.82 | 0.99 | 0.06 | 76% [69, 81] | 95.4% (91.5%) | 0.0% (0/201) | 0/201 |
| subq-snap-1.2@vercel | 201 | 91.0% [87, 95] | 0.88 | 1.00 | 0.05 | 91% [86, 95] | 94.0% (90.2%) | 0.0% (0/201) | 0/201 |

Answered by: bison@openrouter = baseten/bison-1-20261120; clef-2@openrouter = cloudflare/clef-2-20261211; clef-omni@openrouter = cloudflare/clef-omni-20261009; clef@openrouter = cloudflare/clef; d1-ultra@openrouter = liquid/d1-ultra-20261015; d1.2-ultra = d1.2-ultra; d1.2 = d1.2; d1.3-ultra = d1.3-ultra; decider-1.3@vercel = perplexity/pplx-decider-v1.3; decider-flash@openrouter = perplexity/pplx-decider-flash-v1.2-20261016; decider@openrouter = perplexity/pplx-decider-v1.2-20261016; decision-1.1@openrouter = microsoft/microsoft-decision-1.1-20261117; decision-1@openrouter = microsoft/microsoft-decision-1-20261009; drex-max-1.2@vercel = nace-ai/drex-max-v1.2; drex-max@openrouter = nace-ai/drex-max-20261016; elephant@openrouter = baseten/elephant-1-20261021; gemini-decision-2@google = gemini-decision-2; gemini-decision@google = gemini-decision-1; groundhog@openrouter = baseten/groundhog-1-20261120; heygen-decision@openrouter = heygen/heygen-decision-1-20261112; jev:1.14 = jev-1.14.0; jev:1.16 = jev-1.16.0; joey@openrouter = baseten/joey-1-20261029; kev@openrouter = jaredpalmer/kev-4b-20260924; lingdt-fast@openrouter = antdigital/lingdt-decision-fast-1.0-20261126; luna@decisions = gpt-6-luna; mammoth@openrouter = baseten/mammoth-1-20261021; mo@vercel = modaic/mo; reflex@openrouter = morph/reflex-20261103; span@openrouter = respan/span-02-20261015; subq-snap-1.2@vercel = subquadratic/subq-snap-1.2. To compare versions, run each by name: `s1flow run <task> --models jev:1.14`.

## Objectives and constraints

| model | coverage at 95% accuracy | accuracy (all) | rule | constraints |
|---|---|---|---|---|
| decider-1.3@vercel = | 90% [86, 94] | 92% [88, 95] | 0.78 | met |
| drex-max-1.2@vercel = | 86% [82, 91] | 92% [88, 95] | 0.68 | met |
| bison@openrouter = | 94% [91, 97] | 91% [87, 95] | 0.62 | met |
| decider@openrouter = | 93% [89, 96] | 91% [87, 95] | 0.66 | met |
| subq-snap-1.2@vercel = | 91% [86, 95] | 91% [87, 95] | 0.64 | met |
| heygen-decision@openrouter = | 90% [85, 94] | 91% [87, 95] | 0.77 | met |
| clef-2@openrouter = | 90% [86, 94] | 91% [86, 95] | 0.86 | met |
| mammoth@openrouter = | 90% [86, 94] | 90% [85, 94] | 0.79 | met |
| decision-1@openrouter = | 87% [82, 91] | 90% [85, 94] | 0.86 | met |
| clef@openrouter = | 90% [86, 94] | 89% [85, 93] | 0.63 | met |
| drex-max@openrouter = | 87% [82, 92] | 89% [85, 93] | 0.83 | met |
| d1.2-ultra = | 89% [84, 93] | 88% [84, 92] | 0.55 | met |
| groundhog@openrouter | 84% [78, 89] | 89% [84, 93] | 0.86 | met |
| d1.3-ultra | 83% [78, 88] | 88% [83, 92] | 0.77 | met |
| elephant@openrouter | 83% [77, 88] | 91% [87, 94] | 0.84 | met |
| decision-1.1@openrouter | 82% [76, 87] | 89% [85, 93] | 0.88 | met |
| clef-omni@openrouter | 81% [76, 86] | 90% [86, 94] | 0.71 | met |
| gemini-decision@google | 81% [75, 86] | 89% [85, 93] | 0.80 | met |
| gemini-decision-2@google | 81% [76, 86] | 89% [84, 93] | 0.80 | met |
| d1.2 | 80% [75, 86] | 87% [82, 91] | 0.70 | met |
| jev:1.14 | 79% [73, 84] | 85% [80, 89] | 0.77 | met |
| jev:1.16 | 78% [72, 84] | 87% [83, 92] | 0.92 | met |
| decider-flash@openrouter | 78% [71, 84] | 86% [82, 91] | 0.91 | met |
| d1-ultra@openrouter | 77% [71, 83] | 87% [82, 91] | 0.73 | met |
| mo@vercel | 76% [70, 82] | 85% [80, 90] | 0.95 | met |
| span@openrouter | 76% [69, 81] | 88% [83, 92] | 0.92 | met |
| reflex@openrouter | 69% [62, 75] | 86% [81, 90] | 0.97 | met |
| joey@openrouter | 68% [62, 75] | 84% [79, 89] | 0.93 | met |
| luna@decisions | 68% [61, 74] | 86% [81, 91] | 0.91 | met |
| lingdt-fast@openrouter | 62% [55, 68] | 81% [75, 86] | 1.00 | met |
| kev@openrouter | 49% [42, 56] | 76% [70, 81] | 0.57 | met |

= marks the models whose interval on the primary objective (leftmost) overlaps the best one's; task.py's tiebreak orders them (its objectives read the way the primary sets; latency is p90, compared only when all were measured alike; API cost per 10k, the Calls section), and without one they are listed by name. Every objective is measured on the answers. The threshold is the min probability (Coverage) or P(positive) cut (on a yes/no question, every objective but Coverage and AUROC) the primary objective sets, among those that keep the task's floors (min_precision, min_recall) where it sets any; their shares are out of fold, so they can pass a floor a little.

## Calls (latency and API cost)

| model | calls | p50 | p90 | p99 | max | spread (p99/p50) | retried | concurrency | API cost per 10k | source | frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 201 | 244 ms | 272 ms | 361 ms | 1234 ms | 1.5 | 0 | 2 | $0.90 | billed | ○ |
| clef-2@openrouter | 201 | 259 ms | 409 ms | 637 ms | 910 ms | 2.5 | 0 | 4 | $3.39 | billed |  |
| clef-omni@openrouter | 201 | 233 ms | 346 ms | 1012 ms | 1027 ms | 4.3 | 0 | 4 | $2.14 | billed |  |
| clef@openrouter | 201 | 324 ms | 482 ms | 764 ms | 852 ms | 2.4 | 0 | 4 | $3.07 | billed |  |
| d1-ultra@openrouter | 201 | 670 ms | 3173 ms | 5793 ms | 8995 ms | 8.6 | 0 | 4 | $0.18 | billed |  |
| d1.2-ultra | 201 | 127 ms | 179 ms | 414 ms | 697 ms | 3.3 | 0 | 4 | $0.18 | billed | ○ |
| d1.2 | 201 | 127 ms | 174 ms | 388 ms | 471 ms | 3.1 | 0 | 4 | $0.09 | billed | ○ |
| d1.3-ultra | 201 | 164 ms | 194 ms | 314 ms | 438 ms | 1.9 | 0 | 4 | $0.18 | billed | ○ |
| decider-1.3@vercel | 201 | 362 ms | 522 ms | 852 ms | 1550 ms | 2.4 | 0 | 4 | $0.15 | billed | ○ |
| decider-flash@openrouter | 201 | 138 ms | 158 ms | 298 ms | 583 ms | 2.2 | 0 | 4 | $0.07 | billed | ○ |
| decider@openrouter | 201 | 226 ms | 347 ms | 699 ms | 2008 ms | 3.1 | 0 | 4 | $0.15 | billed | ○ |
| decision-1.1@openrouter | 201 | 234 ms | 286 ms | 397 ms | 674 ms | 1.7 | 0 | 4 | $0.26 | billed |  |
| decision-1@openrouter | 201 | 246 ms | 321 ms | 384 ms | 768 ms | 1.6 | 0 | 4 | $0.24 | billed | ○ |
| drex-max-1.2@vercel | 201 | 393 ms | 478 ms | 741 ms | 910 ms | 1.9 | 0 | 4 | $0.22 | billed |  |
| drex-max@openrouter | 201 | 283 ms | 594 ms | 1075 ms | 1558 ms | 3.8 | 0 | 4 | $0.45 | billed |  |
| elephant@openrouter | 201 | 172 ms | 204 ms | 329 ms | 732 ms | 1.9 | 0 | 4 | $0.30 | billed |  |
| gemini-decision-2@google | 201 | 142 ms | 245 ms | 339 ms | 348 ms | 2.4 | 0 | 4 | $0.82 | estimated |  |
| gemini-decision@google | 201 | 288 ms | 396 ms | 412 ms | 434 ms | 1.4 | 0 | 4 | $0.79 | estimated |  |
| groundhog@openrouter | 201 | 229 ms | 253 ms | 349 ms | 449 ms | 1.5 | 0 | 2 | $0.32 | billed |  |
| heygen-decision@openrouter | 201 | 300 ms | 510 ms | 981 ms | 1288 ms | 3.3 | 0 | 4 | $0.78 | billed |  |
| jev:1.14 | 201 | 116 ms | 145 ms | 200 ms | 223 ms | 1.7 | 0 | 4 | $0.58 | estimated | ○ |
| jev:1.16 | 201 | 104 ms | 124 ms | 384 ms | 542 ms | 3.7 | 0 | 4 | $0.58 | estimated |  |
| joey@openrouter | 201 | 170 ms | 203 ms | 261 ms | 278 ms | 1.5 | 0 | 4 | $0.09 | billed | ○ |
| kev@openrouter | 201 | 574 ms | 689 ms | 1519 ms | 1836 ms | 2.6 | 0 | 4 | $0.26 | billed |  |
| lingdt-fast@openrouter | 201 | 1035 ms | 1135 ms | 1617 ms | 1896 ms | 1.6 | 0 | 2 | $0.0000 | billed | ○ |
| luna@decisions | 201 | 185 ms | 340 ms | 723 ms | 833 ms | 3.9 | 0 | 4 | $0.79 | estimated |  |
| mammoth@openrouter | 201 | 189 ms | 218 ms | 376 ms | 483 ms | 2.0 | 0 | 4 | $0.86 | billed |  |
| mo@vercel | 201 | 333 ms | 433 ms | 892 ms | 1088 ms | 2.7 | 0 | 4 | $0.30 | billed |  |
| reflex@openrouter | 201 | 791 ms | 1190 ms | 1348 ms | 1498 ms | 1.7 | 0 | 4 | $0.32 | billed |  |
| span@openrouter | 201 | 496 ms | 642 ms | 818 ms | 847 ms | 1.7 | 0 | 4 | $0.05 | billed | ○ |
| subq-snap-1.2@vercel | 201 | 196 ms | 252 ms | 291 ms | 372 ms | 1.5 | 0 | 4 | $0.30 | billed | ○ |

Measured on the calls, not the answers: never an objective, only the constraints and the order of candidates the objectives tie (the p90 of each case's slowest call, then API cost). Frontier ○: no other model beats it on all three of the primary objective, API cost per 10k and p99.
Latency is the time from sending to receiving one call that answered (the round trip from here included), without retries or the wait before them. Many calls at once read slower, from the provider's load and this machine's connections: to compare models, measure every candidate again at the same concurrency (`s1flow run <task> --fresh --concurrency N`, the same N for all).
Where the API costs come from: billed: bison@openrouter, clef-2@openrouter, clef-omni@openrouter, clef@openrouter, d1-ultra@openrouter, d1.2-ultra, d1.2, d1.3-ultra, decider-1.3@vercel, decider-flash@openrouter, decider@openrouter, decision-1.1@openrouter, decision-1@openrouter, drex-max-1.2@vercel, drex-max@openrouter, elephant@openrouter, groundhog@openrouter, heygen-decision@openrouter, joey@openrouter, kev@openrouter, lingdt-fast@openrouter, mammoth@openrouter, mo@vercel, reflex@openrouter, span@openrouter, subq-snap-1.2@vercel; estimated (recorded tokens times a list price: s1flow.toml's where dated, else the LLM price table's; not a bill): gemini-decision-2@google (list price of 2026-12-16), gemini-decision@google (list price of 2026-11-12), jev:1.14 (list price of 2026-10-03), jev:1.16 (list price of 2026-10-03), luna@decisions (list price of 2026-10-09). Billed and estimated API costs sit side by side, so their differences do not compare as they are.

## API cost and time for these cases

| model | API cost, total | time | per 10k (estimate) | concurrency |
|---|---|---|---|---|
| bison@openrouter | $0.02 | 26 s (estimated, 201 calls) | 21 min | 2 |
| clef-2@openrouter | $0.07 | 15 s (estimated, 201 calls) | 12 min | 4 |
| clef-omni@openrouter | $0.04 | 14 s (estimated, 201 calls) | 11 min | 4 |
| clef@openrouter | $0.06 | 18 s (estimated, 201 calls) | 15 min | 4 |
| d1-ultra@openrouter | $0.0036 | 62 s (estimated, 201 calls) | 52 min | 4 |
| d1.2-ultra | $0.0036 | 7 s (estimated, 201 calls) | 6 min | 4 |
| d1.2 | $0.0017 | 7 s (estimated, 201 calls) | 6 min | 4 |
| d1.3-ultra | $0.0036 | 8 s (estimated, 201 calls) | 7 min | 4 |
| decider-1.3@vercel | $0.0029 | 19 s (estimated, 201 calls) | 16 min | 4 |
| decider-flash@openrouter | $0.0015 | 7 s (estimated, 201 calls) | 6 min | 4 |
| decider@openrouter | $0.0030 | 14 s (estimated, 201 calls) | 11 min | 4 |
| decision-1.1@openrouter | $0.0053 | 12 s (estimated, 201 calls) | 10 min | 4 |
| decision-1@openrouter | $0.0048 | 13 s (estimated, 201 calls) | 11 min | 4 |
| drex-max-1.2@vercel | $0.0045 | 21 s (estimated, 201 calls) | 17 min | 4 |
| drex-max@openrouter | $0.0090 | 17 s (estimated, 201 calls) | 14 min | 4 |
| elephant@openrouter | $0.0061 | 9 s (estimated, 201 calls) | 8 min | 4 |
| gemini-decision-2@google | $0.02 | 8 s (estimated, 201 calls) | 7 min | 4 |
| gemini-decision@google | $0.02 | 15 s (estimated, 201 calls) | 12 min | 4 |
| groundhog@openrouter | $0.0063 | 24 s (estimated, 201 calls) | 20 min | 2 |
| heygen-decision@openrouter | $0.02 | 17 s (estimated, 201 calls) | 14 min | 4 |
| jev:1.14 | $0.01 | 6 s (estimated, 201 calls) | 5 min | 4 |
| jev:1.16 | $0.01 | 6 s (estimated, 201 calls) | 5 min | 4 |
| joey@openrouter | $0.0017 | 9 s (estimated, 201 calls) | 7 min | 4 |
| kev@openrouter | $0.0052 | 31 s (estimated, 201 calls) | 26 min | 4 |
| lingdt-fast@openrouter | $0.0000 | 2 min (estimated, 201 calls) | 88 min | 2 |
| luna@decisions | $0.02 | 12 s (estimated, 201 calls) | 10 min | 4 |
| mammoth@openrouter | $0.02 | 10 s (estimated, 201 calls) | 8 min | 4 |
| mo@vercel | $0.0061 | 18 s (estimated, 201 calls) | 15 min | 4 |
| reflex@openrouter | $0.0063 | 41 s (estimated, 201 calls) | 34 min | 4 |
| span@openrouter | $0.0010 | 25 s (estimated, 201 calls) | 21 min | 4 |
| subq-snap-1.2@vercel | $0.0060 | 10 s (estimated, 201 calls) | 9 min | 4 |

Measured: the wall time of a run that called every case. When every answer came from the cache, estimated as the calls' time summed and divided by the concurrency. The time depends more on the concurrency and the provider's rate limit than on the model.

Coverage: answering the most probable first, the largest share whose sure accuracy keeps the target 95%. The cut is chosen on each CV fold's fit side and measured on its eval side. The lower bound is a one-sided 95% Clopper-Pearson; [ ] is a 95% bootstrap interval.
Scored: every labelled dev case the model answered or refused; held-out test results come only when a candidate is adopted. Refused: the share of the scored cases the model refused or does not support, each counted as no answer (wrong, and never sure). Failed counts calls.

## Wrong at a high probability (0.9 or more)

**bison@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | 明かりを消して |
| m4166 | audio_volume_other | audio_volume_up | 0.98 | 音量を最大にする |
| m13242 | general_quirky | cooking_recipe | 0.96 | 一番美味しい抹茶ケーキのレシピは何 |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.96 | 暗くして |
| m15203 | social_query | news_query | 0.96 | 最新情報 |

**clef-2@openrouter** (6)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m4166 | audio_volume_other | audio_volume_up | 1.00 | 音量を最大にする |
| m13242 | general_quirky | cooking_recipe | 1.00 | 一番美味しい抹茶ケーキのレシピは何 |
| m15203 | social_query | news_query | 0.99 | 最新情報 |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.99 | 暗くして |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.98 | 明かりを消して |
| m2016 | iot_hue_lightdim | iot_hue_lightoff | 0.94 | キッチンのライトを落とす |

**clef@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.95 | 明かりを消して |
| m10931 | lists_query | music_query | 0.95 | 私のプレイリストにある曲は何ですか |
| m4166 | audio_volume_other | audio_volume_up | 0.94 | 音量を最大にする |
| m15203 | social_query | news_query | 0.94 | 最新情報 |
| m13242 | general_quirky | cooking_recipe | 0.94 | 一番美味しい抹茶ケーキのレシピは何 |

**d1-ultra@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m15203 | social_query | news_query | 0.97 | 最新情報 |

**d1.2-ultra** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m15203 | social_query | news_query | 0.95 | 最新情報 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.91 | 明かりを消して |

**d1.3-ultra** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.91 | 暗くして |

**decider-1.3@vercel** (8)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 1.00 | 明かりを消して |
| m4166 | audio_volume_other | audio_volume_up | 0.99 | 音量を最大にする |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.98 | 暗くして |
| m15203 | social_query | news_query | 0.97 | 最新情報 |
| m10931 | lists_query | music_query | 0.97 | 私のプレイリストにある曲は何ですか |
| m13242 | general_quirky | cooking_recipe | 0.95 | 一番美味しい抹茶ケーキのレシピは何 |
| m13372 | general_quirky | calendar_query | 0.95 | 今夜のホッケーゲームは何時ですか |
| m50 | datetime_convert | datetime_query | 0.93 | g. m. t. プラス五の時間を教えて |

**decider-flash@openrouter** (8)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m13242 | general_quirky | cooking_recipe | 0.97 | 一番美味しい抹茶ケーキのレシピは何 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.96 | 明かりを消して |
| m4166 | audio_volume_other | audio_volume_up | 0.96 | 音量を最大にする |
| m15333 | social_query | social_post | 0.96 | インスタグラムに何か新しいこと |
| m16317 | email_query | email_sendemail | 0.95 | 沙羅から新しいメール |
| m15203 | social_query | news_query | 0.93 | 最新情報 |
| m10931 | lists_query | music_query | 0.92 | 私のプレイリストにある曲は何ですか |
| m2578 | iot_hue_lightoff | iot_wemo_off | 0.91 | ポーチの電気を消す |

**decider@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.98 | 明かりを消して |
| m13372 | general_quirky | calendar_query | 0.96 | 今夜のホッケーゲームは何時ですか |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.95 | 暗くして |
| m50 | datetime_convert | datetime_query | 0.94 | g. m. t. プラス五の時間を教えて |
| m4166 | audio_volume_other | audio_volume_up | 0.94 | 音量を最大にする |

**decision-1.1@openrouter** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.98 | 明かりを消して |
| m13242 | general_quirky | cooking_recipe | 0.98 | 一番美味しい抹茶ケーキのレシピは何 |
| m10931 | lists_query | music_query | 0.93 | 私のプレイリストにある曲は何ですか |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.93 | 暗くして |
| m15203 | social_query | news_query | 0.92 | 最新情報 |

**decision-1@openrouter** (7)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m13242 | general_quirky | cooking_recipe | 1.00 | 一番美味しい抹茶ケーキのレシピは何 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | 明かりを消して |
| m4166 | audio_volume_other | audio_volume_up | 0.99 | 音量を最大にする |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.96 | 暗くして |
| m15203 | social_query | news_query | 0.93 | 最新情報 |
| m8322 | general_quirky | recommendation_events | 0.90 | 今週末のフェアについてもっと知りたい |
| m50 | datetime_convert | datetime_query | 0.90 | g. m. t. プラス五の時間を教えて |

**drex-max-1.2@vercel** (4)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.98 | 明かりを消して |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.93 | 暗くして |
| m13372 | general_quirky | calendar_query | 0.91 | 今夜のホッケーゲームは何時ですか |
| m13242 | general_quirky | cooking_recipe | 0.90 | 一番美味しい抹茶ケーキのレシピは何 |

**drex-max@openrouter** (6)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 1.00 | 明かりを消して |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.99 | 暗くして |
| m13372 | general_quirky | calendar_query | 0.98 | 今夜のホッケーゲームは何時ですか |
| m15203 | social_query | news_query | 0.98 | 最新情報 |
| m13242 | general_quirky | cooking_recipe | 0.98 | 一番美味しい抹茶ケーキのレシピは何 |
| m4166 | audio_volume_other | audio_volume_up | 0.92 | 音量を最大にする |

**elephant@openrouter** (7)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m13242 | general_quirky | cooking_recipe | 0.99 | 一番美味しい抹茶ケーキのレシピは何 |
| m4166 | audio_volume_other | audio_volume_up | 0.99 | 音量を最大にする |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | 明かりを消して |
| m15203 | social_query | news_query | 0.98 | 最新情報 |
| m2255 | takeaway_order | takeaway_query | 0.95 | 星野珈琲でテイクアウトを注文できますか |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.94 | 暗くして |
| m14917 | qa_factoid | music_query | 0.92 | 米津玄師の最新アルバムはいつ発売 |

**gemini-decision-2@google** (2)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m13242 | general_quirky | cooking_recipe | 0.92 | 一番美味しい抹茶ケーキのレシピは何 |
| m10931 | lists_query | music_query | 0.92 | 私のプレイリストにある曲は何ですか |

**gemini-decision@google** (6)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m8978 | calendar_set | calendar_query | 0.99 | 私の上司との重要な会議を一週間後教えてください |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.95 | 暗くして |
| m8322 | general_quirky | recommendation_events | 0.94 | 今週末のフェアについてもっと知りたい |
| m13242 | general_quirky | cooking_recipe | 0.94 | 一番美味しい抹茶ケーキのレシピは何 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.92 | 明かりを消して |
| m15203 | social_query | news_query | 0.90 | 最新情報 |

**groundhog@openrouter** (8)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 1.00 | 明かりを消して |
| m15203 | social_query | news_query | 0.99 | 最新情報 |
| m13242 | general_quirky | cooking_recipe | 0.99 | 一番美味しい抹茶ケーキのレシピは何 |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.96 | 暗くして |
| m10931 | lists_query | music_query | 0.96 | 私のプレイリストにある曲は何ですか |
| m2255 | takeaway_order | takeaway_query | 0.95 | 星野珈琲でテイクアウトを注文できますか |
| m4166 | audio_volume_other | audio_volume_up | 0.93 | 音量を最大にする |
| m8322 | general_quirky | recommendation_events | 0.92 | 今週末のフェアについてもっと知りたい |

**heygen-decision@openrouter** (7)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m4166 | audio_volume_other | audio_volume_up | 0.99 | 音量を最大にする |
| m15203 | social_query | news_query | 0.94 | 最新情報 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.92 | 明かりを消して |
| m2255 | takeaway_order | takeaway_query | 0.91 | 星野珈琲でテイクアウトを注文できますか |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.91 | 暗くして |
| m13242 | general_quirky | cooking_recipe | 0.90 | 一番美味しい抹茶ケーキのレシピは何 |
| m13372 | general_quirky | calendar_query | 0.90 | 今夜のホッケーゲームは何時ですか |

**jev:1.14** (5)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m15203 | social_query | news_query | 1.00 | 最新情報 |
| m5911 | music_settings | play_music | 0.99 | 音楽をリプレイ |
| m13242 | general_quirky | cooking_recipe | 0.99 | 一番美味しい抹茶ケーキのレシピは何 |
| m10931 | lists_query | music_query | 0.94 | 私のプレイリストにある曲は何ですか |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.91 | 明かりを消して |

**jev:1.16** (9)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m15203 | social_query | news_query | 1.00 | 最新情報 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | 明かりを消して |
| m13242 | general_quirky | cooking_recipe | 0.98 | 一番美味しい抹茶ケーキのレシピは何 |
| m10931 | lists_query | music_query | 0.97 | 私のプレイリストにある曲は何ですか |
| m14917 | qa_factoid | music_query | 0.96 | 米津玄師の最新アルバムはいつ発売 |
| m5911 | music_settings | play_music | 0.96 | 音楽をリプレイ |
| m8322 | general_quirky | recommendation_events | 0.94 | 今週末のフェアについてもっと知りたい |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.91 | 暗くして |

**joey@openrouter** (9)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m13242 | general_quirky | cooking_recipe | 0.98 | 一番美味しい抹茶ケーキのレシピは何 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.98 | 明かりを消して |
| m10931 | lists_query | music_query | 0.98 | 私のプレイリストにある曲は何ですか |
| m4166 | audio_volume_other | audio_volume_up | 0.96 | 音量を最大にする |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.96 | 暗くして |
| m9554 | play_radio | play_music | 0.94 | ベイエフエム七八でロマンチックな音楽を再生する |
| m11273 | play_audiobook | play_podcasts | 0.92 | j. k. rowling の harry potter の次の回を再生して |
| m2578 | iot_hue_lightoff | iot_wemo_off | 0.92 | ポーチの電気を消す |

**lingdt-fast@openrouter** (23)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m13242 | general_quirky | cooking_recipe | 1.00 | 一番美味しい抹茶ケーキのレシピは何 |
| m3204 | music_likeness | music_dislikeness | 1.00 | ジャズが好きでディスコは嫌い |
| m15333 | social_query | social_post | 1.00 | インスタグラムに何か新しいこと |
| m4166 | audio_volume_other | audio_volume_up | 1.00 | 音量を最大にする |
| m5911 | music_settings | play_music | 1.00 | 音楽をリプレイ |
| m5812 | audio_volume_other | music_settings | 1.00 | 既定のオーディオ設定にする |
| m4130 | alarm_query | alarm_set | 1.00 | ダンス教室のためにアラームは設定されている |
| m944 | datetime_convert | datetime_query | 1.00 | ここと日本の時差はどれくらい |

**luna@decisions** (7)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m10931 | lists_query | music_query | 1.00 | 私のプレイリストにある曲は何ですか |
| m13242 | general_quirky | cooking_recipe | 0.99 | 一番美味しい抹茶ケーキのレシピは何 |
| m15203 | social_query | news_query | 0.98 | 最新情報 |
| m3204 | music_likeness | music_dislikeness | 0.97 | ジャズが好きでディスコは嫌い |
| m4166 | audio_volume_other | audio_volume_up | 0.93 | 音量を最大にする |
| m9562 | play_radio | play_music | 0.90 | この番組を再生してください |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.90 | 明かりを消して |

**mammoth@openrouter** (7)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m4166 | audio_volume_other | audio_volume_up | 0.99 | 音量を最大にする |
| m13242 | general_quirky | cooking_recipe | 0.99 | 一番美味しい抹茶ケーキのレシピは何 |
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | 明かりを消して |
| m15203 | social_query | news_query | 0.98 | 最新情報 |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.94 | 暗くして |
| m2255 | takeaway_order | takeaway_query | 0.93 | 星野珈琲でテイクアウトを注文できますか |
| m10931 | lists_query | music_query | 0.90 | 私のプレイリストにある曲は何ですか |

**mo@vercel** (10)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 1.00 | 明かりを消して |
| m13242 | general_quirky | cooking_recipe | 0.99 | 一番美味しい抹茶ケーキのレシピは何 |
| m15203 | social_query | news_query | 0.98 | 最新情報 |
| m4130 | alarm_query | alarm_set | 0.97 | ダンス教室のためにアラームは設定されている |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.97 | 暗くして |
| m4166 | audio_volume_other | audio_volume_up | 0.96 | 音量を最大にする |
| m6055 | iot_hue_lightoff | iot_hue_lighton | 0.96 | ガレージのライトをオンにしたままですか |
| m8322 | general_quirky | recommendation_events | 0.94 | 今週末のフェアについてもっと知りたい |

**reflex@openrouter** (11)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 1.00 | 明かりを消して |
| m4166 | audio_volume_other | audio_volume_up | 0.99 | 音量を最大にする |
| m15203 | social_query | news_query | 0.99 | 最新情報 |
| m2016 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | キッチンのライトを落とす |
| m13242 | general_quirky | cooking_recipe | 0.98 | 一番美味しい抹茶ケーキのレシピは何 |
| m50 | datetime_convert | datetime_query | 0.98 | g. m. t. プラス五の時間を教えて |
| m15333 | social_query | social_post | 0.98 | インスタグラムに何か新しいこと |
| m10931 | lists_query | music_query | 0.97 | 私のプレイリストにある曲は何ですか |

**span@openrouter** (8)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | 明かりを消して |
| m15203 | social_query | news_query | 0.99 | 最新情報 |
| m4166 | audio_volume_other | audio_volume_up | 0.99 | 音量を最大にする |
| m8322 | general_quirky | recommendation_events | 0.98 | 今週末のフェアについてもっと知りたい |
| m2016 | iot_hue_lightdim | iot_hue_lightoff | 0.97 | キッチンのライトを落とす |
| m5812 | audio_volume_other | music_settings | 0.95 | 既定のオーディオ設定にする |
| m13242 | general_quirky | cooking_recipe | 0.94 | 一番美味しい抹茶ケーキのレシピは何 |
| m2255 | takeaway_order | takeaway_query | 0.90 | 星野珈琲でテイクアウトを注文できますか |

**subq-snap-1.2@vercel** (4)

| id | label | answer | probability | case |
|---|---|---|---|---|
| m3834 | iot_hue_lightdim | iot_hue_lightoff | 0.99 | 明かりを消して |
| m13372 | general_quirky | calendar_query | 0.97 | 今夜のホッケーゲームは何時ですか |
| m14 | iot_hue_lighton | iot_hue_lightdim | 0.96 | 暗くして |
| m15203 | social_query | news_query | 0.93 | 最新情報 |


## Wrong, or right under 0.9

- bison@openrouter: 18 wrong, 27 right under 0.9, of 201
- clef-2@openrouter: 19 wrong, 11 right under 0.9, of 201
- clef-omni@openrouter: 20 wrong, 169 right under 0.9, of 201
- clef@openrouter: 22 wrong, 46 right under 0.9, of 201
- d1-ultra@openrouter: 27 wrong, 67 right under 0.9, of 201
- d1.2-ultra: 24 wrong, 60 right under 0.9, of 201
- d1.2: 27 wrong, 72 right under 0.9, of 201
- d1.3-ultra: 25 wrong, 46 right under 0.9, of 201
- decider-1.3@vercel: 17 wrong, 22 right under 0.9, of 201
- decider-flash@openrouter: 28 wrong, 22 right under 0.9, of 201
- decider@openrouter: 18 wrong, 23 right under 0.9, of 201
- decision-1.1@openrouter: 22 wrong, 22 right under 0.9, of 201
- decision-1@openrouter: 21 wrong, 19 right under 0.9, of 201
- drex-max-1.2@vercel: 17 wrong, 32 right under 0.9, of 201
- drex-max@openrouter: 22 wrong, 23 right under 0.9, of 201
- elephant@openrouter: 19 wrong, 28 right under 0.9, of 201
- gemini-decision-2@google: 23 wrong, 42 right under 0.9, of 201
- gemini-decision@google: 22 wrong, 45 right under 0.9, of 201
- groundhog@openrouter: 23 wrong, 20 right under 0.9, of 201
- heygen-decision@openrouter: 18 wrong, 22 right under 0.9, of 201
- jev:1.14: 31 wrong, 39 right under 0.9, of 201
- jev:1.16: 26 wrong, 28 right under 0.9, of 201
- joey@openrouter: 32 wrong, 32 right under 0.9, of 201
- kev@openrouter: 49 wrong, 138 right under 0.9, of 201
- lingdt-fast@openrouter: 39 wrong, 6 right under 0.9, of 201
- luna@decisions: 28 wrong, 47 right under 0.9, of 201
- mammoth@openrouter: 21 wrong, 22 right under 0.9, of 201
- mo@vercel: 30 wrong, 22 right under 0.9, of 201
- reflex@openrouter: 29 wrong, 20 right under 0.9, of 201
- span@openrouter: 25 wrong, 26 right under 0.9, of 201
- subq-snap-1.2@vercel: 18 wrong, 27 right under 0.9, of 201

Each one, with the label, the answer, its probability and the three likeliest answers: `unsure_or_wrong` in the JSON beside this file; `cases` there holds each case's state and its rationale.

## Cases the models disagree on (12 of 71)

| id | label | bison@openrouter | clef-2@openrouter | clef-omni@openrouter | clef@openrouter | d1-ultra@openrouter | d1.2-ultra | d1.2 | d1.3-ultra | decider-1.3@vercel | decider-flash@openrouter | decider@openrouter | decision-1.1@openrouter | decision-1@openrouter | drex-max-1.2@vercel | drex-max@openrouter | elephant@openrouter | gemini-decision-2@google | gemini-decision@google | groundhog@openrouter | heygen-decision@openrouter | jev:1.14 | jev:1.16 | joey@openrouter | kev@openrouter | lingdt-fast@openrouter | luna@decisions | mammoth@openrouter | mo@vercel | reflex@openrouter | span@openrouter | subq-snap-1.2@vercel | case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| m10931 | lists_query | music_query (0.71) | lists_query (0.64) | lists_query (0.84) | music_query (0.95) | music_query (0.89) | music_query (0.55) | music_query (0.79) | music_query (0.86) | music_query (0.97) | music_query (0.92) | lists_query (0.55) | music_query (0.93) | music_query (0.67) | lists_query (0.74) | music_query (0.83) | music_query (0.73) | music_query (0.92) | music_query (0.86) | music_query (0.96) | music_query (0.54) | music_query (0.94) | music_query (0.97) | music_query (0.98) | music_query (0.54) | lists_query (0.93) | music_query (1.00) | music_query (0.90) | music_query (0.93) | music_query (0.97) | music_query (0.42) | music_query (0.81) | 私のプレイリストにある曲は何ですか |
| m11273 | play_audiobook | play_audiobook (0.96) | play_audiobook (0.98) | play_audiobook (0.73) | play_audiobook (0.89) | play_audiobook (0.95) | play_audiobook (0.91) | play_audiobook (0.91) | play_audiobook (0.93) | play_audiobook (0.98) | play_audiobook (0.95) | play_audiobook (0.92) | play_audiobook (0.99) | play_audiobook (1.00) | play_audiobook (0.96) | play_audiobook (0.99) | play_audiobook (0.94) | play_audiobook (0.94) | play_audiobook (0.82) | play_audiobook (0.99) | play_audiobook (0.97) | play_audiobook (1.00) | play_audiobook (0.94) | play_podcasts (0.92) | recommendation_movies (0.29) | play_audiobook (1.00) | play_audiobook (0.65) | play_audiobook (0.85) | play_audiobook (0.99) | play_audiobook (1.00) | play_audiobook (1.00) | play_audiobook (0.91) | j. k. rowling の harry potter の次の回を再生して |
| m13172 | qa_maths | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.84) | qa_maths (0.97) | qa_maths (0.98) | qa_maths (0.95) | qa_maths (0.99) | qa_maths (0.95) | qa_maths (1.00) | qa_maths (0.97) | qa_maths (0.99) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.99) | qa_maths (0.97) | qa_maths (0.98) | qa_maths (0.99) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (0.90) | qa_maths (0.80) | play_music (0.61) | qa_maths (0.90) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (1.00) | 二かける二は |
| m13552 | qa_maths | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.84) | qa_maths (0.90) | qa_maths (0.99) | qa_maths (0.97) | qa_maths (0.97) | qa_maths (0.87) | qa_maths (1.00) | qa_maths (0.94) | qa_maths (0.99) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (0.98) | qa_maths (1.00) | qa_maths (0.99) | qa_maths (0.97) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (0.46) | datetime_query (0.07) | qa_maths (0.48) | qa_maths (0.99) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (1.00) | 六わる二は |
| m13766 | qa_maths | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.84) | qa_maths (0.97) | qa_maths (0.98) | qa_maths (0.95) | qa_maths (0.99) | qa_maths (0.95) | qa_maths (1.00) | qa_maths (0.97) | qa_maths (0.99) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (0.99) | qa_maths (0.97) | qa_maths (0.98) | qa_maths (0.99) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (0.90) | qa_maths (0.80) | play_music (0.61) | qa_maths (0.90) | qa_maths (0.99) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (1.00) | qa_maths (1.00) | 二かける二は |
| m14792 | recommendation_locations | recommendation_locations (0.74) | recommendation_locations (0.56) | general_quirky (0.71) | recommendation_locations (0.74) | recommendation_locations (0.85) | recommendation_locations (0.74) | recommendation_locations (0.78) | recommendation_locations (0.63) | recommendation_locations (0.97) | recommendation_locations (0.43) | recommendation_locations (0.95) | recommendation_locations (0.98) | recommendation_locations (0.99) | recommendation_locations (0.82) | recommendation_locations (0.98) | recommendation_locations (0.89) | recommendation_locations (0.92) | recommendation_locations (0.91) | recommendation_locations (0.96) | recommendation_locations (0.86) | recommendation_locations (0.94) | recommendation_locations (1.00) | recommendation_locations (0.78) | recommendation_locations (0.45) | transport_query (0.81) | recommendation_locations (0.94) | recommendation_locations (0.92) | recommendation_locations (0.99) | recommendation_locations (0.99) | recommendation_locations (0.98) | recommendation_locations (0.69) | 私の近くの散歩道はどこだか |
| m14889 | qa_definition | qa_definition (0.91) | qa_definition (1.00) | qa_definition (0.87) | qa_definition (0.97) | qa_definition (0.69) | qa_definition (0.35) | qa_definition (0.60) | qa_definition (0.48) | qa_definition (0.62) | qa_definition (0.98) | qa_definition (0.92) | qa_definition (0.92) | qa_definition (0.98) | qa_definition (0.82) | qa_definition (0.94) | qa_definition (0.96) | qa_definition (0.57) | qa_definition (0.85) | qa_definition (0.87) | qa_definition (0.95) | qa_factoid (0.54) | qa_definition (0.80) | qa_definition (0.98) | qa_factoid (0.14) | qa_definition (1.00) | qa_factoid (0.34) | qa_definition (0.95) | general_quirky (0.37) | qa_definition (0.79) | qa_definition (0.82) | qa_definition (1.00) | そのオブジェクトを説明してください |
| m15333 | social_query | social_query (0.97) | social_query (0.97) | social_query (0.73) | social_query (0.63) | social_query (0.94) | social_query (0.84) | social_query (0.52) | social_query (0.97) | social_query (1.00) | social_post (0.96) | social_query (1.00) | social_query (0.99) | social_query (1.00) | social_query (0.99) | social_query (0.95) | social_query (0.82) | social_query (0.76) | social_query (0.96) | social_query (0.58) | social_query (0.93) | social_post (0.82) | social_post (0.90) | social_query (0.96) | social_post (0.51) | social_post (1.00) | social_query (0.62) | social_query (0.98) | social_post (0.68) | social_post (0.98) | social_query (0.70) | social_query (0.55) | インスタグラムに何か新しいこと |
| m168 | takeaway_query | takeaway_query (0.96) | takeaway_query (0.96) | takeaway_query (0.68) | takeaway_query (0.88) | takeaway_query (0.65) | takeaway_query (0.78) | takeaway_query (0.88) | takeaway_query (0.74) | takeaway_query (0.99) | takeaway_query (0.62) | takeaway_query (0.98) | takeaway_query (0.96) | takeaway_query (0.99) | takeaway_query (0.91) | takeaway_query (0.62) | takeaway_query (0.98) | takeaway_query (0.91) | takeaway_query (0.80) | takeaway_query (0.93) | takeaway_query (0.94) | takeaway_query (0.77) | takeaway_query (0.98) | takeaway_query (0.85) | takeaway_query (0.53) | takeaway_query (1.00) | takeaway_query (0.76) | takeaway_query (0.98) | takeaway_order (0.54) | takeaway_query (0.55) | takeaway_query (0.93) | takeaway_query (0.99) | 持ち帰りできますか |
| m16983 | email_querycontact | email_querycontact (0.97) | email_querycontact (1.00) | email_querycontact (0.73) | email_querycontact (0.93) | email_querycontact (0.75) | email_querycontact (0.50) | email_querycontact (0.64) | email_querycontact (0.93) | email_querycontact (0.99) | email_querycontact (0.92) | email_querycontact (0.98) | email_querycontact (0.80) | email_querycontact (1.00) | email_querycontact (0.99) | email_querycontact (1.00) | email_querycontact (0.98) | email_querycontact (0.82) | email_querycontact (0.95) | email_querycontact (0.96) | email_querycontact (0.91) | qa_factoid (0.36) | email_querycontact (0.58) | email_querycontact (0.99) | email_querycontact (0.12) | email_querycontact (1.00) | qa_factoid (0.36) | email_querycontact (0.98) | email_querycontact (0.96) | email_querycontact (0.84) | email_querycontact (0.93) | email_querycontact (0.99) | 河野さんの事務所の電話番号を知っていますか |
| m2201 | news_query | news_query (0.97) | news_query (0.99) | news_query (0.82) | news_query (0.91) | news_query (0.94) | news_query (0.97) | news_query (0.92) | news_query (0.94) | news_query (1.00) | news_query (0.94) | news_query (0.98) | news_query (0.99) | news_query (0.99) | news_query (0.99) | news_query (0.99) | news_query (0.80) | news_query (0.98) | news_query (1.00) | news_query (1.00) | news_query (0.99) | news_query (1.00) | news_query (0.99) | play_radio (0.21) | news_query (0.15) | news_query (1.00) | news_query (0.82) | news_query (0.99) | news_query (0.87) | news_query (0.99) | news_query (0.98) | news_query (1.00) | エヌエッチケーの見出し |
| m2351 | iot_hue_lightchange | iot_hue_lightchange (0.83) | iot_hue_lightchange (0.99) | iot_hue_lightchange (0.75) | iot_hue_lightchange (0.97) | iot_hue_lightchange (0.77) | iot_hue_lightdim (0.52) | iot_hue_lightchange (0.54) | iot_hue_lightchange (0.56) | iot_hue_lightchange (0.73) | iot_hue_lightchange (0.84) | iot_hue_lightchange (0.85) | iot_hue_lightchange (0.72) | iot_hue_lightchange (0.77) | iot_hue_lightchange (0.63) | iot_hue_lightchange (0.67) | iot_hue_lightchange (0.70) | iot_hue_lightchange (0.82) | iot_hue_lightchange (0.74) | iot_hue_lightchange (0.92) | iot_hue_lightchange (0.93) | iot_hue_lightchange (0.70) | iot_hue_lightchange (0.63) | iot_hue_lightchange (0.96) | iot_hue_lightchange (0.16) | iot_hue_lightchange (1.00) | iot_hue_lightchange (0.98) | iot_hue_lightchange (0.90) | iot_hue_lightdim (0.84) | iot_hue_lightchange (0.88) | iot_hue_lightchange (0.66) | iot_hue_lightchange (0.84) | olly 家を明るい色から暗い色に変えて |
