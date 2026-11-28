# Research report

## Question

Does chain-of-thought prompting improve the accuracy of large language models on multi-step arithmetic reasoning benchmarks?

## Approved plan

- Version: 1
- Content hash: cf25c04b6af81002ffee8386b37c15374c0608d4147326839a977a85ac1eb789
- Critic review: accepted.

## How to read this report

Source tiers and claim grades used in this run:

- **T1.** Peer-reviewed research only. It can support a finding when it is credible and independent.
- **T2.** Institutional research with a disclosed methodology. Working papers and preprints without peer review are capped at T2. It can support a finding when it is credible and independent.
- **T3.** Practitioner cases and reporting. Corroborative only, and never load-bearing on its own.
- **High.** At least three independent T1 or T2 sources converge, with no credible contradiction. A High claim can carry a finding.
- **Medium.** Two independent load-bearing sources, or three with a bounded contradiction. Shown only with a flag.
- **Low.** A single source, a conceptual claim, or a contested claim. Shown only with a flag.
- **Low-Med.** Reaches the Medium count only through forecast or secondary sources. Never relied on for a finding.

Graded under policy schema version 1. Full definitions: docs/design.md (Source tiering and claim grading) and docs/runbook.md.

## Findings

### Chain-of-thought prompting yields higher accuracy than standard prompting for large language models on multi-step arithmetic reasoning benchmarks.

Claim id: `claim-root-d1-p1-0`

- Grade: High
- Contested: no
- Flagged: no

Chain-of-thought prompting yields higher accuracy than standard prompting for large language models on multi-step arithmetic reasoning benchmarks, with experiments on several models reporting improved performance on arithmetic reasoning tasks.

Citations:

