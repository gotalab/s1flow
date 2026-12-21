# gh-ruff-kind

2026-12-17 · 210 labelled dev cases (feature 83, question 60, bug 52, documentation 15) · split: stratified k-fold (no test case among these: CV numbers only) · source: GitHub issues of astral-sh/ruff (labels applied by maintainers)

gemini-decision-2@google has the highest coverage at 90% accuracy, 35% [28, 41] (API cost $0.48 per 10k, p99 343ms). Its interval overlaps with bison@openrouter, clef-flash@openrouter, clef-omni@openrouter, d1.2-ultra, groundhog@openrouter: the objective cannot tell them apart; interval overlap does not establish equivalence. task.py names no tiebreak, so they are listed by name, unordered. jev:1.14 breaks a constraint and is left out (no min probability keeps coverage at 90% accuracy on the dev cases). jev:1.16 breaks a constraint and is left out (no min probability keeps coverage at 90% accuracy on the dev cases). luna@decisions breaks a constraint and is left out (no min probability keeps coverage at 90% accuracy on the dev cases). The highest raw accuracy (dev) is clef-omni@openrouter's, 62% [55, 69].

## Comparison

| model | scored | accuracy (all) | macro-F1 | AUROC | ECE | coverage | sure accuracy (lower bound) | refused | failed |
|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 210 | 59.5% [52, 66] | 0.53 | 0.88 | 0.25 | 25% [19, 31] | 90.6% (81.2%) | 0.0% (0/210) | 0/210 |
| clef-2@openrouter | 210 | 57.1% [50, 64] | 0.50 | 0.86 | 0.32 | 20% [15, 25] | 85.7% (73.7%) | 0.0% (0/210) | 0/210 |
| clef-flash@openrouter | 210 | 56.2% [49, 62] | 0.48 | 0.80 | 0.23 | 24% [19, 30] | 90.2% (80.5%) | 0.0% (0/210) | 0/210 |
| clef-omni@openrouter | 210 | 61.9% [55, 69] | 0.55 | 0.84 | 0.18 | 24% [18, 30] | 86.0% (75.3%) | 0.0% (0/210) | 0/210 |
| clef@openrouter | 210 | 58.1% [51, 65] | 0.51 | 0.84 | 0.30 | 8% [5, 12] | 88.2% (67.4%) | 0.0% (0/210) | 0/210 |
| d1-ultra@openrouter | 210 | 59.0% [52, 66] | 0.52 | 0.86 | 0.25 | 17% [11, 22] | 85.7% (72.3%) | 0.0% (0/210) | 0/210 |
| d1.2-ultra | 210 | 57.1% [50, 64] | 0.50 | 0.88 | 0.26 | 23% [17, 29] | 93.8% (84.6%) | 0.0% (0/210) | 0/210 |
| d1.2 | 210 | 56.7% [50, 63] | 0.51 | 0.86 | 0.28 | 10% [6, 15] | 86.4% (68.4%) | 0.0% (0/210) | 0/210 |
| d1.3-ultra | 210 | 61.4% [55, 69] | 0.56 | 0.87 | 0.17 | 20% [15, 25] | 83.3% (71.0%) | 0.0% (0/210) | 0/210 |
| decider-1.3@vercel | 210 | 57.6% [51, 64] | 0.53 | 0.87 | 0.35 | 11% [7, 15] | 87.0% (69.6%) | 0.0% (0/210) | 0/210 |
| decider-flash@openrouter | 210 | 61.0% [54, 67] | 0.54 | 0.85 | 0.27 | 19% [14, 25] | 90.0% (78.6%) | 0.0% (0/210) | 0/210 |
| decider@openrouter | 210 | 59.5% [53, 67] | 0.55 | 0.87 | 0.30 | 13% [9, 18] | 85.7% (70.2%) | 0.0% (0/210) | 0/210 |
| decision-1.1@openrouter | 210 | 61.4% [55, 68] | 0.55 | 0.84 | 0.32 | 7% [4, 11] | 66.7% (42.3%) | 0.0% (0/210) | 0/210 |
| decision-1@openrouter | 210 | 60.5% [54, 67] | 0.54 | 0.87 | 0.33 | 12% [8, 17] | 84.6% (68.2%) | 0.0% (0/210) | 0/210 |
| drex-max-1.2@vercel | 210 | 59.0% [52, 66] | 0.54 | 0.87 | 0.31 | 9% [5, 13] | 83.3% (62.3%) | 0.0% (0/210) | 0/210 |
| drex-max@openrouter | 210 | 59.5% [53, 67] | 0.55 | 0.86 | 0.32 | 4% [1, 7] | 75.0% (40.0%) | 0.0% (0/210) | 0/210 |
| elephant@openrouter | 210 | 56.7% [50, 63] | 0.49 | 0.84 | 0.33 | 13% [9, 18] | 89.3% (74.6%) | 0.0% (0/210) | 0/210 |
| gemini-decision-2@google | 210 | 60.5% [54, 67] | 0.56 | 0.90 | 0.26 | 35% [28, 41] | 89.2% (81.3%) | 0.0% (0/210) | 0/210 |
| gemini-decision@google | 210 | 60.0% [53, 67] | 0.54 | 0.86 | 0.27 | 17% [12, 22] | 83.3% (69.7%) | 0.0% (0/210) | 0/210 |
| groundhog@openrouter | 210 | 60.0% [53, 67] | 0.50 | 0.86 | 0.26 | 25% [19, 30] | 86.5% (76.2%) | 0.0% (0/210) | 0/210 |
| heygen-decision@openrouter | 210 | 58.1% [51, 65] | 0.52 | 0.82 | 0.34 | 1% [0, 3] | 33.3% (1.7%) | 0.0% (0/210) | 0/210 |
| jev:1.14 | 210 | 57.6% [50, 65] | 0.52 | 0.79 | 0.35 | 0% [0, 0] | — (0.0%) | 0.0% (0/210) | 0/210 |
| jev:1.16 | 210 | 57.6% [51, 64] | 0.51 | 0.80 | 0.36 | 0% [0, 0] | — (0.0%) | 0.0% (0/210) | 0/210 |
| joey@openrouter | 210 | 55.2% [49, 62] | 0.49 | 0.79 | 0.13 | 3% [1, 5] | 83.3% (41.8%) | 0.0% (0/210) | 0/210 |
| kev@openrouter | 210 | 60.5% [54, 67] | 0.56 | 0.82 | 0.05 | 10% [6, 14] | 80.0% (59.9%) | 0.0% (0/210) | 0/210 |
| lingdt-fast@openrouter | 210 | 57.1% [50, 64] | 0.52 | 0.79 | 0.31 | 21% [16, 27] | 86.4% (74.8%) | 0.0% (0/210) | 0/210 |
| luna@decisions | 210 | 58.1% [51, 65] | 0.53 | 0.80 | 0.35 | 0% [0, 0] | — (0.0%) | 0.0% (0/210) | 0/210 |
| mammoth@openrouter | 210 | 59.5% [53, 66] | 0.53 | 0.87 | 0.30 | 12% [8, 16] | 84.0% (67.0%) | 0.0% (0/210) | 0/210 |
| mo@vercel | 210 | 58.6% [52, 65] | 0.54 | 0.86 | 0.35 | 3% [1, 6] | 71.4% (34.1%) | 0.0% (0/210) | 0/210 |
| reflex@openrouter | 210 | 57.1% [50, 64] | 0.51 | 0.85 | 0.37 | 5% [2, 9] | 90.9% (63.6%) | 0.0% (0/210) | 0/210 |
| span@openrouter | 210 | 60.0% [53, 67] | 0.51 | 0.82 | 0.33 | 20% [15, 26] | 88.4% (77.1%) | 0.0% (0/210) | 0/210 |
| subq-snap-1.2@vercel | 210 | 60.0% [54, 67] | 0.55 | 0.86 | 0.34 | 2% [0, 4] | 75.0% (24.9%) | 0.0% (0/210) | 0/210 |

