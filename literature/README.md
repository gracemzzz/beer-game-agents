# Literature: making LLM agents behave like human participants

Published and preprint work on getting language-model agents to reproduce human behaviour in experiments such as the Beer Game. Unless a note says otherwise, the summaries come from each paper's abstract or publisher page, not the full text. Most entries are arXiv preprints and have not been peer reviewed.

Last checked: 2026-12-20.

## Beer Game with LLM agents

| Paper | What it does | Relevance here |
|---|---|---|
| Jiang et al. (2026), *Dynamics of Cognitive Heterogeneity…*, [arXiv 2604.17220](https://arxiv.org/abs/2604.17220) | Gives agents in different supply-chain tiers different levels of reasoning sophistication (DeepSeek and GPT agents). Agents order myopically and in their own interest; information sharing reduces this. | Varies reasoning across agents instead of making all agents alike. The abstract reports no human comparison. |
| Evans & Martin (2026), *Laal…*, [arXiv 2612.06607](https://arxiv.org/abs/2612.06607) | Couples Beer Game agents to a system-dynamics model. Agents reproduce the bullwhip effect. Telling agents the textbook theory made the bullwhip worse, and agents that wrote about bullwhip risk still produced it. | Close to the education-video manipulation. No human comparison. |
| Long, Simchi-Levi et al. (2026), *Reliability and Effectiveness of Autonomous AI Agents in Supply Chain Management*, [arXiv 2605.17036](https://arxiv.org/abs/2605.17036) | Compares agents with human teams; the best configuration has up to 80% lower cost. | The opposite goal: agents that beat humans rather than mimic them. |

## Behavioural operations more broadly

| Paper | What it does | Relevance here |
|---|---|---|
| Zhang, Zhang & Zhao (2025), *Predicting Effects, Missing Distributions*, [arXiv 2510.03310](https://arxiv.org/abs/2510.03310) | Replicates nine published behavioural-operations experiments with LLMs against the original human data. LLMs often reproduce the direction of effects, but their response distributions differ, mainly in spread. Chain-of-thought prompting and sampling settings reduce the gap. | The closest method paper. Matches the near-uniform pipeline underweighting in the persona runs (205–207 of 208 agents). |
| Liu, Chen & Zhong (2025), *Large Language Newsvendor*, [arXiv 2512.12552](https://arxiv.org/abs/2512.12552) | GPT-4, GPT-4o and LLaMA reproduce the newsvendor ordering bias and exaggerate demand chasing; GPT-4 was the most irrational, attributed to "overthinking". | Shows LLM biases can be larger than human ones, not only smaller. |
| Chen, Kirshner, Ovchinnikov, Andiappan & Jenkin (2025), *A Manager and an AI Walk into a Bar: Does ChatGPT Make Biased Decisions Like We Do?*, Manufacturing & Service Operations Management 27(2):354–368, [doi:10.1287/msom.2023.0279](https://doi.org/10.1287/msom.2023.0279) | GPT-3.5 and GPT-4 on 18 bias tests, in standard and operations-management framings. GPT showed the human bias in almost half of them. It was less biased on problems with clear mathematical structure and more human-like on ambiguous ones. Newer models were more accurate but sometimes showed stronger judgement biases. | Peer-reviewed benchmark for "does the model share the human bias". |
| Zhao et al. (2025), *AIM-Bench*, [arXiv 2508.11416](https://arxiv.org/pdf/2508.11416) | Benchmark of inventory-decision biases in LLMs, including the bullwhip effect. | Bias measures to compare against. |

## General methods for human-like agents

| Paper | What it does | Relevance here |
|---|---|---|
| Binz et al. (2025), *Centaur*, Nature, [PubMed 40604288](https://pubmed.ncbi.nlm.nih.gov/40604288/), preprint [arXiv 2410.20268](https://arxiv.org/abs/2410.20268) | A language model fine-tuned on trial-by-trial choices of over 60,000 people in 160 experiments. Predicts held-out participants better than task-specific cognitive models. | The "change the model" route: fine-tune on human choice data. |
| Park et al. (2024), *Generative Agent Simulations of 1,000 People*, [arXiv 2411.10109](https://arxiv.org/abs/2411.10109) | Agents built from two-hour interviews with 1,052 real people. They reproduce those people's General Social Survey answers 85% as accurately as the people reproduce their own answers two weeks later. Interview-based agents show smaller accuracy gaps across racial and ideological groups than agents given only demographics. | The "digital twin" route: condition each agent on one real person's data. A newer arXiv version (v3) exists and was not checked. |
| Fine-tuning on small human samples, [arXiv 2510.25743](https://arxiv.org/abs/2510.25743) | Fine-tuning on a small human sample improves the spread and alignment of simulated economic choices. | Possible fix for the dispersion problem. |
| LLM–human strategic behaviour, [arXiv 2605.26437](https://arxiv.org/pdf/2605.26437) | In a simple strategic game, prompting, retrieval and shallow fine-tuning all failed to generalise. | A caution against expecting easy fixes. |
| *Can LLMs Replace Economic Choice Prediction Labs?*, [JAIR](https://www.jair.org/index.php/jair/article/download/21102/27341) | Asks whether LLM-generated data can stand in for human choice-prediction experiments. | Background on substituting simulated for human data. |

## Gap

No paper found here estimates Croson & Donohue's (2006) supply-line and inventory weights (α_N, α_I) for LLM agents and checks them against human Beer Game data while varying personas and conditions. Experiments 02–06 plus the planned human study ([human_study/](../human_study/README.md)) would make that comparison.

## Four directions for more human-like agents

1. **Change the persona.** Seeded traits, as in experiments 02–06.
2. **Impose real constraints.** Limit reasoning or memory instead of describing a time limit.
3. **Calibrate to human data.** Compare whole distributions, not only means.
4. **Change the model or condition on real people.** Fine-tuning (Centaur) or digital twins (Park et al.). A digital twin needs data from the same person it copies, for example a pre-game survey, and consent to that use must be in the IRB protocol.