- id-0024 (T2, Abstract) — Wei et al., 2022, "Chain-Of-Thought Prompting Elicits Reasoning in Large Language Models", [doi:10.52202/068431-1800](https://doi.org/10.52202/068431-1800): "Experiments on three large language models show that chain of thought prompting improves performance on a range of arithmetic, commonsense, and symbolic reasoning tasks."
- id-0066 (T2, Abstract, first sentence) — Wang et al., 2023, "Towards Understanding Chain-of-Thought Prompting", [doi:10.18653/v1/2023.acl-long.153](https://doi.org/10.18653/v1/2023.acl-long.153): "Chain-of-Thought (CoT) prompting can dramatically improve the multi-step reasoning abilities of large language models (LLMs)."


- Grade: High
- Contested: no
- Flagged: no

Zero-shot chain-of-thought prompting, using a single prompt template, is reported to significantly outperform standard zero-shot performance on arithmetic benchmarks including MultiArith, GSM8K, AQUA-RAT and SVAMP, and prompt design of this kind is described as critical to reasoning performance.

Citations:

- id-0019 (T2, Abstract) — Kojima et al., 2022, "Large Language Models Are Zero-Shot Reasoners", [doi:10.52202/068431-1613](https://doi.org/10.52202/068431-1613): "Experimental results demonstrate that our Zero-shot-CoT, using the same single prompt template, significantly outperforms zero-shot LLM performances on diverse benchmark reasoning tasks including arithmetics (MultiArith, GSM8K, AQUA-RAT, SVAMP)"
- id-0022 (T3, Abstract, first sentence) — Yuan et al., 2024, "Instance-adaptive Zero-shot Chain-of-Thought Prompting", [doi:10.52202/079017-3986](https://doi.org/10.52202/079017-3986): "Zero-shot Chain-of-Thought (CoT) prompting emerges as a simple and effective strategy for enhancing the performance of large language models (LLMs) in real-world reasoning tasks."
- id-0015 (T3, Abstract, first sentence) — Zheng et al., 2023, "Progressive-Hint Prompting Improves Reasoning in Large Language Models", [doi:10.48550/arxiv.2304.09797](https://doi.org/10.48550/arxiv.2304.09797), [link](http://arxiv.org/abs/2304.09797): "The performance of Large Language Models (LLMs) in reasoning tasks depends heavily on prompt design, with Chain-of-Thought (CoT) and self-consistency being critical methods that enhance this ability."


- Grade: High
- Contested: no
- Flagged: no

The benefits of chain-of-thought prompting are concentrated on tasks involving maths or logic, where generating intermediate steps improves accuracy on arithmetic reasoning, with much smaller gains on other types of task.

Citations:

- id-0044 (T2, Abstract) — Sprague et al., 2025, "To CoT or not to CoT? Chain-of-thought helps mainly on math and symbolic reasoning", [doi:10.48550/arxiv.2409.12183](https://doi.org/10.48550/arxiv.2409.12183), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/ead542f13a38179d1b55b88610f959a1-Abstract-Conference.html): "Our results show that CoT gives strong performance benefits primarily on tasks involving math or logic, with much smaller gains on other types of tasks."
- id-0045 (T3, Abstract, first sentence) — Li et al., 2024, "Chain of Thought Empowers Transformers to Solve Inherently Serial Problems", [doi:10.48550/arxiv.2402.12875](https://doi.org/10.48550/arxiv.2402.12875), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/3309b4112c9f04a993f2bbdd0274bba1-Abstract-Conference.html): "Instructing the model to generate a sequence of intermediate steps, a.k.a., a chain of thought (CoT), is a highly effective method to improve the accuracy of large language models (LLMs) on arithmetics and symbolic reasoning tasks."
- id-0063 (T3, Abstract, sentence 1) — Xue et al., 2023, "RCOT", [doi:10.48550/arxiv.2305.11499](https://doi.org/10.48550/arxiv.2305.11499), [link](http://arxiv.org/abs/2305.11499): "Large language Models (LLMs) have achieved promising performance on arithmetic reasoning tasks by incorporating step-by-step chain-of-thought (CoT) prompting."
- id-0065 (T3, Abstract, sentence 1) — Xiang et al., 2024, "BadChain", [doi:10.48550/arxiv.2401.12242](https://doi.org/10.48550/arxiv.2401.12242), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/791d3337291b2c574545aeecfa75484c-Abstract-Conference.html): "Large language models (LLMs) are shown to benefit from chain-of-thought (COT) prompting, particularly when tackling tasks that require systematic reasoning processes."
- id-0021 (T3, Abstract, sentence 2) — Wang et al., 2023, "Plan-and-Solve Prompting", [doi:10.18653/v1/2023.acl-long.147](https://doi.org/10.18653/v1/2023.acl-long.147): "To tackle multi-step reasoning tasks, Few-shot chain-of-thought (CoT) prompting includes a few manually crafted step-by-step reasoning demonstrations which enable LLMs to explicitly generate reasoning steps and improve their reasoning task accuracy."


- Grade: High
- Contested: no
- Flagged: no

Across the literature, chain-of-thought prompting is characterised as substantially improving the multi-step reasoning abilities of large language models by eliciting explicit reasoning paths, although these methods often involve manually intensive prompt engineering and the reasons they work remain an open question.

Citations:

- id-0066 (T2, Abstract, first sentence) — Wang et al., 2023, "Towards Understanding Chain-of-Thought Prompting", [doi:10.18653/v1/2023.acl-long.153](https://doi.org/10.18653/v1/2023.acl-long.153): "Chain-of-Thought (CoT) prompting can dramatically improve the multi-step reasoning abilities of large language models (LLMs)."
- id-0014 (T3, Abstract, sentence 1) — Magister et al., 2022, "Teaching Small Language Models to Reason", [doi:10.48550/arxiv.2212.08410](https://doi.org/10.48550/arxiv.2212.08410), [link](http://arxiv.org/abs/2212.08410): "Chain of thought prompting successfully improves the reasoning capabilities of large language models, achieving state of the art results on a range of datasets."
- id-0016 (T3, Abstract) — Diao et al., 2024, "Active Prompting with Chain-of-Thought for Large Language Models", [doi:10.18653/v1/2024.acl-long.73](https://doi.org/10.18653/v1/2024.acl-long.73): "an effective approach for complex question-and-answering tasks is example-based prompting with chain-of-thought (CoT) reasoning, which significantly improves the performance of LLMs."
- id-0049 (T3, Abstract, sentence 1) — Qin et al., 2023, "Cross-lingual Prompting", [doi:10.18653/v1/2023.emnlp-main.163](https://doi.org/10.18653/v1/2023.emnlp-main.163): "Chain-of-thought (CoT) is capable of eliciting models to explicitly generate reasoning paths, thus promoting reasoning accuracy and attracting increasing attention."
- id-0051 (T3, Abstract, first sentence) — Kang et al., 2024, "On the Empirical Complexity of Reasoning and Planning in LLMs", [doi:10.18653/v1/2024.findings-emnlp.164](https://doi.org/10.18653/v1/2024.findings-emnlp.164): "Chain-of-thought (CoT), tree-of-thought (ToT), and related techniques work surprisingly well in practice for some complex reasoning tasks with Large Language Models (LLMs), but why?"
- id-0058 (T3, Abstract, sentence 2) — Wang et al., 2024, "Chain-of-Thought Reasoning Without Prompting", [doi:10.52202/079017-2123](https://doi.org/10.52202/079017-2123): "These methods, while effective, often involve manually intensive prompt engineering."

## Flagged claims

None.

## Contested claims and decisions

None.

## Decisions

- Approved by the researcher (Nov 28 2026, 10:33 AM CT): Approve E2, E3 and E4 with 2 rounds and $1.50 each; replan E7 with the suggested scope and approve it with 2 rounds and $1.50 if the direct claim is separate

## Limitations

- All evidence is drawn from abstracts, so the draft does not report effect sizes, model scales, or benchmark-specific accuracy figures.
- Most records are T3 sources that restate the benefit of chain-of-thought prompting as background rather than reporting new experiments; the finding rests chiefly on the T2 records.
- Gains appear concentrated on maths and logic tasks and may depend on manually engineered prompts, so they may not generalise to all reasoning tasks or prompt designs.

## Sources excluded or de-prioritised

- 0344a7c9060149fd9b6307910b8dd9f8 | "Complexity-Based Prompting for Multi-Step Reasoning" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2210.00720](https://doi.org/10.48550/arxiv.2210.00720), [link](https://openreview.net/forum?id=yf1icZHC-l9)
- 1bf5bd7cc7f4497da498353ce6d8dbb0 | "Self-Consistency Improves Chain of Thought Reasoning in Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2203.11171](https://doi.org/10.48550/arxiv.2203.11171), [link](https://openreview.net/forum?id=1PL1NIMMrw)
- 1f52987e69f84cd9bff16efcb9461543 | "Autonomous Prompt Engineering in Large Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2407.11000](https://doi.org/10.48550/arxiv.2407.11000), [link](http://arxiv.org/abs/2407.11000)
- 25c2f37da9c5490a8ce055361b9f18b6 | "Prompt Space Optimizing Few-shot Reasoning Success with Large Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.18653/v1/2024.findings-naacl.119](https://doi.org/10.18653/v1/2024.findings-naacl.119)
- 274608b27282430ea6075808191f7a06 | "Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models" | excluded | DUPLICATE (same_doi:9adb7fa755bb47cda26eab162f736c3e) | [doi:10.18653/v1/2023.acl-long.147](https://doi.org/10.18653/v1/2023.acl-long.147)
- 2838dd3447764a07a30f9a674ab74f62 | "SelfCheck: Using LLMs to Zero-Shot Check Their Own Step-by-Step Reasoning" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2308.00436](https://doi.org/10.48550/arxiv.2308.00436), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/fa1edbc195336e29893cdae0939e495f-Abstract-Conference.html)
- 28c84f6ec4ec42e5ba2fe4b662d4f8e1 | "ChatCoT: Tool-Augmented Chain-of-Thought Reasoning on Chat-based Large Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.18653/v1/2023.findings-emnlp.985](https://doi.org/10.18653/v1/2023.findings-emnlp.985)
- 2de8707f84714a66a1d13eff4c2654a2 | "Aligning Large and Small Language Models via Chain-of-Thought Reasoning" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.18653/v1/2024.eacl-long.109](https://doi.org/10.18653/v1/2024.eacl-long.109)
- 2eb8635449e14e00a3acdb068a6f6390 | "Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models" | excluded | DUPLICATE (same_doi:9adb7fa755bb47cda26eab162f736c3e) | [doi:10.18653/v1/2023.acl-long.147](https://doi.org/10.18653/v1/2023.acl-long.147)
- 3f613779e9a44d21b92a803733d405ee | "Beyond Chain-of-Thought, Effective Graph-of-Thought Reasoning in Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2305.16582](https://doi.org/10.48550/arxiv.2305.16582), [link](http://arxiv.org/abs/2305.16582)
- 44d6d3b9fd5648b18607dc5ab199d5dd | "Moderating New Waves of Online Hate with Chain-of-Thought Reasoning in Large Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.1109/sp54263.2024.00181](https://doi.org/10.1109/sp54263.2024.00181)
- 47172d3ec7ea41a59aff930f58de16f9 | "Large Language Models Are Zero-Shot Reasoners" | excluded | DUPLICATE (same_doi:77231b1a497a4ce5ba24d8749b31d5fa) | [doi:10.52202/068431-1613](https://doi.org/10.52202/068431-1613)
- 48482635bcb149479fd3f18796d90b98 | "Teaching Arithmetic to Small Transformers" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2307.03381](https://doi.org/10.48550/arxiv.2307.03381), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/6bf82fdcbd92b6a7793b3894422d2437-Abstract-Conference.html)
- 4a20b63e9cbd4625865dbb456055eac8 | "Chain-of-Thought Reasoning In The Wild Is Not Always Faithful" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2503.08679](https://doi.org/10.48550/arxiv.2503.08679), [link](https://proceedings.mlr.press/v306/arcuschin26b.html)
- 4e51e597d61c4bb3934b7ce94d7cc448 | "Metacognitive Prompting Improves Understanding in Large Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.18653/v1/2024.naacl-long.106](https://doi.org/10.18653/v1/2024.naacl-long.106)
- 5877754470d94f60a160622d12ffbf4a | "Mutual Reasoning Makes Smaller LLMs Stronger Problem-Solvers" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2408.06195](https://doi.org/10.48550/arxiv.2408.06195), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/35514d533cdc278a7780daf0dbe7d0b7-Abstract-Conference.html)
- 631555caa8df4ab1a19498c8971402a8 | "Automatic Model Selection with Large Language Models for Reasoning" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.18653/v1/2023.findings-emnlp.55](https://doi.org/10.18653/v1/2023.findings-emnlp.55)
- 63ab2ef9392d409ebbc52f73f1cc2b58 | "Progressive-Hint Prompting Improves Reasoning in Large Language Models" | excluded | DUPLICATE (same_doi:4815652aea1642f68da088d9e93bdb8f) | [doi:10.48550/arxiv.2304.09797](https://doi.org/10.48550/arxiv.2304.09797), [link](http://arxiv.org/abs/2304.09797)
- 64efaf1ac43a444cb76d0085d228d0a8 | "SELF-DISCOVER: Large Language Models Self-Compose Reasoning Structures" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.52202/079017-4004](https://doi.org/10.52202/079017-4004)
- 694198a700484509b795e104166f4941 | "Chain of Thought Empowers Transformers to Solve Inherently Serial Problems" | excluded | DUPLICATE (same_doi:18546ae21ee849ec83603d1c7c7c9c10) | [doi:10.48550/arxiv.2402.12875](https://doi.org/10.48550/arxiv.2402.12875), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/3309b4112c9f04a993f2bbdd0274bba1-Abstract-Conference.html)
- 6d90c0d2a5c4436c9df26dc101fd4977 | "MR-GSM8K: A Meta-Reasoning Benchmark for Large Language Model Evaluation" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2312.17080](https://doi.org/10.48550/arxiv.2312.17080), [link](http://arxiv.org/abs/2312.17080)
- 8e22add530794274bcd59de42f45d530 | "Chain-Of-Thought Prompting Elicits Reasoning in Large Language Models" | excluded | DUPLICATE (same_doi:f630bcdaee7c49099eef4d8f17b57a3f) | [doi:10.52202/068431-1800](https://doi.org/10.52202/068431-1800)
- 9482189f910b437496e1d9ed71b86d57 | "Large Language Models Are Zero-Shot Reasoners" | excluded | DUPLICATE (same_doi:77231b1a497a4ce5ba24d8749b31d5fa) | [doi:10.52202/068431-1613](https://doi.org/10.52202/068431-1613)
- 96eca7afff814e1385fd214d3a2612c7 | "Automatic Chain of Thought Prompting in Large Language Models" | excluded | DUPLICATE (same_doi:98e99ed8ebc04ec7a7075c4c34dfa86c) | [doi:10.48550/arxiv.2210.03493](https://doi.org/10.48550/arxiv.2210.03493), [link](https://openreview.net/forum?id=5NTt8GFjUHkr)
- 98c8cbdef67d42d597b496f0724f6894 | "Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.52202/075280-3275](https://doi.org/10.52202/075280-3275)
- 98e99ed8ebc04ec7a7075c4c34dfa86c | "Automatic Chain of Thought Prompting in Large Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2210.03493](https://doi.org/10.48550/arxiv.2210.03493), [link](https://openreview.net/forum?id=5NTt8GFjUHkr)
- 9a452d4d40e04827a9165c71b64c7d9c | "Specializing Smaller Language Models towards Multi-Step Reasoning" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2301.12726](https://doi.org/10.48550/arxiv.2301.12726), [link](https://proceedings.mlr.press/v202/fu23d.html)
- a213be88c22d42f4aea881d5c6d50d8d | "Applying large language models and chain-of-thought for automatic scoring" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.1016/j.caeai.2024.100213](https://doi.org/10.1016/j.caeai.2024.100213)
- a665e3635fdf4d9b8dc55089943f0edc | "Chain-Of-Thought Prompting Elicits Reasoning in Large Language Models" | excluded | DUPLICATE (same_doi:f630bcdaee7c49099eef4d8f17b57a3f) | [doi:10.52202/068431-1800](https://doi.org/10.52202/068431-1800)
- a8bdcdbe55c34c7c8727600d2d38a309 | "Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models" | excluded | DUPLICATE (same_doi:9adb7fa755bb47cda26eab162f736c3e) | [doi:10.18653/v1/2023.acl-long.147](https://doi.org/10.18653/v1/2023.acl-long.147)
- a953a9e261d540f984aea59c0364cc4d | "Measuring Chain of Thought Faithfulness by Unlearning Reasoning Steps" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.18653/v1/2025.emnlp-main.504](https://doi.org/10.18653/v1/2025.emnlp-main.504)
- ae8791664a25474dbd511e44a860fded | "Language Models are Multilingual Chain-of-Thought Reasoners" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2210.03057](https://doi.org/10.48550/arxiv.2210.03057), [link](https://openreview.net/forum?id=fR3wGCk-IXp)
- afd7c1dc3f524583a037872e0bce1a67 | "Large Language Models Are Zero-Shot Reasoners" | excluded | DUPLICATE (same_doi:77231b1a497a4ce5ba24d8749b31d5fa) | [doi:10.52202/068431-1613](https://doi.org/10.52202/068431-1613)
- bff04c99c96645a49f7c72f46ca42f4f | "Self-Consistency Improves Chain of Thought Reasoning in Language Models" | excluded | DUPLICATE (same_doi:1bf5bd7cc7f4497da498353ce6d8dbb0) | [doi:10.48550/arxiv.2203.11171](https://doi.org/10.48550/arxiv.2203.11171), [link](https://openreview.net/forum?id=1PL1NIMMrw)
- ca4837200c624158a46bd5d311aac58b | "Self-Training Elicits Concise Reasoning in Large Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.18653/v1/2025.findings-acl.1289](https://doi.org/10.18653/v1/2025.findings-acl.1289)
- d86a4326c20545b78d1ffac498e1be90 | "Teaching Small Language Models to Reason" | excluded | DUPLICATE (same_title:3de48051b11848148edc405266eee44e) | [doi:10.18653/v1/2023.acl-short.151](https://doi.org/10.18653/v1/2023.acl-short.151)
- e12c911610514ed4bb81c2b9b1253c8c | "Chain-of-Thought Prompting of Large Language Models for Discovering and Fixing Software Vulnerabilities" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2402.17230](https://doi.org/10.48550/arxiv.2402.17230), [link](http://arxiv.org/abs/2402.17230)
- e3c43b655f994284b282a7492aee247a | "Active Prompting with Chain-of-Thought for Large Language Models" | excluded | DUPLICATE (same_doi:537c1ed6ae274fdc8e046ce833d856da) | [doi:10.18653/v1/2024.acl-long.73](https://doi.org/10.18653/v1/2024.acl-long.73)
- e55cfb2bac31400b80503e3499d1c46f | "Enhancing Zero-Shot Chain-of-Thought Reasoning in Large Language Models through Logic" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.63317/2yywa664nb4b](https://doi.org/10.63317/2yywa664nb4b)
- e675d5339a12434cb610b8b8f5527d42 | "Progressive-Hint Prompting Improves Reasoning in Large Language Models" | excluded | DUPLICATE (same_doi:4815652aea1642f68da088d9e93bdb8f) | [doi:10.48550/arxiv.2304.09797](https://doi.org/10.48550/arxiv.2304.09797), [link](http://arxiv.org/abs/2304.09797)
- eea944830d8849d992ebd03f935490e8 | "Language Models Are Greedy Reasoners: A Systematic Formal Analysis of Chain-of-Thought" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2210.01240](https://doi.org/10.48550/arxiv.2210.01240), [link](https://openreview.net/forum?id=qFVVBzXxR2V)
- efcfade7c0bc4c099cb08eb59cebc62d | "Automatic Chain of Thought Prompting in Large Language Models" | excluded | DUPLICATE (same_doi:98e99ed8ebc04ec7a7075c4c34dfa86c) | [doi:10.48550/arxiv.2210.03493](https://doi.org/10.48550/arxiv.2210.03493), [link](https://openreview.net/forum?id=5NTt8GFjUHkr)
- f6d77ac5ee9e445d912a7901aa306f1e | "Progressive-Hint Prompting Improves Reasoning in Large Language Models" | excluded | DUPLICATE (same_doi:4815652aea1642f68da088d9e93bdb8f) | [doi:10.48550/arxiv.2304.09797](https://doi.org/10.48550/arxiv.2304.09797), [link](http://arxiv.org/abs/2304.09797)
- f9b455a6079343a0b070c6dd559b23ad | "BadChain: Backdoor Chain-of-Thought Prompting for Large Language Models" | excluded | DUPLICATE (same_doi:afabc698a33642759e66500b3cc7c792) | [doi:10.48550/arxiv.2401.12242](https://doi.org/10.48550/arxiv.2401.12242), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/791d3337291b2c574545aeecfa75484c-Abstract-Conference.html)
- fd065f2d85bc4110af954a10f3d7ba89 | "PAL: Program-aided Language Models" | admitted | NO_STANCE (neutral_on_every_plan_claim) | [doi:10.48550/arxiv.2211.10435](https://doi.org/10.48550/arxiv.2211.10435), [link](https://proceedings.mlr.press/v202/gao23f.html)

Retrieved: 60. Cited: 15. Excluded or de-prioritised: 45. Unaccounted: 0.

## Reproducibility

- Run id: 38aabea47e47c2c4
- Policy schema version: 1
- LLM mode: live
- Researcher model: claude-opus-5-5 (anthropic)
- Extractor-Evaluator model: claude-sonnet-5-5 (anthropic)
- Critic model: grok-4.7 (xai)
- Synthesizer model: claude-opus-5-5 (anthropic)

## References

Unique cited sources (15), corresponding to 15 evidence records. Each entry lists authors, year, title, venue, tier, DOI, link, and the evidence IDs that cite it. Each source is listed once.

1. Lucie Charlotte Magister; Mallinson, Jonathan; Jakub Adamek; Eric Malmi; Aliaksei Severyn (2022). *Teaching Small Language Models to Reason*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2212.08410](https://doi.org/10.48550/arxiv.2212.08410). Link: <http://arxiv.org/abs/2212.08410>. Evidence IDs: id-0014.

2. Takeshi Kojima; Shixiang Gu; Machel Reid; Yutaka Matsuo; Yusuke Iwasawa (2022). *Large Language Models Are Zero-Shot Reasoners*. neural information processing systems. Tier: T2. DOI: [10.52202/068431-1613](https://doi.org/10.52202/068431-1613). Link: <https://doi.org/10.52202/068431-1613>. Evidence IDs: id-0019.

3. Jason Wei; Xuezhi Wang; Dale Schuurmans; Maarten Bosma; Brian Ichter; Fei Xia; Ed Chi; Quoc Viet Le; Denny Zhou (2022). *Chain-Of-Thought Prompting Elicits Reasoning in Large Language Models*. neural information processing systems. Tier: T2. DOI: [10.52202/068431-1800](https://doi.org/10.52202/068431-1800). Link: <https://doi.org/10.52202/068431-1800>. Evidence IDs: id-0024.

4. Chuanyang Zheng; Zhengying Liu; Enze Xie; Zhenguo Li; Yu Li (2023). *Progressive-Hint Prompting Improves Reasoning in Large Language Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2304.09797](https://doi.org/10.48550/arxiv.2304.09797). Link: <http://arxiv.org/abs/2304.09797>. Evidence IDs: id-0015.

5. Lei Wang; Wanyu Xu; Yihuai Lan; Zhiqiang Hu; Yunshi Lan; Roy Ka-Wei Lee; Ee‐Peng Lim (2023). *Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models*. Proceedings of the conference - Association for Computational Linguistics. Meeting. Tier: T3. DOI: [10.18653/v1/2023.acl-long.147](https://doi.org/10.18653/v1/2023.acl-long.147). Link: <https://doi.org/10.18653/v1/2023.acl-long.147>. Evidence IDs: id-0021.

6. Libo Qin; Qiguang Chen; Fuxuan Wei; Shijue Huang; Wanxiang Che (2023). *Cross-lingual Prompting: Improving Zero-shot Chain-of-Thought Reasoning across Languages*. Conference on Empirical Methods in Natural Language Processing (EMNLP). Tier: T3. DOI: [10.18653/v1/2023.emnlp-main.163](https://doi.org/10.18653/v1/2023.emnlp-main.163). Link: <https://doi.org/10.18653/v1/2023.emnlp-main.163>. Evidence IDs: id-0049.

7. Tianci Xue; Ziqi Wang; Zhenhailong Wang; Chi Han; Pengfei Yu; Heng Ji (2023). *RCOT: Detecting and Rectifying Factual Inconsistency in Reasoning by Reversing Chain-of-Thought*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2305.11499](https://doi.org/10.48550/arxiv.2305.11499). Link: <http://arxiv.org/abs/2305.11499>. Evidence IDs: id-0063.

8. Boshi Wang; Sewon Min; Xiang Bo Deng; Jiaming Shen; You Wu; Luke Zettlemoyer; Huan Sun (2023). *Towards Understanding Chain-of-Thought Prompting: An Empirical Study of What Matters*. Proceedings of the conference - Association for Computational Linguistics. Meeting. Tier: T2. DOI: [10.18653/v1/2023.acl-long.153](https://doi.org/10.18653/v1/2023.acl-long.153). Link: <https://doi.org/10.18653/v1/2023.acl-long.153>. Evidence IDs: id-0066.

9. Shizhe Diao; Pengcheng Wang; Yong Lin; Rui Pan; Xiang Liu; Tong Zhang (2024). *Active Prompting with Chain-of-Thought for Large Language Models*. Proceedings of the conference - Association for Computational Linguistics. Meeting. Tier: T3. DOI: [10.18653/v1/2024.acl-long.73](https://doi.org/10.18653/v1/2024.acl-long.73). Link: <https://doi.org/10.18653/v1/2024.acl-long.73>. Evidence IDs: id-0016.

10. Xiaosong Yuan; Chen‐Yang Shen; Shaotian Yan; Xiaofeng Zhang; Liang Xie; Wenxiao Wang; Renchu Guan; Ying Wang; Jieping Ye (2024). *Instance-adaptive Zero-shot Chain-of-Thought Prompting*. neural information processing systems. Tier: T3. DOI: [10.52202/079017-3986](https://doi.org/10.52202/079017-3986). Link: <https://doi.org/10.52202/079017-3986>. Evidence IDs: id-0022.

11. Zhiyuan Li; Hong Liu; Denny Zhou; Tengyu Ma (2024). *Chain of Thought Empowers Transformers to Solve Inherently Serial Problems*. International Conference on Learning Representations. Tier: T3. DOI: [10.48550/arxiv.2402.12875](https://doi.org/10.48550/arxiv.2402.12875). Link: <https://proceedings.iclr.cc/paper_files/paper/2024/hash/3309b4112c9f04a993f2bbdd0274bba1-Abstract-Conference.html>. Evidence IDs: id-0045.

12. Liwei Kang; Zirui Zhao; David Hsu; Wee Sun Lee (2024). *On the Empirical Complexity of Reasoning and Planning in LLMs*. Findings of the Association for Computational Linguistics: EMNLP (Findings of EMNLP). Tier: T3. DOI: [10.18653/v1/2024.findings-emnlp.164](https://doi.org/10.18653/v1/2024.findings-emnlp.164). Link: <http://dx.doi.org/10.18653/v1/2024.findings-emnlp.164>. Evidence IDs: id-0051.

13. Xuezhi Wang; Denny Zhou (2024). *Chain-of-Thought Reasoning Without Prompting*. neural information processing systems. Tier: T3. DOI: [10.52202/079017-2123](https://doi.org/10.52202/079017-2123). Link: <https://doi.org/10.52202/079017-2123>. Evidence IDs: id-0058.

14. Zhen James Xiang; Fengqing Jiang; Zidi Xiong; Bhaskar Ramasubramanian; Radha Poovendran; Bo Li (2024). *BadChain: Backdoor Chain-of-Thought Prompting for Large Language Models*. International Conference on Learning Representations. Tier: T3. DOI: [10.48550/arxiv.2401.12242](https://doi.org/10.48550/arxiv.2401.12242). Link: <https://proceedings.iclr.cc/paper_files/paper/2024/hash/791d3337291b2c574545aeecfa75484c-Abstract-Conference.html>. Evidence IDs: id-0065.

15. Zayne Sprague; Fangcong Yin; Juan Diego Rodríguez; Dongwei Jiang; Manya Wadhwa; Prasann Singhal; Zhao, Xinyu; Ye, Xi; Kyle Mahowald; Greg Durrett (2025). *To CoT or not to CoT? Chain-of-thought helps mainly on math and symbolic reasoning*. International Conference on Learning Representations. Tier: T2. DOI: [10.48550/arxiv.2409.12183](https://doi.org/10.48550/arxiv.2409.12183). Link: <https://proceedings.iclr.cc/paper_files/paper/2025/hash/ead542f13a38179d1b55b88610f959a1-Abstract-Conference.html>. Evidence IDs: id-0044.