Answered by: bison@openrouter = baseten/bison-1-20261120; clef-2@openrouter = cloudflare/clef-2-20261211; clef-flash@openrouter = cloudflare/clef-flash; clef-omni@openrouter = cloudflare/clef-omni-20261009; clef@openrouter = cloudflare/clef; d1-ultra@openrouter = liquid/d1-ultra-20261015; d1.2-ultra = d1.2-ultra; d1.2 = d1.2; d1.3-ultra = d1.3-ultra; decider-1.3@vercel = perplexity/pplx-decider-v1.3; decider-flash@openrouter = perplexity/pplx-decider-flash-v1.2-20261016; decider@openrouter = perplexity/pplx-decider-v1.2-20261016; decision-1.1@openrouter = microsoft/microsoft-decision-1.1-20261117; decision-1@openrouter = microsoft/microsoft-decision-1-20261009; drex-max-1.2@vercel = nace-ai/drex-max-v1.2; drex-max@openrouter = nace-ai/drex-max-20261016; elephant@openrouter = baseten/elephant-1-20261021; gemini-decision-2@google = gemini-decision-2; gemini-decision@google = gemini-decision-1; groundhog@openrouter = baseten/groundhog-1-20261120; heygen-decision@openrouter = heygen/heygen-decision-1-20261112; jev:1.14 = jev-1.14.0; jev:1.16 = jev-1.16.0; joey@openrouter = baseten/joey-1-20261029; kev@openrouter = jaredpalmer/kev-4b-20260924; lingdt-fast@openrouter = antdigital/lingdt-decision-fast-1.0-20261126; luna@decisions = gpt-6-luna; mammoth@openrouter = baseten/mammoth-1-20261021; mo@vercel = modaic/mo; reflex@openrouter = morph/reflex-20261103; span@openrouter = respan/span-02-20261015; subq-snap-1.2@vercel = subquadratic/subq-snap-1.2. To compare versions, run each by name: `s1flow run <task> --models jev:1.14`.

## Objectives and constraints

| model | coverage at 90% accuracy | rule | constraints |
|---|---|---|---|
| bison@openrouter = | 25% [19, 31] | 0.96 | met |
| clef-flash@openrouter = | 24% [19, 30] | 0.91 | met |
| clef-omni@openrouter = | 24% [18, 30] | 0.92 | met |
| d1.2-ultra = | 23% [17, 29] | 0.94 | met |
| gemini-decision-2@google = | 35% [28, 41] | 0.96 | met |
| groundhog@openrouter = | 25% [19, 30] | 0.97 | met |
| lingdt-fast@openrouter | 21% [16, 27] | 1.00 | met |
| span@openrouter | 20% [15, 26] | 1.00 | met |
| clef-2@openrouter | 20% [15, 25] | 0.99 | met |
| d1.3-ultra | 20% [15, 25] | 0.94 | met |
| decider-flash@openrouter | 19% [14, 25] | 0.98 | met |
| gemini-decision@google | 17% [12, 22] | 0.99 | met |
| d1-ultra@openrouter | 17% [11, 22] | 0.97 | met |
| decider@openrouter | 13% [9, 18] | 0.99 | met |
| elephant@openrouter | 13% [9, 18] | 0.99 | met |
| decision-1@openrouter | 12% [8, 17] | 1.00 | met |
| mammoth@openrouter | 12% [8, 16] | 1.00 | met |
| decider-1.3@vercel | 11% [7, 15] | 1.00 | met |
| d1.2 | 10% [6, 15] | 0.97 | met |
| kev@openrouter | 10% [6, 14] | 0.83 | met |
| drex-max-1.2@vercel | 9% [5, 13] | 1.00 | met |
| clef@openrouter | 8% [5, 12] | 0.97 | met |
| decision-1.1@openrouter | 7% [4, 11] | 1.00 | met |
| reflex@openrouter | 5% [2, 9] | 1.00 | met |
| drex-max@openrouter | 4% [1, 7] | 1.00 | met |
| mo@vercel | 3% [1, 6] | 1.00 | met |
| joey@openrouter | 3% [1, 5] | 0.90 | met |
| subq-snap-1.2@vercel | 2% [0, 4] | 1.00 | met |
| heygen-decision@openrouter | 1% [0, 3] | 1.00 | met |
| jev:1.14 | 0% [0, 0] | — | no min probability keeps coverage at 90% accuracy on the dev cases |
| jev:1.16 | 0% [0, 0] | — | no min probability keeps coverage at 90% accuracy on the dev cases |
| luna@decisions | 0% [0, 0] | — | no min probability keeps coverage at 90% accuracy on the dev cases |

= marks the models whose interval on the primary objective (leftmost) overlaps the best one's; task.py's tiebreak orders them (its objectives read the way the primary sets; latency is p90, compared only when all were measured alike; API cost per 10k, the Calls section), and without one they are listed by name. Every objective is measured on the answers. The threshold is the min probability (Coverage) or P(positive) cut (on a yes/no question, every objective but Coverage and AUROC) the primary objective sets, among those that keep the task's floors (min_precision, min_recall) where it sets any; their shares are out of fold, so they can pass a floor a little.

## Calls (latency and API cost)

