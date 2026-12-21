# Data attribution

`tasks/*/data.jsonl` (and the images they point to) are seeded, stratified samples of the sources below.

| Task | Source | License | Sample |
|---|---|---|---|
| massive-ja-intent | [MASSIVE 1.1](https://github.com/alexa/massive), ja-JP, Amazon | CC BY 4.0 | test split, up to 5 per intent (288) |
| jnli-support | JNLI v1.3 from [JGLUE](https://github.com/yahoojapan/JGLUE) (Kurihara, Kawahara and Shibata, LREC 2022), Yahoo Japan; its sentences come from the [YJ Captions Dataset](https://github.com/yahoojapan/YJCaptions) (CC BY 4.0) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); this sample, with its fields renamed and its ids prefixed with `p` and nothing else changed, is under the same license | validation file, 100 pairs per label (300) |
| helpsteer2-helpfulness | [HelpSteer2](https://huggingface.co/datasets/nvidia/HelpSteer2) (revision 990b271), NVIDIA | CC BY 4.0 | validation split, prompt and response under 4,000 characters, 60 per helpfulness level (300); `ratings` from its disagreements file |
| when2call-next | [When2Call](https://huggingface.co/datasets/nvidia/When2Call) (revision 0582f77; Ross, Mahabaleshwarkar and Suhara, NAACL 2025), NVIDIA; its requests and tools come from [BFCL v2 Live](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) (Apache-2.0) | CC BY 4.0 | test multiple-choice file, rows with no tool left out, 100 requests per answer, no request twice; 18 rows two reviewers judged mislabelled (listed in `when2call-next/mislabelled.csv`) replaced by further draws (300); each row keeps its request, its tools and the kind of the right answer, not the four written replies |
| enrico-screen | [Enrico](https://github.com/luileito/enrico) design topics (Leiva, Hota and Oulasvirta, MobileHCI 2020) on [Rico](https://interactionmining.org/rico) screenshots | labels MIT ([notice](enrico-screen/LICENSE-enrico)), screenshots CC BY 4.0 | up to 12 screens per topic, minus the 10 its `issues.csv` flags for a faulty screenshot; 69 screens two reviewers judged mislabelled (listed in `enrico-screen/mislabelled.csv`) replaced by further draws (221); screenshots scaled to 540x960 and re-encoded as WebP |
| visa-defect | [VisA](https://github.com/amazon-science/spot-diff) (Visual Anomaly dataset; Zou et al., ECCV 2022), Amazon | CC BY 4.0 | test split of its 1cls setup, 10 defective and 10 good photos per item, 12 items (240); photos scaled to 768 px on the long side and re-encoded as WebP |
| gh-gemini-* | public issues and pull requests of [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli), fetched with the Skill's `github.py fetch` | written by their authors on GitHub; authors reduced to their role | see each task's `data.jsonl` |
| gh-ruff-* | public issues and pull requests of [astral-sh/ruff](https://github.com/astral-sh/ruff), fetched with the Skill's `github.py fetch` | written by their authors on GitHub; authors reduced to their role | see each task's `data.jsonl` |

Email addresses and one leaked API key quoted in these texts are replaced with `[email redacted]` and `AIzaSy-REDACTED`; nothing else is changed.

The repository's Apache-2.0 license covers its code, not these data samples, which keep their sources' terms.