| model | calls | p50 | p90 | p99 | max | spread (p99/p50) | retried | concurrency | API cost per 10k | source | frontier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bison@openrouter | 210 | 237 ms | 292 ms | 477 ms | 580 ms | 2.0 | 0 | 2 | $0.50 | billed |  |
| clef-2@openrouter | 210 | 241 ms | 388 ms | 537 ms | 749 ms | 2.2 | 0 | 4 | $1.25 | billed |  |
| clef-flash@openrouter | 210 | 272 ms | 360 ms | 780 ms | 916 ms | 2.9 | 0 | 4 | $0.13 | billed | ○ |
| clef-omni@openrouter | 210 | 226 ms | 1239 ms | 3654 ms | 4853 ms | 16.2 | 0 | 4 | $0.78 | billed |  |
| clef@openrouter | 210 | 299 ms | 657 ms | 2857 ms | 3983 ms | 9.6 | 0 | 4 | $1.12 | billed |  |
| d1-ultra@openrouter | 210 | 792 ms | 5736 ms | 6194 ms | 6408 ms | 7.8 | 25 | 4 | $0.17 | billed |  |
| d1.2-ultra | 210 | 128 ms | 208 ms | 346 ms | 546 ms | 2.7 | 0 | 4 | $0.17 | billed | ○ |
| d1.2 | 210 | 131 ms | 170 ms | 331 ms | 498 ms | 2.5 | 0 | 4 | $0.08 | billed |  |
| d1.3-ultra | 210 | 165 ms | 208 ms | 395 ms | 534 ms | 2.4 | 0 | 4 | $0.17 | billed |  |
| decider-1.3@vercel | 210 | 358 ms | 445 ms | 790 ms | 841 ms | 2.2 | 0 | 4 | $0.09 | billed |  |
| decider-flash@openrouter | 210 | 130 ms | 147 ms | 253 ms | 413 ms | 1.9 | 0 | 4 | $0.05 | billed | ○ |
| decider@openrouter | 210 | 211 ms | 315 ms | 1026 ms | 1487 ms | 4.9 | 0 | 4 | $0.09 | billed |  |
| decision-1.1@openrouter | 210 | 224 ms | 249 ms | 385 ms | 543 ms | 1.7 | 0 | 4 | $0.18 | billed |  |
| decision-1@openrouter | 210 | 232 ms | 299 ms | 385 ms | 530 ms | 1.7 | 0 | 4 | $0.17 | billed |  |
| drex-max-1.2@vercel | 210 | 376 ms | 464 ms | 591 ms | 667 ms | 1.6 | 0 | 4 | $0.14 | billed |  |
| drex-max@openrouter | 210 | 409 ms | 650 ms | 1022 ms | 1260 ms | 2.5 | 0 | 4 | $0.28 | billed |  |
| elephant@openrouter | 210 | 161 ms | 176 ms | 236 ms | 270 ms | 1.5 | 0 | 4 | $0.17 | billed | ○ |
| gemini-decision-2@google | 210 | 150 ms | 242 ms | 343 ms | 376 ms | 2.3 | 0 | 4 | $0.48 | estimated | ○ |
| gemini-decision@google | 210 | 304 ms | 384 ms | 428 ms | 447 ms | 1.4 | 0 | 4 | $0.50 | estimated |  |
| groundhog@openrouter | 210 | 228 ms | 265 ms | 486 ms | 732 ms | 2.1 | 0 | 2 | $0.17 | billed | ○ |
| heygen-decision@openrouter | 210 | 301 ms | 601 ms | 1169 ms | 1666 ms | 3.9 | 0 | 4 | $0.50 | billed |  |
| jev:1.14 | 210 | 108 ms | 144 ms | 193 ms | 447 ms | 1.8 | 0 | 4 | $0.29 | estimated | ○ |
| jev:1.16 | 210 | 96 ms | 116 ms | 338 ms | 395 ms | 3.5 | 0 | 4 | $0.29 | estimated |  |
| joey@openrouter | 210 | 162 ms | 176 ms | 258 ms | 372 ms | 1.6 | 0 | 4 | $0.05 | billed |  |
| kev@openrouter | 210 | 625 ms | 907 ms | 1154 ms | 1385 ms | 1.8 | 0 | 4 | $0.16 | billed |  |
| lingdt-fast@openrouter | 210 | 1040 ms | 1180 ms | 1517 ms | 1687 ms | 1.5 | 0 | 2 | $0.0000 | billed | ○ |
| luna@decisions | 210 | 190 ms | 352 ms | 524 ms | 572 ms | 2.8 | 0 | 4 | $0.47 | estimated |  |
| mammoth@openrouter | 210 | 178 ms | 199 ms | 234 ms | 330 ms | 1.3 | 0 | 4 | $0.47 | billed | ○ |
| mo@vercel | 210 | 328 ms | 416 ms | 879 ms | 989 ms | 2.7 | 0 | 4 | $0.19 | billed |  |
| reflex@openrouter | 210 | 249 ms | 288 ms | 345 ms | 387 ms | 1.4 | 0 | 4 | $0.20 | billed |  |
| span@openrouter | 210 | 460 ms | 677 ms | 917 ms | 1010 ms | 2.0 | 0 | 4 | $0.05 | billed | ○ |
| subq-snap-1.2@vercel | 210 | 199 ms | 271 ms | 419 ms | 473 ms | 2.1 | 0 | 4 | $0.19 | billed |  |

Measured on the calls, not the answers: never an objective, only the constraints and the order of candidates the objectives tie (the p90 of each case's slowest call, then API cost). Frontier ○: no other model beats it on all three of the primary objective, API cost per 10k and p99.
Latency is the time from sending to receiving one call that answered (the round trip from here included), without retries or the wait before them. Many calls at once read slower, from the provider's load and this machine's connections: to compare models, measure every candidate again at the same concurrency (`s1flow run <task> --fresh --concurrency N`, the same N for all).
Where the API costs come from: billed: bison@openrouter, clef-2@openrouter, clef-flash@openrouter, clef-omni@openrouter, clef@openrouter, d1-ultra@openrouter, d1.2-ultra, d1.2, d1.3-ultra, decider-1.3@vercel, decider-flash@openrouter, decider@openrouter, decision-1.1@openrouter, decision-1@openrouter, drex-max-1.2@vercel, drex-max@openrouter, elephant@openrouter, groundhog@openrouter, heygen-decision@openrouter, joey@openrouter, kev@openrouter, lingdt-fast@openrouter, mammoth@openrouter, mo@vercel, reflex@openrouter, span@openrouter, subq-snap-1.2@vercel; estimated (recorded tokens times a list price: s1flow.toml's where dated, else the LLM price table's; not a bill): gemini-decision-2@google (list price of 2026-12-16), gemini-decision@google (list price of 2026-11-12), jev:1.14 (list price of 2026-10-03), jev:1.16 (list price of 2026-10-03), luna@decisions (list price of 2026-10-09). Billed and estimated API costs sit side by side, so their differences do not compare as they are.

## API cost and time for these cases

| model | API cost, total | time | per 10k (estimate) | concurrency |
|---|---|---|---|---|
| bison@openrouter | $0.01 | 27 s (estimated, 210 calls) | 21 min | 2 |
| clef-2@openrouter | $0.03 | 14 s (estimated, 210 calls) | 11 min | 4 |
| clef-flash@openrouter | $0.0027 | 15 s (estimated, 210 calls) | 12 min | 4 |
| clef-omni@openrouter | $0.02 | 27 s (estimated, 210 calls) | 21 min | 4 |
| clef@openrouter | $0.02 | 24 s (estimated, 210 calls) | 19 min | 4 |
| d1-ultra@openrouter | $0.0036 | 2 min (estimated, 210 calls) | 81 min | 4 |
| d1.2-ultra | $0.0036 | 8 s (estimated, 210 calls) | 6 min | 4 |
| d1.2 | $0.0017 | 7 s (estimated, 210 calls) | 6 min | 4 |
| d1.3-ultra | $0.0036 | 9 s (estimated, 210 calls) | 7 min | 4 |
| decider-1.3@vercel | $0.0019 | 19 s (estimated, 210 calls) | 15 min | 4 |
| decider-flash@openrouter | $0.0010 | 7 s (estimated, 210 calls) | 6 min | 4 |
| decider@openrouter | $0.0020 | 13 s (estimated, 210 calls) | 10 min | 4 |
| decision-1.1@openrouter | $0.0039 | 12 s (estimated, 210 calls) | 10 min | 4 |
| decision-1@openrouter | $0.0036 | 13 s (estimated, 210 calls) | 10 min | 4 |
| drex-max-1.2@vercel | $0.0030 | 20 s (estimated, 210 calls) | 16 min | 4 |
| drex-max@openrouter | $0.0059 | 23 s (estimated, 210 calls) | 18 min | 4 |
| elephant@openrouter | $0.0035 | 9 s (estimated, 210 calls) | 7 min | 4 |
| gemini-decision-2@google | $0.0100 | 9 s (estimated, 210 calls) | 7 min | 4 |
| gemini-decision@google | $0.01 | 16 s (estimated, 210 calls) | 12 min | 4 |
| groundhog@openrouter | $0.0036 | 25 s (estimated, 210 calls) | 20 min | 2 |
| heygen-decision@openrouter | $0.01 | 19 s (estimated, 210 calls) | 15 min | 4 |
| jev:1.14 | $0.0062 | 6 s (estimated, 210 calls) | 5 min | 4 |
| jev:1.16 | $0.0062 | 5 s (estimated, 210 calls) | 4 min | 4 |
| joey@openrouter | $0.0010 | 9 s (estimated, 210 calls) | 7 min | 4 |
| kev@openrouter | $0.0034 | 35 s (estimated, 210 calls) | 28 min | 4 |
| lingdt-fast@openrouter | $0.0000 | 2 min (estimated, 210 calls) | 88 min | 2 |
| luna@decisions | $0.0099 | 12 s (estimated, 210 calls) | 9 min | 4 |
| mammoth@openrouter | $0.0100 | 10 s (estimated, 210 calls) | 8 min | 4 |
| mo@vercel | $0.0040 | 19 s (estimated, 210 calls) | 15 min | 4 |
| reflex@openrouter | $0.0042 | 13 s (estimated, 210 calls) | 11 min | 4 |
| span@openrouter | $0.0010 | 26 s (estimated, 210 calls) | 21 min | 4 |
| subq-snap-1.2@vercel | $0.0039 | 11 s (estimated, 210 calls) | 9 min | 4 |

Measured: the wall time of a run that called every case. When every answer came from the cache, estimated as the calls' time summed and divided by the concurrency. The time depends more on the concurrency and the provider's rate limit than on the model.

Coverage: answering the most probable first, the largest share whose sure accuracy keeps the target 90%. The cut is chosen on each CV fold's fit side and measured on its eval side. The lower bound is a one-sided 95% Clopper-Pearson; [ ] is a 95% bootstrap interval.
Scored: every labelled dev case the model answered or refused; held-out test results come only when a candidate is adopted. Refused: the share of the scored cases the model refused or does not support, each counted as no answer (wrong, and never sure). Failed counts calls.

## Wrong at a high probability (0.9 or more)

**bison@openrouter** (27)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28097 | question | feature | 0.98 | Option to use `code:name` for rules and output |
| #28308 | question | bug | 0.98 | fatal error while checking app.py please open an issue |
| #26449 | question | bug | 0.97 | ruff format strips mandatory parens from multi-exception except claus… |
| #25550 | question | bug | 0.97 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #28519 | question | feature | 0.97 | [Formatter feature request] Config option for trailing comma |
| #27246 | question | feature | 0.96 | Add possibility to disable autofixes for certain files |
| #24827 | question | bug | 0.96 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #28998 | question | bug | 0.96 | PLW0108 False positive when lambda executes a list element |

**clef-2@openrouter** (48)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #27379 | question | bug | 0.99 | False positive Undefined name for self-referential return annotation … |
| #28675 | question | bug | 0.99 | ERA001 false positive on "# pytest: foo=bar" |
| #28998 | question | bug | 0.99 | PLW0108 False positive when lambda executes a list element |
| #26449 | question | bug | 0.99 | ruff format strips mandatory parens from multi-exception except claus… |
| #27775 | question | bug | 0.99 | False positive on TRY203 |
| #24827 | question | bug | 0.99 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #27930 | question | bug | 0.99 | ruff check treats tomllib as not being part of the standard library |
| #25550 | question | bug | 0.99 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |

**clef-flash@openrouter** (7)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26850 | question | feature | 0.94 | Include sqlmodel.SQLModel in runtime evaluated base classes |
| #28998 | question | bug | 0.92 | PLW0108 False positive when lambda executes a list element |
| #27775 | question | bug | 0.92 | False positive on TRY203 |
| #24887 | question | bug | 0.91 | F632: false positive |
| #25140 | question | feature | 0.91 | Rule for orphan literals? |
| #27578 | feature | bug | 0.91 | False positive "f-string" message |
| #26951 | feature | bug | 0.90 | RUF052 false negatives for `class`, `def`, and `import` bindings |

**clef-omni@openrouter** (11)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28308 | question | bug | 0.92 | fatal error while checking app.py please open an issue |
| #24887 | question | bug | 0.92 | F632: false positive |
| #28519 | question | feature | 0.92 | [Formatter feature request] Config option for trailing comma |
| #26850 | question | feature | 0.92 | Include sqlmodel.SQLModel in runtime evaluated base classes |
| #26522 | feature | bug | 0.92 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #26449 | question | bug | 0.91 | ruff format strips mandatory parens from multi-exception except claus… |
| #27775 | question | bug | 0.91 | False positive on TRY203 |
| #28675 | question | bug | 0.91 | ERA001 false positive on "# pytest: foo=bar" |

**clef@openrouter** (41)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26951 | feature | bug | 0.97 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #27379 | question | bug | 0.97 | False positive Undefined name for self-referential return annotation … |
| #26522 | feature | bug | 0.97 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #28675 | question | bug | 0.97 | ERA001 false positive on "# pytest: foo=bar" |
| #27775 | question | bug | 0.97 | False positive on TRY203 |
| #26850 | question | feature | 0.96 | Include sqlmodel.SQLModel in runtime evaluated base classes |
| #28998 | question | bug | 0.96 | PLW0108 False positive when lambda executes a list element |
| #28519 | question | feature | 0.96 | [Formatter feature request] Config option for trailing comma |

**d1-ultra@openrouter** (24)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #27379 | question | bug | 0.99 | False positive Undefined name for self-referential return annotation … |
| #28675 | question | bug | 0.98 | ERA001 false positive on "# pytest: foo=bar" |
| #28998 | question | bug | 0.97 | PLW0108 False positive when lambda executes a list element |
| #28040 | feature | bug | 0.97 | ASYNC240 false positive for `Path.glob()` iterator on offloaded thread |
| #28519 | question | feature | 0.97 | [Formatter feature request] Config option for trailing comma |
| #26449 | question | bug | 0.97 | ruff format strips mandatory parens from multi-exception except claus… |
| #27775 | question | bug | 0.97 | False positive on TRY203 |
| #27578 | feature | bug | 0.96 | False positive "f-string" message |

**d1.2-ultra** (20)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #27379 | question | bug | 0.97 | False positive Undefined name for self-referential return annotation … |
| #25550 | question | bug | 0.96 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #26646 | question | bug | 0.95 | F722 False Positive (Syntax error in forward annotation) |
| #27775 | question | bug | 0.94 | False positive on TRY203 |
| #28998 | question | bug | 0.94 | PLW0108 False positive when lambda executes a list element |
| #26449 | question | bug | 0.94 | ruff format strips mandatory parens from multi-exception except claus… |
| #27369 | feature | bug | 0.93 | TC001/TC002/TC003 false negative when using a type as generic paramet… |
| #24887 | question | bug | 0.93 | F632: false positive |

**d1.2** (27)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #27379 | question | bug | 0.98 | False positive Undefined name for self-referential return annotation … |
| #26522 | feature | bug | 0.97 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #28675 | question | bug | 0.97 | ERA001 false positive on "# pytest: foo=bar" |
| #28998 | question | bug | 0.97 | PLW0108 False positive when lambda executes a list element |
| #25550 | question | bug | 0.97 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #26951 | feature | bug | 0.97 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #24563 | feature | bug | 0.96 | PLC2701 false positive for a private name import used in a type param… |
| #26646 | question | bug | 0.96 | F722 False Positive (Syntax error in forward annotation) |

**d1.3-ultra** (13)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28998 | question | bug | 0.95 | PLW0108 False positive when lambda executes a list element |
| #27379 | question | bug | 0.94 | False positive Undefined name for self-referential return annotation … |
| #26646 | question | bug | 0.94 | F722 False Positive (Syntax error in forward annotation) |
| #26524 | question | bug | 0.94 | Ruff check with --fix removes applicable noqa TRY400 |
| #28308 | question | bug | 0.94 | fatal error while checking app.py please open an issue |
| #28675 | question | bug | 0.93 | ERA001 false positive on "# pytest: foo=bar" |
| #24887 | question | bug | 0.93 | F632: false positive |
| #26449 | question | bug | 0.92 | ruff format strips mandatory parens from multi-exception except claus… |

**decider-1.3@vercel** (53)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |
| #26646 | question | bug | 1.00 | F722 False Positive (Syntax error in forward annotation) |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #27432 | question | bug | 1.00 | Ruff reports S604 on creating a shapely.geometry.Polygon |
| #27930 | question | bug | 1.00 | ruff check treats tomllib as not being part of the standard library |

**decider-flash@openrouter** (38)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #27379 | question | bug | 0.99 | False positive Undefined name for self-referential return annotation … |
| #28998 | question | bug | 0.99 | PLW0108 False positive when lambda executes a list element |
| #24827 | question | bug | 0.99 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #27537 | feature | bug | 0.98 | `unused-function-argument` - false negative when argument is reassign… |
| #28308 | question | bug | 0.98 | fatal error while checking app.py please open an issue |
| #26522 | feature | bug | 0.98 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #24563 | feature | bug | 0.98 | PLC2701 false positive for a private name import used in a type param… |
| #26449 | question | bug | 0.98 | ruff format strips mandatory parens from multi-exception except claus… |

**decider@openrouter** (40)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26646 | question | bug | 1.00 | F722 False Positive (Syntax error in forward annotation) |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #25550 | question | bug | 0.99 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #26449 | question | bug | 0.99 | ruff format strips mandatory parens from multi-exception except claus… |
| #24715 | question | bug | 0.99 | PT006 breaks when only one argname |
| #24785 | feature | bug | 0.99 | `unused-async` (`RUF029`) - false negative on methods |
| #27369 | feature | bug | 0.99 | TC001/TC002/TC003 false negative when using a type as generic paramet… |

**decision-1.1@openrouter** (55)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #27432 | question | bug | 1.00 | Ruff reports S604 on creating a shapely.geometry.Polygon |
| #26522 | feature | bug | 1.00 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #28519 | question | feature | 1.00 | [Formatter feature request] Config option for trailing comma |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |

**decision-1@openrouter** (56)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #27775 | question | bug | 1.00 | False positive on TRY203 |
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |
| #28040 | feature | bug | 1.00 | ASYNC240 false positive for `Path.glob()` iterator on offloaded thread |

**drex-max-1.2@vercel** (44)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #27775 | question | bug | 1.00 | False positive on TRY203 |
| #27369 | feature | bug | 1.00 | TC001/TC002/TC003 false negative when using a type as generic paramet… |
| #26646 | question | bug | 1.00 | F722 False Positive (Syntax error in forward annotation) |
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |

**drex-max@openrouter** (47)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #26646 | question | bug | 1.00 | F722 False Positive (Syntax error in forward annotation) |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |
| #24785 | feature | bug | 1.00 | `unused-async` (`RUF029`) - false negative on methods |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |

**elephant@openrouter** (52)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #28998 | question | bug | 0.99 | PLW0108 False positive when lambda executes a list element |
| #28675 | question | bug | 0.99 | ERA001 false positive on "# pytest: foo=bar" |
| #24827 | question | bug | 0.99 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #26951 | feature | bug | 0.99 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #28040 | feature | bug | 0.99 | ASYNC240 false positive for `Path.glob()` iterator on offloaded thread |

**gemini-decision-2@google** (32)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28998 | question | bug | 0.98 | PLW0108 False positive when lambda executes a list element |
| #26646 | question | bug | 0.97 | F722 False Positive (Syntax error in forward annotation) |
| #26524 | question | bug | 0.97 | Ruff check with --fix removes applicable noqa TRY400 |
| #28097 | question | feature | 0.97 | Option to use `code:name` for rules and output |
| #28675 | question | bug | 0.96 | ERA001 false positive on "# pytest: foo=bar" |
| #26951 | feature | bug | 0.96 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #27379 | question | bug | 0.96 | False positive Undefined name for self-referential return annotation … |
| #27432 | question | bug | 0.96 | Ruff reports S604 on creating a shapely.geometry.Polygon |

**gemini-decision@google** (32)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28519 | question | feature | 0.99 | [Formatter feature request] Config option for trailing comma |
| #28998 | question | bug | 0.99 | PLW0108 False positive when lambda executes a list element |
| #27379 | question | bug | 0.99 | False positive Undefined name for self-referential return annotation … |
| #27246 | question | feature | 0.99 | Add possibility to disable autofixes for certain files |
| #28097 | question | feature | 0.99 | Option to use `code:name` for rules and output |
| #26850 | question | feature | 0.99 | Include sqlmodel.SQLModel in runtime evaluated base classes |
| #26522 | feature | bug | 0.99 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #28308 | question | bug | 0.98 | fatal error while checking app.py please open an issue |

**groundhog@openrouter** (27)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28519 | question | feature | 0.99 | [Formatter feature request] Config option for trailing comma |
| #26449 | question | bug | 0.98 | ruff format strips mandatory parens from multi-exception except claus… |
| #28675 | question | bug | 0.98 | ERA001 false positive on "# pytest: foo=bar" |
| #25550 | question | bug | 0.98 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #28308 | question | bug | 0.97 | fatal error while checking app.py please open an issue |
| #24887 | question | bug | 0.97 | F632: false positive |
| #27432 | question | bug | 0.97 | Ruff reports S604 on creating a shapely.geometry.Polygon |
| #27379 | question | bug | 0.97 | False positive Undefined name for self-referential return annotation … |

**heygen-decision@openrouter** (60)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26522 | feature | bug | 1.00 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #27432 | question | bug | 1.00 | Ruff reports S604 on creating a shapely.geometry.Polygon |
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #24785 | feature | bug | 1.00 | `unused-async` (`RUF029`) - false negative on methods |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #28308 | question | bug | 1.00 | fatal error while checking app.py please open an issue |
| #25550 | question | bug | 0.99 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |

**jev:1.14** (62)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #24563 | feature | bug | 1.00 | PLC2701 false positive for a private name import used in a type param… |
| #24785 | feature | bug | 1.00 | `unused-async` (`RUF029`) - false negative on methods |
| #24751 | feature | bug | 1.00 | False positive BLE001 when using structlog's async logger (await logg… |
| #24827 | question | bug | 1.00 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #24887 | question | bug | 1.00 | F632: false positive |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #26522 | feature | bug | 1.00 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #26524 | question | bug | 1.00 | Ruff check with --fix removes applicable noqa TRY400 |

**jev:1.16** (63)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #24563 | feature | bug | 1.00 | PLC2701 false positive for a private name import used in a type param… |
| #24715 | question | bug | 1.00 | PT006 breaks when only one argname |
| #24785 | feature | bug | 1.00 | `unused-async` (`RUF029`) - false negative on methods |
| #24827 | question | bug | 1.00 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #24887 | question | bug | 1.00 | F632: false positive |
| #26522 | feature | bug | 1.00 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #26524 | question | bug | 1.00 | Ruff check with --fix removes applicable noqa TRY400 |
| #26646 | question | bug | 1.00 | F722 False Positive (Syntax error in forward annotation) |

**joey@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28519 | question | feature | 0.91 | [Formatter feature request] Config option for trailing comma |

**kev@openrouter** (1)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28519 | question | feature | 0.91 | [Formatter feature request] Config option for trailing comma |

**lingdt-fast@openrouter** (44)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28308 | question | bug | 1.00 | fatal error while checking app.py please open an issue |
| #25916 | question | feature | 1.00 | SIM115 open() inside a return statement not reported |
| #28922 | feature | documentation | 1.00 | B018: useless-expression one more example to document |
| #25653 | bug | feature | 1.00 | `RUF070` fix may move yields in an async generator function outside o… |
| #28861 | bug | feature | 1.00 | PLR1711 useless-return removes comments |
| #24563 | feature | bug | 1.00 | PLC2701 false positive for a private name import used in a type param… |
| #27870 | bug | question | 1.00 | PT017 triggers twice at the same location |
| #26139 | question | bug | 1.00 | Incorrect check_name in report for the rule D421 |

**luna@decisions** (64)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #24549 | question | bug | 1.00 | Serious slowdown of jupyter notebooks in vs code |
| #24751 | feature | bug | 1.00 | False positive BLE001 when using structlog's async logger (await logg… |
| #24827 | question | bug | 1.00 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #26522 | feature | bug | 1.00 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #25916 | question | bug | 1.00 | SIM115 open() inside a return statement not reported |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |

**mammoth@openrouter** (41)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #26522 | feature | bug | 1.00 | RUF059 and F841 not detected when calling locals() before unpacking a… |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #24827 | question | bug | 1.00 | N805 auto-fix unsafely renames meaningful parameter to `self` |
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |
| #24887 | question | bug | 1.00 | F632: false positive |

**mo@vercel** (58)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #25550 | question | bug | 1.00 | ruff format (py314 target) incorrectly rewrites except (A, B): to exc… |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #24785 | feature | bug | 1.00 | `unused-async` (`RUF029`) - false negative on methods |
| #27775 | question | bug | 1.00 | False positive on TRY203 |
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |

**reflex@openrouter** (63)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |
| #26524 | question | bug | 1.00 | Ruff check with --fix removes applicable noqa TRY400 |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #27432 | question | bug | 1.00 | Ruff reports S604 on creating a shapely.geometry.Polygon |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #26646 | question | bug | 1.00 | F722 False Positive (Syntax error in forward annotation) |
| #24715 | question | bug | 1.00 | PT006 breaks when only one argname |
| #27775 | question | bug | 1.00 | False positive on TRY203 |

**span@openrouter** (57)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #28519 | question | feature | 1.00 | [Formatter feature request] Config option for trailing comma |
| #27246 | question | feature | 1.00 | Add possibility to disable autofixes for certain files |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #28097 | question | feature | 1.00 | Option to use `code:name` for rules and output |
| #26951 | feature | bug | 1.00 | RUF052 false negatives for `class`, `def`, and `import` bindings |
| #26449 | question | bug | 0.99 | ruff format strips mandatory parens from multi-exception except claus… |
| #28675 | question | bug | 0.99 | ERA001 false positive on "# pytest: foo=bar" |
| #27379 | question | bug | 0.99 | False positive Undefined name for self-referential return annotation … |

**subq-snap-1.2@vercel** (57)

| id | label | answer | probability | case |
|---|---|---|---|---|
| #26646 | question | bug | 1.00 | F722 False Positive (Syntax error in forward annotation) |
| #28998 | question | bug | 1.00 | PLW0108 False positive when lambda executes a list element |
| #28675 | question | bug | 1.00 | ERA001 false positive on "# pytest: foo=bar" |
| #27379 | question | bug | 1.00 | False positive Undefined name for self-referential return annotation … |
| #26449 | question | bug | 1.00 | ruff format strips mandatory parens from multi-exception except claus… |
| #27432 | question | bug | 1.00 | Ruff reports S604 on creating a shapely.geometry.Polygon |
| #27930 | question | bug | 1.00 | ruff check treats tomllib as not being part of the standard library |
| #28097 | question | feature | 1.00 | Option to use `code:name` for rules and output |


## Wrong, or right under 0.9

- bison@openrouter: 85 wrong, 42 right under 0.9, of 210
- clef-2@openrouter: 90 wrong, 16 right under 0.9, of 210
- clef-flash@openrouter: 92 wrong, 69 right under 0.9, of 210
- clef-omni@openrouter: 80 wrong, 74 right under 0.9, of 210
- clef@openrouter: 88 wrong, 26 right under 0.9, of 210
- d1-ultra@openrouter: 86 wrong, 42 right under 0.9, of 210
- d1.2-ultra: 90 wrong, 45 right under 0.9, of 210
- d1.2: 91 wrong, 38 right under 0.9, of 210
- d1.3-ultra: 81 wrong, 66 right under 0.9, of 210
- decider-1.3@vercel: 89 wrong, 16 right under 0.9, of 210
- decider-flash@openrouter: 82 wrong, 32 right under 0.9, of 210
- decider@openrouter: 85 wrong, 20 right under 0.9, of 210
- decision-1.1@openrouter: 81 wrong, 16 right under 0.9, of 210
- decision-1@openrouter: 83 wrong, 16 right under 0.9, of 210
- drex-max-1.2@vercel: 86 wrong, 17 right under 0.9, of 210
- drex-max@openrouter: 85 wrong, 18 right under 0.9, of 210
- elephant@openrouter: 91 wrong, 18 right under 0.9, of 210
- gemini-decision-2@google: 83 wrong, 28 right under 0.9, of 210
- gemini-decision@google: 84 wrong, 27 right under 0.9, of 210
- groundhog@openrouter: 84 wrong, 34 right under 0.9, of 210
- heygen-decision@openrouter: 88 wrong, 15 right under 0.9, of 210
- jev:1.14: 89 wrong, 17 right under 0.9, of 210
- jev:1.16: 89 wrong, 14 right under 0.9, of 210
- joey@openrouter: 94 wrong, 106 right under 0.9, of 210
- kev@openrouter: 83 wrong, 124 right under 0.9, of 210
- lingdt-fast@openrouter: 90 wrong, 33 right under 0.9, of 210
- luna@decisions: 88 wrong, 17 right under 0.9, of 210
- mammoth@openrouter: 85 wrong, 24 right under 0.9, of 210
- mo@vercel: 87 wrong, 15 right under 0.9, of 210
- reflex@openrouter: 90 wrong, 10 right under 0.9, of 210
- span@openrouter: 84 wrong, 22 right under 0.9, of 210
- subq-snap-1.2@vercel: 84 wrong, 11 right under 0.9, of 210

Each one, with the label, the answer, its probability and the three likeliest answers: `unsure_or_wrong` in the JSON beside this file; `cases` there holds each case's state and its rationale.

## Cases the models disagree on (12 of 97)

| id | label | bison@openrouter | clef-2@openrouter | clef-flash@openrouter | clef-omni@openrouter | clef@openrouter | d1-ultra@openrouter | d1.2-ultra | d1.2 | d1.3-ultra | decider-1.3@vercel | decider-flash@openrouter | decider@openrouter | decision-1.1@openrouter | decision-1@openrouter | drex-max-1.2@vercel | drex-max@openrouter | elephant@openrouter | gemini-decision-2@google | gemini-decision@google | groundhog@openrouter | heygen-decision@openrouter | jev:1.14 | jev:1.16 | joey@openrouter | kev@openrouter | lingdt-fast@openrouter | luna@decisions | mammoth@openrouter | mo@vercel | reflex@openrouter | span@openrouter | subq-snap-1.2@vercel | case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| #24549 | question | bug (0.93) | bug (0.59) | bug (0.55) | bug (0.48) | bug (0.75) | bug (0.89) | bug (0.85) | bug (0.82) | bug (0.68) | bug (0.97) | question (0.57) | bug (0.84) | bug (0.88) | bug (0.68) | bug (0.85) | bug (0.95) | bug (0.85) | bug (0.95) | bug (0.84) | bug (0.88) | bug (0.97) | bug (0.97) | bug (0.94) | bug (0.71) | question (0.59) | question (0.96) | bug (1.00) | bug (0.93) | bug (0.98) | bug (1.00) | bug (0.95) | bug (0.98) | Serious slowdown of jupyter notebooks in vs code |
| #25105 | feature | feature (0.97) | feature (0.99) | feature (0.93) | feature (0.86) | feature (0.96) | feature (0.95) | feature (0.93) | feature (0.91) | feature (0.92) | feature (1.00) | feature (0.94) | feature (0.98) | feature (1.00) | feature (1.00) | feature (0.99) | feature (0.99) | feature (0.98) | feature (0.96) | feature (0.99) | feature (0.97) | feature (0.99) | feature (0.98) | feature (1.00) | question (0.58) | feature (0.67) | feature (1.00) | feature (0.97) | feature (0.99) | feature (0.99) | feature (1.00) | feature (1.00) | feature (1.00) | `pyupgrade` should rewrite `abc.{abstractclassmethod, abstractstaticm… |
| #25296 | feature | feature (0.97) | feature (0.99) | feature (0.97) | feature (0.93) | feature (0.97) | feature (0.98) | feature (0.96) | feature (0.96) | feature (0.93) | feature (1.00) | feature (1.00) | feature (0.99) | feature (1.00) | feature (1.00) | feature (1.00) | feature (1.00) | feature (1.00) | feature (0.97) | feature (0.99) | feature (0.98) | feature (0.98) | feature (1.00) | feature (1.00) | bug (0.35) | feature (0.83) | feature (1.00) | feature (0.99) | feature (1.00) | feature (1.00) | feature (1.00) | feature (1.00) | feature (1.00) | Rule idea: class-level None can make runtime protocol checks slow |
| #25470 | bug | bug (0.96) | bug (0.98) | bug (0.81) | bug (0.90) | bug (0.95) | bug (0.93) | bug (0.94) | bug (0.97) | bug (0.93) | bug (1.00) | bug (0.98) | bug (0.99) | bug (1.00) | bug (0.99) | bug (1.00) | bug (1.00) | bug (0.99) | bug (0.97) | bug (0.98) | bug (0.98) | bug (0.99) | bug (1.00) | bug (1.00) | bug (0.81) | bug (0.75) | feature (0.84) | bug (0.99) | bug (0.98) | bug (1.00) | bug (1.00) | bug (0.98) | bug (1.00) | SIM114 deletes comments |
| #25535 | bug | bug (0.91) | bug (0.94) | bug (0.70) | bug (0.70) | bug (0.88) | bug (0.83) | bug (0.84) | bug (0.89) | bug (0.85) | bug (0.97) | bug (0.57) | bug (0.91) | bug (0.94) | bug (0.96) | bug (0.97) | bug (0.97) | bug (0.83) | bug (0.87) | bug (0.92) | bug (0.78) | bug (0.97) | bug (1.00) | bug (1.00) | bug (0.59) | bug (0.39) | question (0.99) | bug (0.99) | bug (0.82) | bug (0.99) | bug (1.00) | bug (0.89) | bug (0.98) | ERA001 conflicts with ruff: ignore supression |
| #25653 | bug | bug (0.84) | bug (0.95) | bug (0.85) | bug (0.85) | bug (0.90) | bug (0.80) | bug (0.86) | bug (0.95) | bug (0.89) | bug (0.97) | bug (0.90) | bug (0.95) | bug (0.97) | bug (0.85) | bug (0.98) | bug (0.98) | bug (0.88) | bug (0.93) | bug (0.92) | bug (0.87) | bug (0.97) | bug (1.00) | bug (1.00) | bug (0.66) | bug (0.42) | feature (1.00) | bug (1.00) | bug (0.89) | bug (0.99) | bug (1.00) | bug (0.95) | bug (0.99) | `RUF070` fix may move yields in an async generator function outside o… |
| #25905 | bug | bug (0.94) | bug (0.99) | bug (0.88) | bug (0.89) | bug (0.97) | bug (0.95) | bug (0.95) | bug (0.97) | bug (0.94) | bug (1.00) | bug (0.98) | bug (0.99) | bug (1.00) | bug (1.00) | bug (1.00) | bug (1.00) | bug (0.99) | bug (0.96) | bug (0.96) | bug (0.97) | bug (0.99) | bug (1.00) | bug (1.00) | bug (0.65) | bug (0.56) | feature (0.78) | bug (0.99) | bug (0.99) | bug (1.00) | bug (1.00) | bug (0.96) | bug (1.00) | `bad-exit-annotation` (`PYI036`) - false positive when using a generi… |
| #25916 | question | bug (0.90) | bug (0.95) | bug (0.85) | bug (0.83) | bug (0.95) | bug (0.65) | bug (0.91) | bug (0.95) | bug (0.65) | bug (0.98) | bug (0.97) | bug (0.97) | bug (0.98) | bug (0.99) | bug (0.99) | bug (0.98) | bug (0.98) | bug (0.95) | bug (0.98) | bug (0.89) | bug (0.99) | bug (1.00) | bug (0.99) | bug (0.83) | bug (0.73) | feature (1.00) | bug (1.00) | bug (0.98) | bug (0.99) | bug (1.00) | bug (0.95) | bug (1.00) | SIM115 open() inside a return statement not reported |
| #26278 | question | bug (0.63) | bug (0.82) | bug (0.78) | bug (0.83) | bug (0.80) | bug (0.62) | bug (0.51) | bug (0.79) | bug (0.49) | bug (0.68) | bug (0.82) | bug (0.52) | bug (0.86) | bug (0.95) | bug (0.70) | bug (0.51) | bug (0.87) | question (0.75) | bug (0.46) | bug (0.80) | bug (0.95) | bug (1.00) | bug (0.70) | bug (0.52) | bug (0.59) | question (0.94) | bug (0.91) | bug (0.77) | question (0.68) | bug (0.92) | bug (0.98) | bug (0.77) | Ruff 0.15.14 ignores critical bad import in favor of reporting UP031 … |
| #26282 | bug | bug (0.84) | bug (0.96) | bug (0.69) | bug (0.71) | bug (0.89) | bug (0.87) | bug (0.88) | bug (0.93) | bug (0.74) | bug (0.99) | bug (0.83) | bug (0.98) | bug (0.99) | bug (1.00) | bug (0.98) | bug (0.99) | bug (0.96) | bug (0.90) | bug (0.84) | bug (0.80) | bug (0.96) | bug (1.00) | bug (1.00) | bug (0.43) | bug (0.56) | question (0.72) | bug (0.99) | bug (0.98) | bug (1.00) | bug (1.00) | bug (0.95) | bug (0.99) | Additional `noqa` vs `ruff:ignore` discrepancies |
| #26287 | bug | bug (0.93) | bug (0.98) | bug (0.73) | bug (0.78) | bug (0.94) | bug (0.94) | bug (0.93) | bug (0.91) | bug (0.90) | bug (1.00) | bug (0.92) | bug (1.00) | bug (0.98) | bug (1.00) | bug (0.99) | bug (1.00) | bug (0.99) | bug (0.94) | bug (0.92) | bug (0.97) | bug (0.99) | bug (1.00) | bug (1.00) | bug (0.60) | bug (0.44) | question (0.53) | bug (1.00) | bug (1.00) | bug (1.00) | bug (1.00) | bug (0.99) | bug (1.00) | `--add-noqa` deletes trailing content |
| #26524 | question | bug (0.90) | bug (0.98) | bug (0.82) | bug (0.88) | bug (0.92) | bug (0.96) | bug (0.84) | bug (0.94) | bug (0.94) | bug (0.99) | bug (0.84) | bug (0.97) | bug (0.99) | bug (0.97) | bug (0.97) | bug (0.99) | bug (0.93) | bug (0.97) | bug (0.96) | bug (0.86) | bug (0.99) | bug (1.00) | bug (1.00) | bug (0.60) | bug (0.42) | question (0.84) | bug (0.99) | bug (0.97) | bug (1.00) | bug (1.00) | bug (0.99) | bug (1.00) | Ruff check with --fix removes applicable noqa TRY400 |
