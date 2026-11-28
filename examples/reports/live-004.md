# Research report

## Question

What are the main risks of relying on large language models, and how can their outputs be evaluated?

## Approved plan

- Version: 3
- Content hash: 2932103ce8f76364e2d5638ca8261cc97c575fc2684b1e67cd76da18c2f31ae9
- Critic review: the researcher accepted this draft with flags. The Critic did not accept it.

## Findings

None.

## Flagged claims

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-0

- Grade: High
- Contested: no
- Flagged: no

People supported by AI-powered decision support tools frequently accept an AI suggestion even when it is wrong, and this automation bias extends to tasks assisted by large language models.

Citations:

- id-0034 (T2, Abstract, sentence 1) — Buçinca et al., 2021, “To Trust or to Think”, [doi:10.1145/3449287](https://doi.org/10.1145/3449287): "People supported by AI-powered decision support tools frequently overrely on the AI: they accept an AI's suggestion even when that suggestion is wrong."
- id-0038 (T2, Abstract) — Steyvers et al., 2025, “What large language models know and what people think they know”, [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "users tend to overestimate the accuracy of LLM responses when provided with default explanations. Moreover, longer explanations increased user confidence, even when the extra length did not improve answer accuracy."

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-0

- Grade: High
- Contested: no
- Flagged: no

Users overestimate the accuracy of language model responses when given default explanations, and longer explanations raise their confidence even when accuracy does not improve.

Citations:

- id-0038 (T2, Abstract) — Steyvers et al., 2025, “What large language models know and what people think they know”, [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "users tend to overestimate the accuracy of LLM responses when provided with default explanations. Moreover, longer explanations increased user confidence, even when the extra length did not improve answer accuracy."

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-0

- Grade: High
- Contested: no
- Flagged: no

When users over-rely on AI assistance, the performance of the human-AI team is bounded by the model's own capability, which makes incorrect acceptance a central risk.

Citations:

- id-0044 (T2, Abstract, sentence 2) — Cao et al., 2024, “Designing for Appropriate Reliance”, [doi:10.1145/3637318](https://doi.org/10.1145/3637318): "For instance, when users over-rely on AI assistance, their human-AI team performance is bounded by the model's capability."

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-1

- Grade: Low
- Contested: no
- Flagged: yes

Low-grade material, flagged for review, suggests that large language model confidence signals may often be poorly calibrated, with out-of-the-box calibration described as very poor and verbalised confidence reported to overestimate model confidence.

Citations:

- id-0152 (T2, Conclusion) — de Oliveira et al., 2025, “A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing”, [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058): "This study shows that out-of-the-box calibration of LLMs is very poor, but traditional post-hoc calibration techniques are useful to calibrate LLMs."
- id-0151 (T3, Abstract, RESULTS) — Savage et al., 2024, “Large language model uncertainty proxies”, [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254): "Verbalized confidence (CE) was found to consistently overestimate model confidence."

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-1

- Grade: Low
- Contested: no
- Flagged: yes

The same flagged material suggests that high accuracy may not guarantee reliable uncertainty estimation and that overconfidence may pose risks in critical decisions, although it does not directly establish whether instruction tuning or reinforcement learning from human feedback worsens calibration.

Citations:

- id-0150 (T3, Abstract, Discussion) — Boie et al., 2026, “Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering”, [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0): "Our results demonstrate that high accuracy does not guarantee reliable uncertainty estimation. We identified substantial heterogeneity across medical specialties, where pooled metrics masked a threefold ECE increase between best- and worst-performing domains."
- id-0267 (T3, Abstract, sentence 1) — Chhikara, 2025, “Mind the Confidence Gap”, [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl): "Large Language Models (LLMs) show remarkable proficiency in natural language tasks, yet their frequent overconfidence-misalignment between predicted confidence and true correctness-poses significant risks in critical decision-making applications."

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-2

- Grade: High
- Contested: no
- Flagged: no

Cognitive forcing significantly reduced overreliance compared with simple explainable AI approaches, though participants gave the least favourable subjective ratings to the designs that reduced overreliance the most.

Citations:

- id-0064 (T2, Abstract) — Buçinca et al., 2021, “To Trust or to Think”, [doi:10.1145/3449287](https://doi.org/10.1145/3449287): "The results demonstrate that cognitive forcing significantly reduced overreliance compared to the simple explainable AI approaches. However, there was a trade-off: people assigned the least favorable subjective ratings to the designs that reduced the overreliance the most."

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-2

- Grade: High
- Contested: no
- Flagged: no

Partial explanations reduced overreliance on incorrect AI suggestions relative to a baseline but less than full explanations, and adjusting explanations to reflect a model's internal confidence narrowed both the calibration gap and the discrimination gap.

Citations:

- id-0065 (T2, Abstract) — de Jong et al., 2025, “Cognitive Forcing for Better Decision-Making”, [doi:10.1145/3710946](https://doi.org/10.1145/3710946): "Our results show that partial explanations reduce overreliance on incorrect AI suggestions, performing significantly better than the baseline but not as well as full explanations."
- id-0068 (T2, Abstract) — Steyvers et al., 2025, “What large language models know and what people think they know”, [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "By adjusting LLM explanations to better reflect the models’ internal confidence, both the calibration gap and the discrimination gap narrowed, significantly improving user perception of LLM accuracy."

### claim-plan:depth=2:parent=plan:depth=1:parent=root:3:2-2

- Grade: High
- Contested: no
- Flagged: no

Showing calibrated model uncertainty alone was inadequate, whereas presenting calibrated uncertainty in a frequency format helped users adjust their reliance, so the benefit of communicating uncertainty depends on how it is presented and is inconsistent across studies.

Citations:

- id-0074 (T2, Abstract) — Cao et al., 2024, “Designing for Appropriate Reliance”, [doi:10.1145/3637318](https://doi.org/10.1145/3637318): "Our results demonstrate that showing the calibrated model uncertainty alone is inadequate. Rather, calibrating model uncertainty and presenting it in a frequency format allow users to adjust their reliance accordingly and help reduce the effect of confirmation bias on their decisions."

## Contested claims and decisions

None.

## Limitations

- Every claim in the packet carries the reason code UNVERIFIABLE, so the findings rest on abstract- and conclusion-level excerpts rather than on independently verified full texts.
- The calibration claim is graded Low and flagged, relies partly on T3 sources, and is reported here as context rather than as a finding; none of its cited records directly test the effect of instruction tuning or reinforcement learning from human feedback.
- Several evidence records repeat identical excerpts across claims, so the apparent breadth of support may overstate the number of independent observations.
- Interventions that reduced overreliance were sometimes rated least favourably by users, and the evidence does not establish which evaluation methods generalise across domains or model families.

## Sources excluded or de-prioritised

- 007f840711454cfcbd87e88c175d4f4b | "Perceptions of Linguistic Uncertainty by Language Models and Humans" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.emnlp-main.483](https://doi.org/10.18653/v1/2024.emnlp-main.483)
- 079c9a5d42c04601bb1b4463b23ea85f | "Verbalizing LLM's Higher-order Uncertainty via Imprecise Probabilities" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2603.10396](https://doi.org/10.48550/arxiv.2603.10396), [link](https://proceedings.mlr.press/v337/yang26c.html)
- 07cf367fc213411a8aaf7cfd9da627a6 | "SFTMix: Elevating Language Model Instruction Tuning with Mixup Recipe" | excluded | DUPLICATE | [doi:10.18653/v1/2026.acl-long.78](https://doi.org/10.18653/v1/2026.acl-long.78)
- 09ab530a68d34efba1db8f78a1ca04ff | "Know Your Limits: A Survey of Abstention in Large Language Models" | excluded | OFF_TOPIC | [doi:10.1162/tacl_a_00754](https://doi.org/10.1162/tacl_a_00754)
- 0df744b329b54f89bd7d2b6ad154fafd | "DebUnc: Improving Large Language Model Agent Communication With Uncertainty Metrics" | excluded | DUPLICATE | [doi:10.18653/v1/2025.findings-emnlp.1265](https://doi.org/10.18653/v1/2025.findings-emnlp.1265)
- 0fdc0432bca1464f8a4c0a45a10504e6 | "Calibrating Language Models with Adaptive Temperature Scaling" | excluded | DUPLICATE | [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007)
- 12cabb788b024bc8a9c87fee3df12251 | "Uncertainty in Natural Language Generation: From Theory to Applications" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2307.15703](https://doi.org/10.48550/arxiv.2307.15703), [link](http://arxiv.org/abs/2307.15703)
- 12ea6742a4f444c4bc7ad456bcaa1358 | "Reducing Conversational Agents’ Overconfidence Through Linguistic Calibration" | excluded | OFF_TOPIC | [doi:10.1162/tacl_a_00494](https://doi.org/10.1162/tacl_a_00494)
- 164404166b5944949f87f84c7b69a6e4 | "Effect of confidence and explanation on accuracy and trust calibration in AI-assisted decision making" | corroborative | BELOW_CUTOFF | [doi:10.1145/3351095.3372852](https://doi.org/10.1145/3351095.3372852)
- 17445ec99e0c48e18d59ee8c2da322e5 | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 181fd8d215ef476fb2c21950dd424f86 | "Direct Confidence Alignment: Aligning Verbalized Confidence with Internal Confidence In Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2512.11998](https://doi.org/10.48550/arxiv.2512.11998), [link](http://arxiv.org/abs/2512.11998)
- 19b8da448b4c4377a91b571c0701c872 | "Confidence Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- 1a9a477bddc5408a8ef4f5659a275f40 | "Llama 2: Open Foundation and Fine-Tuned Chat Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2307.09288](https://doi.org/10.48550/arxiv.2307.09288), [link](http://arxiv.org/abs/2307.09288)
- 1b04c311dda7400582d3e3923eb11fc1 | "Language Models (Mostly) Know What They Know" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2207.05221](https://doi.org/10.48550/arxiv.2207.05221), [link](http://arxiv.org/abs/2207.05221)
- 1bdc297389544d5ea538bd6de07c53a6 | ""I'm Not Sure, But...": Examining the Impact of Large Language Models' Uncertainty Expression on User Reliance and Trust" | excluded | DUPLICATE | [doi:10.1145/3630106.3658941](https://doi.org/10.1145/3630106.3658941)
- 1d1826a4e061457fa363a6cc6d72df24 | "PEBS: Per-rater Empirical-Bayes Shrinkage for RLHF Reward-Model Calibration" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2606.27578](https://doi.org/10.48550/arxiv.2606.27578), [link](https://arxiv.org/abs/2606.27578)
- 1e7dfafb256848edac57b4b390da9375 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 20e0ba859bc1493081ab5d4ad55c81cc | "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making" | corroborative | BELOW_CUTOFF | [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621)
- 22725ffadde346789cbccb94adc8798c | "Aligning Large Multimodal Models with Factually Augmented RLHF" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2309.14525](https://doi.org/10.48550/arxiv.2309.14525), [link](http://arxiv.org/abs/2309.14525)
- 22be9900b6474bc488d37f27c9a2a6c8 | "The Perfect Blend: Redefining RLHF with Mixture of Judges" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2409.20370](https://doi.org/10.48550/arxiv.2409.20370), [link](http://arxiv.org/abs/2409.20370)
- 22d1219491564c8e804325227b2c2ba2 | "A Survey of Confidence Estimation and Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- 233a2a445ce04838aab7cc69256f547c | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 238c8fdbf30a4b0d809bf87e9355f625 | "Language Models (Mostly) Know What They Know" | excluded | DUPLICATE | [doi:10.48550/arxiv.2207.05221](https://doi.org/10.48550/arxiv.2207.05221), [link](http://arxiv.org/abs/2207.05221)
- 2472f8bc4d7d41ddb293e046c31cebce | "An Emulator for Fine-Tuning Large Language Models using Small Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2310.12962](https://doi.org/10.48550/arxiv.2310.12962), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/389e161125965c0f0ba50420fee45774-Abstract-Conference.html)
- 24756e04821b406294d75609dac65054 | "Verbal Confidence Saturation in 3-9B Open-Weight Instruction-Tuned LLMs: A Pre-Registered Psychometric Validity Screen" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2604.22215](https://doi.org/10.48550/arxiv.2604.22215), [link](https://arxiv.org/abs/2604.22215)
- 25ba55d7cfa44da8a5d72c52d7192f1c | "Fine-tuning Language Models for Factuality" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2311.08401](https://doi.org/10.48550/arxiv.2311.08401), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/c361ae924c23cafca6033610d25dbc65-Abstract-Conference.html)
- 27c2bc97b315437eaa49d870770b5dca | "Metacognition and Uncertainty Communication in Humans and Large Language Models" | excluded | OFF_TOPIC | [doi:10.1177/09637214251391158](https://doi.org/10.1177/09637214251391158)
- 28519df24f7b48f1852215f9dd287680 | "Communicating future sea-level rise uncertainty and ambiguity to assessment users" | admitted | UNVERIFIABLE | [doi:10.1038/s41558-023-01691-8](https://doi.org/10.1038/s41558-023-01691-8)
- 2b0b773c703c4a11b811f5dec9151709 | "Continuous Model Calibration: Leveraging Feedback-Driven Fine-Tuning for Self- Correcting Large Language Models" | excluded | OFF_TOPIC | [doi:10.55248/gengpi.6.0325.1208](https://doi.org/10.55248/gengpi.6.0325.1208)
- 2b364875eedd4abc9ab5d90e6efad2f7 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 2b428a0181f24e56b208bd71e92ff257 | "Overconfidence is Key: Verbalized Uncertainty Evaluation in Large Language and Vision-Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.trustnlp-1.13](https://doi.org/10.18653/v1/2024.trustnlp-1.13)
- 2b645e262aa244bfa9853a933f628bec | "Anthropomimetic Uncertainty: What Verbalized Uncertainty in Language Models is Missing" | excluded | DUPLICATE | [doi:10.1162/tacl.a.739](https://doi.org/10.1162/tacl.a.739)
- 2b677d1b7e4c4c0894c915224dc550a2 | "Confidence Calibration in Large Language Model-Based Entity Matching" | excluded | DUPLICATE | [doi:10.48448/d04k-jn82](https://doi.org/10.48448/d04k-jn82)
- 2bde087e5f344bcaa1c5f0831aaa1ddd | "Understanding Model Calibration -- A gentle introduction and visual exploration of calibration and the expected calibration error (ECE)" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2501.19047](https://doi.org/10.48550/arxiv.2501.19047), [link](http://arxiv.org/abs/2501.19047)
- 2bed73e513f24c0bb6bdbf30c39c05fc | "Confidence Calibration in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- 2c75a006f8f843f78a72f5d69c67fb4c | "Calibration and Correctness of Language Models for Code" | excluded | DUPLICATE | [doi:10.1109/icse55347.2025.00040](https://doi.org/10.1109/icse55347.2025.00040)
- 3245ba07d51642e08c893482502d58e8 | "Uncertainty Quantification and Confidence Calibration in Large Language Models: A Survey" | excluded | DUPLICATE | [doi:10.1145/3711896.3736569](https://doi.org/10.1145/3711896.3736569)
- 33ad96cff39045c18214cbb537b1b2f2 | "Anthropomimetic Uncertainty: What Verbalized Uncertainty in Language Models is Missing" | excluded | OFF_TOPIC | [doi:10.1162/tacl.a.739](https://doi.org/10.1162/tacl.a.739)
- 36f0ddb69a604ce384cec0f12a7bca2f | "Evolution of meta's llama models and parameter-efficient fine-tuning of large language models: a survey" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2510.12178](https://doi.org/10.48550/arxiv.2510.12178), [link](http://arxiv.org/abs/2510.12178)
- 3ad24bf1688942158ebfb1c0d26f150b | "R-Tuning: Instructing Large Language Models to Say ‘I Don’t Know’" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.394](https://doi.org/10.18653/v1/2024.naacl-long.394)
- 3b75dfe0a0af4c31bd5f644f5cc42a30 | "Confident in a Confidence Score: Investigating the Sensitivity of the Calibration of Confidence Scores to Supervised Fine-Tuning in Generation Tasks" | corroborative | BELOW_CUTOFF | [doi:10.18653/2026.uncertainlp-main.1](https://doi.org/10.18653/2026.uncertainlp-main.1)
- 3d9ddfb8dc774179874a141505ce7357 | "Appropriate Reliance as a Multifaceted Phenomenon: Characterizing Reliance Impact Factors in XAI-Assisted Decision-Making" | corroborative | BELOW_CUTOFF | [link](https://hal.science/hal-05862329v1)
- 3da40c29b7ae4fad87028c201ae746d8 | "Instruction Tuning Chronologically Consistent Language Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2510.11677](https://doi.org/10.48550/arxiv.2510.11677), [link](http://arxiv.org/abs/2510.11677)
- 3f3b3617a6444806a0b266d8b0ac5f95 | "Confidence Calibration in Large Language Model-Based Entity Matching" | corroborative | BELOW_CUTOFF | [doi:10.48448/d04k-jn82](https://doi.org/10.48448/d04k-jn82)
- 3f68c22e895e4c1cb5109fd3c88ae41d | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- 4184e9191a48466e849a55933a536525 | "Instruction Fine-Tuning Through the Lens of Verbatim Memorization" | excluded | OFF_TOPIC | [doi:10.3390/electronics15020377](https://doi.org/10.3390/electronics15020377)
- 42b663161568460e8fd33969c95bce53 | "On Verbalized Confidence Scores for LLMs" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2412.14737](https://doi.org/10.48550/arxiv.2412.14737), [link](https://arxiv.org/abs/2412.14737)
- 44289b855aac4ae981d4966b4bb9fbc9 | "Generalization of fine-tuned uncertainty communication and metacognition in large language models" | excluded | OFF_TOPIC | [doi:10.1038/s44488-026-00030-y](https://doi.org/10.1038/s44488-026-00030-y)
- 45d5e836b0fe4961a837e2d534d474e2 | "The Magic Correlations: Understanding Knowledge Transfer from Pretraining to Supervised Fine-Tuning" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2602.11217](https://doi.org/10.48550/arxiv.2602.11217), [link](http://arxiv.org/abs/2602.11217)
- 467dd5c8a5ea46399e4c40c10280969e | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 46cd9c25764846edbc11fcf1d86e4f78 | "Calibration-Tuning: Teaching Large Language Models to Know What They Don’t Know" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.uncertainlp-1.1](https://doi.org/10.18653/v1/2024.uncertainlp-1.1)
- 47ec49ec90964b5d8e22462a1fc59c42 | "Confidence Calibration in Large Language Model-Based Entity Matching" | excluded | DUPLICATE | [doi:10.18653/v1/2025.uncertainlp-main.12](https://doi.org/10.18653/v1/2025.uncertainlp-main.12)
- 4a2969fe91f24eb1877491395ea3fed9 | "What large language models know and what people think they know" | excluded | DUPLICATE | [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7)
- 4a984af934714b75bc1cfb283664947b | "Verbalized Uncertainty in Coding LLMs: A Contamination-Aware Study of Confidence Calibration" | excluded | DUPLICATE | [doi:10.18653/2026.uncertainlp-main.21](https://doi.org/10.18653/2026.uncertainlp-main.21)
- 4a9f23b503a64d3d93ff18b596f025c1 | "Resisting Correction: How RLHF Makes Language Models Ignore External Safety Signals in Natural Conversation" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2601.08842](https://doi.org/10.48550/arxiv.2601.08842), [link](http://arxiv.org/abs/2601.08842)
- 4aed01575a924255bca01bfaf530e39d | "Overconfidence is Key: Verbalized Uncertainty Evaluation in Large Language and Vision-Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.trustnlp-1.13](https://doi.org/10.18653/v1/2024.trustnlp-1.13)
- 4b52beed3b58411aa4568e23f574dc3a | "A Survey of Confidence Estimation and Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- 4c7a42be99de445cb2d37fc24ffc2c05 | "ORCE: Order-Aware Alignment of Verbalized Confidence in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2605.12446](https://doi.org/10.48550/arxiv.2605.12446), [link](https://arxiv.org/abs/2605.12446)
- 4c88894d91fb4f30a0ad2169c2a735e7 | "Claim-Level Confidence Calibration for Reliable Decision Making with Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2608.22483](https://doi.org/10.48550/arxiv.2608.22483), [link](https://arxiv.org/abs/2608.22483)
- 4ca0749a13654473827936197eead37c | "From RLHF to Direct Alignment: A Theoretical Unification of Preference Learning for Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2601.06108](https://doi.org/10.48550/arxiv.2601.06108), [link](http://arxiv.org/abs/2601.06108)
- 4ce0ce0870644db786c57f3af5c5fbe3 | "University students’ overreliance on generative AI feedback in the learning process: the effects of perceived cognitive load, cognitive offloading, and metacognitive monitoring" | excluded | OFF_TOPIC | [doi:10.3389/fpsyg.2026.1998976](https://doi.org/10.3389/fpsyg.2026.1998976)
- 4dcc1a57bf334393b0dcc51278bf55bc | "What large language models know and what people think they know" | excluded | DUPLICATE | [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7)
- 4ec1d8b7d009466d9a2f115a6565923f | "Fostering Appropriate Reliance on Large Language Models: The Role of Explanations, Sources, and Inconsistencies" | corroborative | BELOW_CUTOFF | [doi:10.1145/3706598.3714020](https://doi.org/10.1145/3706598.3714020)
- 4f69c849ffa74a30884bc2d18f5e0e0a | "Calibrating Large Language Models with Sample Consistency" | corroborative | BELOW_CUTOFF | [doi:10.1609/aaai.v39i18.34120](https://doi.org/10.1609/aaai.v39i18.34120)
- 5137b687f2ee41dc8f1dd2c5257edb8a | "LoRA ensembles for large language model fine-tuning" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2310.00035](https://doi.org/10.48550/arxiv.2310.00035), [link](http://arxiv.org/abs/2310.00035)
- 514963ffe5b74e0f987b2dd5c46e7c63 | "Calibrating Language Models with Adaptive Temperature Scaling" | excluded | DUPLICATE | [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007)
- 51cabb659ebe4e2f8d62d6a6bd3e9eb5 | "Tuna: Instruction Tuning using Feedback from Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2023.findings-emnlp.1011](https://doi.org/10.18653/v1/2023.findings-emnlp.1011)
- 5271dc8598c042389ea5f147e523d908 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 538dbd11500e44e18f25ffe047702b4f | "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering" | excluded | DUPLICATE | [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0)
- 5636f7498b074fc191a41376ac5f488f | "LoRA ensembles for large language model fine-tuning" | excluded | DUPLICATE | [doi:10.48550/arxiv.2310.00035](https://doi.org/10.48550/arxiv.2310.00035), [link](http://arxiv.org/abs/2310.00035)
- 5673bbb1ca464714b9ab68c092dccbff | "Relying on the Unreliable: The Impact of Language Models’ Reluctance to Express Uncertainty" | excluded | DUPLICATE | [doi:10.18653/v1/2024.acl-long.198](https://doi.org/10.18653/v1/2024.acl-long.198)
- 56f0f8eb99fd4fa99c218410f74d1a8b | "An evaluation of estimative uncertainty in large language models" | excluded | OFF_TOPIC | [doi:10.1038/s44260-026-00070-6](https://doi.org/10.1038/s44260-026-00070-6)
- 56f9f86f5d7d4a61b6c36cf71b2c379b | "Fine-Tuning Language Models to Know What They Know" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2602.02605](https://doi.org/10.48550/arxiv.2602.02605), [link](https://arxiv.org/abs/2602.02605)
- 572882222ec64650b631b614fdb3fe17 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- 59430adc8d5d42d792d7d23c466a3b04 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- 5baca6771ea24c44904a4bff2c366cd6 | "A Survey of Confidence Estimation and Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- 5cc947473db7410182bfb03977e2db15 | "Emerging Reliance Behaviors in Human-AI Content Grounded Data Generation: The Role of Cognitive Forcing Functions and Hallucinations" | corroborative | BELOW_CUTOFF | [doi:10.1145/3729176.3729179](https://doi.org/10.1145/3729176.3729179)
- 5ce8ce305e2144f09b40c63ac7c4e71e | "Uncertainty Quantification and Confidence Calibration in Large Language Models: A Survey" | excluded | DUPLICATE | [doi:10.1145/3711896.3736569](https://doi.org/10.1145/3711896.3736569)
- 5d34f6e903b3408cb2bf2c3298b54de5 | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 5d4578f488c94c648cd72ec682aa3c34 | "Believing Anthropomorphism: Examining the Role of Anthropomorphic Cues on Trust in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.1145/3613905.3650818](https://doi.org/10.1145/3613905.3650818)
- 5e4b6bf78ac44a89b045bbd107cb3896 | "Are Explanations Helpful? A Comparative Study of the Effects of Explanations in AI-Assisted Decision-Making" | corroborative | BELOW_CUTOFF | [doi:10.1145/3397481.3450650](https://doi.org/10.1145/3397481.3450650)
- 5fa7550156fa4e1ba85326b67a045d92 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 5fe6abe59e164a91867763d9cb954b59 | "Are Large Language Models More Honest in Their Probabilistic or Verbalized Confidence?" | corroborative | BELOW_CUTOFF | [doi:10.1007/978-981-96-1710-4_10](https://doi.org/10.1007/978-981-96-1710-4_10)
- 602337ac80f149a0a86375e211da02b6 | "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering" | excluded | DUPLICATE | [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0)
- 6188e1f14b9d4978847cc5fe38c9117d | "R-Tuning: Instructing Large Language Models to Say ‘I Don’t Know’" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.394](https://doi.org/10.18653/v1/2024.naacl-long.394)
- 634f0bc65fc74af98fac52844931ed60 | "Beyond Accuracy: The Role of Calibration in Self-Improving Large Language Models" | excluded | DUPLICATE | [doi:10.1109/bigdata66926.2025.11400862](https://doi.org/10.1109/bigdata66926.2025.11400862)
- 63b046d8272a463db67ec7c36ee3fa1b | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 64095e78ab2a4e16817d524a391910fc | "On the Entropy Calibration of Language Models" | corroborative | BELOW_CUTOFF | [doi:10.52202/085713-2849](https://doi.org/10.52202/085713-2849)
- 647068773c2a4ff7b556afc474d1a79f | "Uncertainty Quantification and Confidence Calibration in Large Language Models: A Survey" | corroborative | BELOW_CUTOFF | [doi:10.1145/3711896.3736569](https://doi.org/10.1145/3711896.3736569)
- 6490879cf8c746b39e6eac679444b513 | "VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2026.acl-long.2074](https://doi.org/10.18653/v1/2026.acl-long.2074)
- 67d86b33361445939884b8b8ec5d769c | "VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning" | excluded | DUPLICATE | [doi:10.18653/v1/2026.acl-long.2074](https://doi.org/10.18653/v1/2026.acl-long.2074)
- 68cb02d33db14717bdddf28eca1ef546 | "Let the Model Distribute Its Doubt: Confidence Estimation through Verbalized Probability Distribution" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2511.14275](https://doi.org/10.48550/arxiv.2511.14275), [link](http://arxiv.org/abs/2511.14275)
- 6ab18342b2f348c19fa889305a51e754 | "LIFT: Language-Interfaced Fine-Tuning for Non-Language Machine Learning Tasks" | excluded | DUPLICATE | [doi:10.52202/068431-0855](https://doi.org/10.52202/068431-0855)
- 6ace08930be440e9b9a58c8209564f67 | "Large Language Models Must Be Taught to Know What They Don’t Know" | corroborative | BELOW_CUTOFF | [doi:10.52202/079017-2729](https://doi.org/10.52202/079017-2729)
- 6b740a4e0a2f4831b24316ac4a03c851 | "On the effectiveness of reward functions in reinforcement learning for confidence calibration of large language models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2607.04332](https://doi.org/10.48550/arxiv.2607.04332), [link](https://arxiv.org/abs/2607.04332)
- 6c929ae306cc4000afd3d38870607fa7 | "Calibration Drift Under Reasoning: How Chain-of-Thought Budgets Induce Overconfidence in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2606.11211](https://doi.org/10.48550/arxiv.2606.11211), [link](https://arxiv.org/abs/2606.11211)
- 6ebcd53bacd1433680a7053a19e4508d | "Calibrating Language Models with Adaptive Temperature Scaling" | excluded | DUPLICATE | [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007)
- 705bc3881ca24f93b5688d9b22b1ca80 | "Aligning Large Multimodal Models with Factually Augmented RLHF" | excluded | DUPLICATE | [doi:10.18653/v1/2024.findings-acl.775](https://doi.org/10.18653/v1/2024.findings-acl.775)
- 710e55d0c869440e8e45e3953292f2e5 | "ADVICE: Answer-Dependent Verbalized Confidence Estimation" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2026.acl-long.1098](https://doi.org/10.18653/v1/2026.acl-long.1098)
- 766375e991a24b44998aee6bd1adac7b | "Fact-and-Reflection (FaR) Improves Confidence Calibration of Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.findings-acl.515](https://doi.org/10.18653/v1/2024.findings-acl.515)
- 77055b3d10094598ba9c27626e8d4a6c | "SFTMix: Elevating Language Model Instruction Tuning with Mixup Recipe" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2026.acl-long.78](https://doi.org/10.18653/v1/2026.acl-long.78)
- 7723597f634047c18e2eb131e8702870 | "The challenge of uncertainty quantification of large language models in medicine" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2504.05278](https://doi.org/10.48550/arxiv.2504.05278), [link](http://arxiv.org/abs/2504.05278)
- 7adbac27b2e04564afe80310a0afe461 | "FireAct: Toward Language Agent Fine-tuning" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2310.05915](https://doi.org/10.48550/arxiv.2310.05915), [link](http://arxiv.org/abs/2310.05915)
- 7c0ab43b9b1047d297cd744088b6ffdf | "Fact-and-Reflection (FaR) Improves Confidence Calibration of Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.findings-acl.515](https://doi.org/10.18653/v1/2024.findings-acl.515)
- 7e2bfca1831743a1b246e7ae256e236a | "A Survey of Confidence Estimation and Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- 8307828f5fab4a1db69f00c19b2e9962 | "Confidence Calibration in Large Language Model-Based Entity Matching" | excluded | DUPLICATE | [doi:10.48448/d04k-jn82](https://doi.org/10.48448/d04k-jn82)
- 84533d5644ec4ff6bd254e0005a040f6 | "LIFT: Language-Interfaced Fine-Tuning for Non-Language Machine Learning Tasks" | corroborative | BELOW_CUTOFF | [doi:10.52202/068431-0855](https://doi.org/10.52202/068431-0855)
- 87d69c54b6ad4242aad0ef19104ea99a | "Three Challenges for AI-Assisted Decision-Making" | excluded | OFF_TOPIC | [doi:10.1177/17456916231181102](https://doi.org/10.1177/17456916231181102)
- 894a49c570da4f9a80947752bd023bd0 | "To Rely or Not to Rely? Evaluating Interventions for Appropriate Reliance on Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.1145/3706598.3714097](https://doi.org/10.1145/3706598.3714097)
- 895801ed98474b3fa2a064eb85929124 | "Metacognition and Uncertainty Communication in Humans and Large Language Models" | excluded | DUPLICATE | [doi:10.1177/09637214251391158](https://doi.org/10.1177/09637214251391158)
- 8993dfa13a4f41c7b1d1da8ab9a360a2 | "On the Calibration of Large Language Models and Alignment" | excluded | DUPLICATE | [doi:10.18653/v1/2023.findings-emnlp.654](https://doi.org/10.18653/v1/2023.findings-emnlp.654)
- 8af691d205af4344855a00872abc04d7 | "Calibrating Verbalized Probabilities for Large Language Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.06707](https://doi.org/10.48550/arxiv.2410.06707), [link](http://arxiv.org/abs/2410.06707)
- 8ca7696e1148406a9d70c6c9f37d4119 | "Are Large Language Models More Honest in Their Probabilistic or Verbalized Confidence?" | excluded | DUPLICATE | [doi:10.1007/978-981-96-1710-4_10](https://doi.org/10.1007/978-981-96-1710-4_10)
- 8d6a49f20ebe4b37b1508c316ca776fe | "Calibrating Verbalized Confidence with Self-Generated Distractors" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2509.25532](https://doi.org/10.48550/arxiv.2509.25532), [link](https://proceedings.iclr.cc/paper_files/paper/2026/hash/c50bf8e50041545841e28c0b052f76d0-Abstract-Conference.html)
- 8efd0b9425d24b0f96870ecdbed729b4 | "Calibrating Language Models with Adaptive Temperature Scaling" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007)
- 8f02bee6979447639b00d63099667cdf | "The Effect of Language Diversity When Fine-Tuning Large Language Models for Translation" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2025.findings-emnlp.224](https://doi.org/10.18653/v1/2025.findings-emnlp.224)
- 8f56180372374dddb41d9ac7e4fed7a0 | "On the Calibration of Large Language Models and Alignment" | excluded | DUPLICATE | [doi:10.18653/v1/2023.findings-emnlp.654](https://doi.org/10.18653/v1/2023.findings-emnlp.654)
- 8f73ffd7c2d34296a6930931a5769981 | "Aligning Large Multimodal Models with Factually Augmented RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2309.14525](https://doi.org/10.48550/arxiv.2309.14525), [link](http://arxiv.org/abs/2309.14525)
- 8f92f8fdcf7749ab82d3120c0dfe8e90 | "From model uncertainty to appropriate reliance: A large-scale multi-model evaluation of LLM uncertainty and a simulation of its communication" | excluded | OFF_TOPIC | [doi:10.1016/j.infsof.2026.108405](https://doi.org/10.1016/j.infsof.2026.108405)
- 9025500723ca41cf943620a9fc2ca824 | "On the Entropy Calibration of Language Models" | excluded | DUPLICATE | [doi:10.52202/085713-2849](https://doi.org/10.52202/085713-2849)
- 9071e86a9e74422d98bac7ddcd216305 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- 9104de1989cc46c7b4c511f69f403d15 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 913dc0101a5d44a3acf559701137f56e | "Tuna: Instruction Tuning using Feedback from Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2023.findings-emnlp.1011](https://doi.org/10.18653/v1/2023.findings-emnlp.1011)
- 921a0f7f4e5d43f5b36ecaf0fa42510e | "Verbalized Uncertainty in Coding LLMs: A Contamination-Aware Study of Confidence Calibration" | excluded | DUPLICATE | [doi:10.18653/2026.uncertainlp-main.21](https://doi.org/10.18653/2026.uncertainlp-main.21)
- 946fec4b7d8f4acc9a1a079a2fa373ca | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | DUPLICATE | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- 95e704829ab0474ab045d20ae5965096 | "Wired for Overconfidence: A Mechanistic Perspective on Inflated Verbalized Confidence in LLMs" | excluded | DUPLICATE | [doi:10.48550/arxiv.2604.01457](https://doi.org/10.48550/arxiv.2604.01457), [link](https://arxiv.org/abs/2604.01457)
- 9951152b1ebb4870b535cefdb7e69574 | "An Experimental Comparison of Cognitive Forcing Functions for Execution Plans in AI-Assisted Writing: Effects On Trust, Overreliance, and Perceived Critical Thinking" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2601.18033](https://doi.org/10.48550/arxiv.2601.18033), [link](http://arxiv.org/abs/2601.18033)
- 9a697f503f5b447daca71e5328946705 | "Communicating model uncertainty for natural hazards: A qualitative systematic thematic review" | excluded | OFF_TOPIC | [doi:10.1016/j.ijdrr.2018.10.023](https://doi.org/10.1016/j.ijdrr.2018.10.023)
- 9ace172c227d466592ce7b72f427a9a3 | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 9b068772d5784e488c0842d887f95706 | "Direct Confidence Alignment: Aligning Verbalized Confidence with Internal Confidence In Large Language Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2512.11998](https://doi.org/10.48550/arxiv.2512.11998), [link](http://arxiv.org/abs/2512.11998)
- 9bb15d8310db4dffadaa1600755bb0cd | "Modeling AI Overreliance as a Complex Adaptive System" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2608.19616](https://doi.org/10.48550/arxiv.2608.19616), [link](https://arxiv.org/abs/2608.19616)
- 9d0cd00b10b54e3fa83d08deda0be52f | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 9dfd787b1a6c40ad8e0b5e2f241abc7b | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- 9e276c5b85004b5e9a91f5ea11891312 | "Calibrating the Confidence of Large Language Models by Eliciting Fidelity" | excluded | DUPLICATE | [doi:10.18653/v1/2024.emnlp-main.173](https://doi.org/10.18653/v1/2024.emnlp-main.173)
- 9e938c9f59a04008877788aa8adfd3cf | "Wired for Overconfidence: A Mechanistic Perspective on Inflated Verbalized Confidence in LLMs" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2604.01457](https://doi.org/10.48550/arxiv.2604.01457), [link](https://arxiv.org/abs/2604.01457)
- 9e9d8b46decb4c0988a736773a6abc50 | "Calibrating Trust in the Age of Large Language Models: How Confidence Expression Style and Task Domain Shape Human Reliance on AI-Generated Responses" | corroborative | BELOW_CUTOFF | [link](https://osf.io/evkuw)
- 9f14f68a0a29485ead0436f5d79342d6 | "Beyond the Final Layer: Intermediate Representations for Better Multilingual Calibration in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.18653/2026.emnlp-main.958](https://doi.org/10.18653/2026.emnlp-main.958)
- a05d13af871f40f49ec0fa9ee90475f4 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- a24a8b9cf5d84123a2e396b86b4b7a11 | "Understanding User Reliance on AI in Assisted Decision-Making" | excluded | OFF_TOPIC | [doi:10.1145/3555572](https://doi.org/10.1145/3555572)
- a284f72d78b94bd79e9069428773c9b7 | "Appropriate Reliance on AI Advice: Conceptualization and the Effect of Explanations" | corroborative | BELOW_CUTOFF | [doi:10.1145/3581641.3584066](https://doi.org/10.1145/3581641.3584066)
- a46ca61cae8a49f48d1bbb5b689569bd | "Overconfidence is Key: Verbalized Uncertainty Evaluation in Large Language and Vision-Language Models" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.trustnlp-1.13](https://doi.org/10.18653/v1/2024.trustnlp-1.13)
- a791c71ad0d64e819b73eae17c957fd1 | "On the Calibration of Large Language Models and Alignment" | excluded | DUPLICATE | [doi:10.18653/v1/2023.findings-emnlp.654](https://doi.org/10.18653/v1/2023.findings-emnlp.654)
- a979a82af404466d9b26c9f739fb21e3 | "Calibrating the Confidence of Large Language Models by Eliciting Fidelity" | excluded | DUPLICATE | [doi:10.18653/v1/2024.emnlp-main.173](https://doi.org/10.18653/v1/2024.emnlp-main.173)
- af5c14b71e9849aa87f380f93f1c7bd2 | "Beyond Calibration: Temporal LLM Confidence Assessment Across Languages and Local Settings" | corroborative | BELOW_CUTOFF | [doi:10.18653/2026.winlp-main.2](https://doi.org/10.18653/2026.winlp-main.2)
- b074bb81aed44549a7df1d2767dc7949 | "Explanations Can Reduce Overreliance on AI Systems During Decision-Making" | excluded | OFF_TOPIC | [doi:10.1145/3579605](https://doi.org/10.1145/3579605)
- b22b92381c73441e9d3da28a0b9809bb | "Text-to-SQL Calibration: No Need to Ask -- Just Rescale Model Probabilities" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2411.16742](https://doi.org/10.48550/arxiv.2411.16742), [link](http://arxiv.org/abs/2411.16742)
- b3ccc62f74e4443987281dae643169d1 | "Instruction Tuning Chronologically Consistent Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2510.11677](https://doi.org/10.48550/arxiv.2510.11677), [link](http://arxiv.org/abs/2510.11677)
- b50aebdc80c04118a91e15ff681d53c1 | "Sparse Matrix in Large Language Model Fine-tuning" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2405.15525](https://doi.org/10.48550/arxiv.2405.15525), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/5054c447afc6b0b855d6b0b2aad104d7-Abstract-Conference.html)
- b56c5e24182c4574952a9cde11da60a1 | "Large Language Models Are Overconfident in Their Own Responses" | excluded | DUPLICATE | [doi:10.18653/v1/2026.findings-acl.1570](https://doi.org/10.18653/v1/2026.findings-acl.1570)
- b5fd2c3413a04da19f9601b431c59f95 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- b8243d3bc1bd461499e08025adf3a8b1 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- b8db91bef9104145ab3bbcf7dd0debb1 | "Phases of Uncertainty: Confidence–Calibration Dynamics in Language Model Training" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2025.uncertainlp-main.2](https://doi.org/10.18653/v1/2025.uncertainlp-main.2)
- bb0bc64bea09484c91735d6805c19a07 | "Instruction Tuning for Large Language Models: RLHF, Supervised Fine-Tuning, and Alignment Strategies" | excluded | DUPLICATE | [doi:10.36227/techrxiv.176784494.43758400/v1](https://doi.org/10.36227/techrxiv.176784494.43758400/v1)
- bb80d0f1dc4f48c295a5bc07830d713b | "Calibration and Correctness of Language Models for Code" | corroborative | BELOW_CUTOFF | [doi:10.1109/icse55347.2025.00040](https://doi.org/10.1109/icse55347.2025.00040)
- bbbd32bc057f44f1a51d5dacaece1ad6 | "NAVIGATING THE IMPACT OF EXCESSIVE AI DEPENDENCE ON COGNITIVE FUNCTION" | excluded | OFF_TOPIC | [doi:10.9743/jse.2025.8.2.4](https://doi.org/10.9743/jse.2025.8.2.4)
- be3fc4d7e3ff4fdbbca55a8614dd9075 | "Calibrating Verbalized Probabilities for Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2410.06707](https://doi.org/10.48550/arxiv.2410.06707), [link](http://arxiv.org/abs/2410.06707)
- c2671e3553f94b9fa1e65e12373d436f | "Do Large Language Models Know What They Are Capable Of?" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2512.24661](https://doi.org/10.48550/arxiv.2512.24661), [link](https://proceedings.iclr.cc/paper_files/paper/2026/hash/1a96349bbc03432c5ec8c6c502d102e7-Abstract-Conference.html)
- c2d300c9e52a4d6ebab9d2b202646b24 | "Can Large Language Models Faithfully Express Their Intrinsic Uncertainty in Words?" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.emnlp-main.443](https://doi.org/10.18653/v1/2024.emnlp-main.443)
- c3b6349773f44664bf01bebe8eaed954 | "Systematically Predicting and Preventing Overreliance Through the Human-AI-System Concordance (HASC) Matrix and Cognitive Interventions" | corroborative | BELOW_CUTOFF | [doi:10.7302/25824](https://doi.org/10.7302/25824), [link](https://hdl.handle.net/2027.42/197399)
- c5aa3e1fb18c45e2b485255dafe71398 | "Instruction Tuning for Large Language Models: RLHF, Supervised Fine-Tuning, and Alignment Strategies" | corroborative | BELOW_CUTOFF | [doi:10.36227/techrxiv.176784494.43758400/v1](https://doi.org/10.36227/techrxiv.176784494.43758400/v1)
- c604e256162f4495870d3691325fc587 | "Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2302.09664](https://doi.org/10.48550/arxiv.2302.09664), [link](https://openreview.net/forum?id=VD-AYtP0dve)
- c68ac00007ec443695f2c15e359d6eeb | "Confidence Calibration in Large Language Model-Based Entity Matching" | excluded | DUPLICATE | [doi:10.18653/v1/2025.uncertainlp-main.12](https://doi.org/10.18653/v1/2025.uncertainlp-main.12)
- c6ea54f8cf664a76bb54b9fa30bf12c0 | "Forcing Deliberation: The Role of Cognitive Interventions in Preventing Overreliance in AI-Assisted Decision-Making" | corroborative | BELOW_CUTOFF | [doi:10.1007/978-3-032-29548-4_13](https://doi.org/10.1007/978-3-032-29548-4_13)
- c6f878b97dcb492db3f80cdf0fc4161e | "On the Calibration of Large Language Models and Alignment" | excluded | DUPLICATE | [doi:10.18653/v1/2023.findings-emnlp.654](https://doi.org/10.18653/v1/2023.findings-emnlp.654)
- c94c143498744793bb03334711375b1a | "From RLHF to Direct Alignment: A Theoretical Unification of Preference Learning for Large Language Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2601.06108](https://doi.org/10.48550/arxiv.2601.06108), [link](http://arxiv.org/abs/2601.06108)
- cafb2e2e39454e399652bd09e05026ce | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | DUPLICATE | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- cb398863a8144100bedc2892725fb297 | "Knowing About Knowing: An Illusion of Human Competence Can Hinder Appropriate Reliance on AI Systems" | corroborative | BELOW_CUTOFF | [doi:10.1145/3544548.3581025](https://doi.org/10.1145/3544548.3581025)
- cbc42587c55844fe9ce2c3140aff9d87 | "Teaching Language Models to Faithfully Express their Uncertainty" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2510.12587](https://doi.org/10.48550/arxiv.2510.12587), [link](http://arxiv.org/abs/2510.12587)
- d162635c64f6411dad898f50336383d9 | "On the Pitfalls of Verbalized Confidence Priors for Calibrating Large Reasoning Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2609.32470](https://doi.org/10.48550/arxiv.2609.32470), [link](https://arxiv.org/abs/2609.32470)
- d2178a2c053e4616b0993356f3bf32f5 | "Understanding the Role of Human Intuition on Reliance in Human-AI Decision-Making with Explanations" | excluded | OFF_TOPIC | [doi:10.1145/3610219](https://doi.org/10.1145/3610219)
- d2bef2ffafce4deabbab328fb4cfcdd1 | "Confidence Calibration in Large Language Model-Based Entity Matching" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2025.uncertainlp-main.12](https://doi.org/10.18653/v1/2025.uncertainlp-main.12)
- d45ca74c77d04d59bc2c033a79feeaa7 | "Uncertainty Propagation in LLM-Based Systems" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2604.23505](https://doi.org/10.48550/arxiv.2604.23505), [link](https://arxiv.org/abs/2604.23505)
- d568c07ade1043a5bee4d31cf666c6f5 | "A Long Way to Go: Investigating Length Correlations in RLHF" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2310.03716](https://doi.org/10.48550/arxiv.2310.03716), [link](http://arxiv.org/abs/2310.03716)
- d5dbbc63e6f741508b070cbb832c9ec1 | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- d608dd5525fd4c32b7768091c8db427e | ""I'm Not Sure, But...": Examining the Impact of Large Language Models' Uncertainty Expression on User Reliance and Trust" | excluded | DUPLICATE | [doi:10.1145/3630106.3658941](https://doi.org/10.1145/3630106.3658941)
- d771e498b49d42dfbfa7ceb2898dc956 | "Evolution of meta's llama models and parameter-efficient fine-tuning of large language models: a survey" | excluded | DUPLICATE | [doi:10.48550/arxiv.2510.12178](https://doi.org/10.48550/arxiv.2510.12178), [link](http://arxiv.org/abs/2510.12178)
- d847184433844dfc8d7fba0a0342bc21 | "DebUnc: Improving Large Language Model Agent Communication With Uncertainty Metrics" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2025.findings-emnlp.1265](https://doi.org/10.18653/v1/2025.findings-emnlp.1265)
- da347fca2fbb49b68d70208cb8e4bb14 | "Fact-and-Reflection (FaR) Improves Confidence Calibration of Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.findings-acl.515](https://doi.org/10.18653/v1/2024.findings-acl.515)
- da403080941f4b1d89093104526ff30c | "Relying on the Unreliable: The Impact of Language Models’ Reluctance to Express Uncertainty" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.acl-long.198](https://doi.org/10.18653/v1/2024.acl-long.198)
- da5da98254da49618e700611b1090f84 | "Large Language Models Are Overconfident in Their Own Responses" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2606.03437](https://doi.org/10.48550/arxiv.2606.03437), [link](https://arxiv.org/abs/2606.03437)
- de5a46d196cb44bcab0db39c41c9d01d | "Verbalized Uncertainty in Coding LLMs: A Contamination-Aware Study of Confidence Calibration" | corroborative | BELOW_CUTOFF | [doi:10.18653/2026.uncertainlp-main.21](https://doi.org/10.18653/2026.uncertainlp-main.21)
- df1347c97f9545429fae9443f450fba1 | "Governance Framing and Uncertainty Disclosure Shape Trust and Decision-Making in Large Language Model–Supported Health Information: A Multicenter Randomized Behavioral Experiment" | corroborative | BELOW_CUTOFF | [doi:10.17605/osf.io/ze6tm](https://doi.org/10.17605/osf.io/ze6tm)
- dfec5bf46d52413091824412afc186cd | "RLHF Deciphered: A Critical Analysis of Reinforcement Learning from Human Feedback for LLMs" | excluded | DUPLICATE | [doi:10.1145/3743127](https://doi.org/10.1145/3743127)
- e0f98a44f9da41dea5885b31e80d15fc | "Llama 2: Open Foundation and Fine-Tuned Chat Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2307.09288](https://doi.org/10.48550/arxiv.2307.09288), [link](http://arxiv.org/abs/2307.09288)
- e3a95a305d59466896da3a0305cd0685 | "Calibrating the Confidence of Large Language Models by Eliciting Fidelity" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.emnlp-main.173](https://doi.org/10.18653/v1/2024.emnlp-main.173)
- e3af8969130a4b30a1eaf2f1afa53b1c | "On the Calibration of Large Language Models and Alignment" | excluded | DUPLICATE | [doi:10.18653/v1/2023.findings-emnlp.654](https://doi.org/10.18653/v1/2023.findings-emnlp.654)
- e3fd5c37ea944a9483e66626a1d65eaa | "R-Tuning: Instructing Large Language Models to Say ‘I Don’t Know’" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.naacl-long.394](https://doi.org/10.18653/v1/2024.naacl-long.394)
- e6b74ac7bb7f44cc9f7267fd41e354cf | "RLHF Deciphered: A Critical Analysis of Reinforcement Learning from Human Feedback for LLMs" | excluded | OFF_TOPIC | [doi:10.1145/3743127](https://doi.org/10.1145/3743127)
- e6f20da4a79e4978ae901657a63e4445 | "Fact-and-Reflection (FaR) Improves Confidence Calibration of Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.findings-acl.515](https://doi.org/10.18653/v1/2024.findings-acl.515)
- e7ad8309d0534ecc854bb86c7d47baf9 | "Language Models (Mostly) Know What They Know" | excluded | DUPLICATE | [doi:10.48550/arxiv.2207.05221](https://doi.org/10.48550/arxiv.2207.05221), [link](http://arxiv.org/abs/2207.05221)
- e7ae8134cc8346df89757fdb53c8537f | "A Survey of Confidence Estimation and Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- e8265daee61f4da8bd7fbe9beaffffb4 | "Bridging Evidence and Uncertainty: From Explainable Weighting to Uncertainty Calibration in Fact Checking" | corroborative | BELOW_CUTOFF | [doi:10.26190/unsworks/32397](https://doi.org/10.26190/unsworks/32397), [link](http://hdl.handle.net/1959.4/108043)
- e8a3ed443c5446bc82f8994c164ce019 | "Large Language Models Are Overconfident in Their Own Responses" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2026.findings-acl.1570](https://doi.org/10.18653/v1/2026.findings-acl.1570)
- e95e54da034644f2addd186f92de29a7 | "Beyond Accuracy: The Role of Calibration in Self-Improving Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.1109/bigdata66926.2025.11400862](https://doi.org/10.1109/bigdata66926.2025.11400862)
- eb2fb21fd8bf4515b58153d048539d2a | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | corroborative | BELOW_CUTOFF | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- ebbd336805bf4d9eadad0eefac488ca4 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- ebef5a437df0421d9bfe3c43462544a7 | "A Survey of Confidence Estimation and Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- ec308fcd6c8c4984976a1d7f0469af8e | "ConfidenceBench: Evaluating Confidence Calibration in Large Language Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2607.20526](https://doi.org/10.48550/arxiv.2607.20526), [link](https://arxiv.org/abs/2607.20526)
- ed15eaead55846aeaf7c0857d471abca | "It’s Complicated: The Relationship between User Trust, Model Accuracy and Explanations in AI" | excluded | OFF_TOPIC | [doi:10.1145/3495013](https://doi.org/10.1145/3495013)
- ed5d04969c9e4dd69aafdfd1dfe27d7c | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- ee4a53aaeba34bd68269576d3d896124 | "Different Facets of Verbalised Overconfidence: an Interpretability Study" | corroborative | BELOW_CUTOFF | [doi:10.48448/fmm4-qz93](https://doi.org/10.48448/fmm4-qz93), [link](https://arxiv.org/abs/2608.18106)
- f28f6591e9fa45b3aa7b526cad185acd | "Beyond Accuracy: The Role of Calibration in Self-Improving Large Language Models" | excluded | DUPLICATE | [doi:10.1109/bigdata66926.2025.11400862](https://doi.org/10.1109/bigdata66926.2025.11400862)
- f32abd9d7fc145749ce3a25d1137bbcb | "Aligning Large Multimodal Models with Factually Augmented RLHF" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.findings-acl.775](https://doi.org/10.18653/v1/2024.findings-acl.775)
- f3d0caa2feed4a98bd61143a11c06be7 | "Overconfidence and Calibration in Medical VQA: Empirical Findings and Hallucination-Aware Mitigation" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2604.02543](https://doi.org/10.48550/arxiv.2604.02543), [link](https://arxiv.org/abs/2604.02543)
- f4690c8e3f994d79b573c1d927ad3869 | "Just how sure are you? Improving Verbalized Uncertainty Calibration in Medical VQA" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2606.27023](https://doi.org/10.48550/arxiv.2606.27023), [link](https://arxiv.org/abs/2606.27023)
- f4a99e58bde44070aa3b4699c1590975 | "VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning" | excluded | DUPLICATE | [doi:10.18653/v1/2026.acl-long.2074](https://doi.org/10.18653/v1/2026.acl-long.2074)
- f697fe8c878c4d76ace6daa06baa0cc8 | "A Survey of Confidence Estimation and Calibration in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- f6a33d4ad657456fbd97a2e9eede57ae | "Uncertainty Quantification and Confidence Calibration in Large Language Models: A Survey" | excluded | DUPLICATE | [doi:10.1145/3711896.3736569](https://doi.org/10.1145/3711896.3736569)
- f6eadbd32125490aac3a98ba4e44de07 | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- f829f7f5882240549c531e593a76e75a | "An evaluation of estimative uncertainty in large language models" | excluded | DUPLICATE | [doi:10.1038/s44260-026-00070-6](https://doi.org/10.1038/s44260-026-00070-6)
- f83c523e841544adb6d37a7c4d573b7b | "Thermometer: Towards Universal Calibration for Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2403.08819](https://doi.org/10.48550/arxiv.2403.08819), [link](https://proceedings.mlr.press/v235/shen24c.html)
- f90d9476b997427ba59f6ce60b3b4a3d | "Uncertainty Quantification and Confidence Calibration in Large Language Models: A Survey" | excluded | DUPLICATE | [doi:10.1145/3711896.3736569](https://doi.org/10.1145/3711896.3736569)
- f94a33d056cf4aafb7452941407e12ed | "ConfidenceBench: Evaluating Confidence Calibration in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2607.20526](https://doi.org/10.48550/arxiv.2607.20526), [link](https://arxiv.org/abs/2607.20526)
- fa3d1445ff6d433995ab207a14425fea | "FireAct: Toward Language Agent Fine-tuning" | excluded | DUPLICATE | [doi:10.48550/arxiv.2310.05915](https://doi.org/10.48550/arxiv.2310.05915), [link](http://arxiv.org/abs/2310.05915)
- fb36a0cbacdc491584d866a4197b909c | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- fbe3a9209d954feaa3e728fede5ad747 | "Direct Confidence Alignment: Aligning Verbalized Confidence with Internal Confidence In Large Language Models" | excluded | DUPLICATE | [doi:10.48550/arxiv.2512.11998](https://doi.org/10.48550/arxiv.2512.11998), [link](http://arxiv.org/abs/2512.11998)
- fc77ffffef0a43ae8a53ad20da6cc1b0 | ""I'm Not Sure, But...": Examining the Impact of Large Language Models' Uncertainty Expression on User Reliance and Trust" | corroborative | BELOW_CUTOFF | [doi:10.1145/3630106.3658941](https://doi.org/10.1145/3630106.3658941)
- fd48aa7310ed4eac827c95060e49d273 | "On the Calibration of Large Language Models and Alignment" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2023.findings-emnlp.654](https://doi.org/10.18653/v1/2023.findings-emnlp.654)
- fd742d7ac7c14924a9cb212c39525d61 | "Uncertainty Communication by AI Assistants: The Effects on User Trust" | corroborative | BELOW_CUTOFF | [link](http://dspace.library.uu.nl/handle/1874/402326)
- fda368fd79a24ee7a05c1b351ac97268 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- fe48a7d24609401aa9c7f0a268c8adbf | "Wired for Overconfidence: A Mechanistic Perspective on Inflated Verbalized Confidence in LLMs" | excluded | DUPLICATE | [doi:10.48550/arxiv.2604.01457](https://doi.org/10.48550/arxiv.2604.01457), [link](https://arxiv.org/abs/2604.01457)
- ff204882ad534538bcb708ba3cf79224 | "ConfTuner: Training Large Language Models to Express Their Confidence Verbally" | corroborative | BELOW_CUTOFF | [doi:10.52202/085713-1783](https://doi.org/10.52202/085713-1783)

Retrieved: 230. Cited: 8. Excluded or de-prioritised: 222. Unaccounted: 0.

## Reproducibility

- Run id: 26630f83c1c08fd3
- Policy schema version: 1
- LLM mode: live
- Researcher model: claude-opus-5-5 (anthropic)
- Extractor-Evaluator model: claude-sonnet-5-5 (anthropic)
- Critic model: grok-4.7 (xai)
- Synthesizer model: claude-opus-5-5 (anthropic)

## References

Unique cited sources (8), corresponding to 11 evidence records. Each entry lists authors, year, title, venue, tier, DOI, link, and the evidence IDs that cite it.

1. Zana Buçinca; Maja Barbara Malaya; Krzysztof Z. Gajos (2021). *To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making*. Proceedings of the ACM on Human-Computer Interaction. Tier: T2. DOI: [10.1145/3449287](https://doi.org/10.1145/3449287). Link: <https://doi.org/10.1145/3449287>. Evidence IDs: id-0034, id-0064.

2. Shiye Cao; Anqi Liu; Chien‐Ming Huang (2024). *Designing for Appropriate Reliance: The Roles of AI Uncertainty Presentation, Initial User Decision, and User Demographics in AI-Assisted Decision-Making*. Proceedings of the ACM on Human-Computer Interaction. Tier: T2. DOI: [10.1145/3637318](https://doi.org/10.1145/3637318). Link: <https://doi.org/10.1145/3637318>. Evidence IDs: id-0044, id-0074.

3. Thomas Savage; John E. Wang; Robert J. Gallo; Abdessalem Boukil; Vishwesh Patel; Seyed Amir Ahmad Safavi‐Naini; Ali Soroush; Jonathan H. Chen (2024). *Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment*. Journal of the American Medical Informatics Association. Tier: T3. DOI: [10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254). Link: <https://doi.org/10.1093/jamia/ocae254>. Evidence IDs: id-0151.

4. Mark Steyvers; Heliodoro Tejeda; Aakriti Kumar; Catarina Belém; Sheer Karny; Xinyue Hu; Lukas William Mayer; Padhraic Smyth (2025). *What large language models know and what people think they know*. Nature Machine Intelligence. Tier: T2. DOI: [10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7). Link: <https://doi.org/10.1038/s42256-024-00976-7>. Evidence IDs: id-0038, id-0068.

5. Sander de Jong; Ville Paananen; Benjamin Tag; Niels van Berkel (2025). *Cognitive Forcing for Better Decision-Making: Reducing Overreliance on AI Systems Through Partial Explanations*. Proceedings of the ACM on Human-Computer Interaction. Tier: T2. DOI: [10.1145/3710946](https://doi.org/10.1145/3710946). Link: <https://doi.org/10.1145/3710946>. Evidence IDs: id-0065.

6. Rodrigo de Oliveira; Matthew Garber; James M. Gwinnutt; Emaan Rashidi; Jwu-Hsuan (Shantina) Hwang; William Gilmour; Jay Nanavati; Khaldoun Zine El Abidine; Christina DeFilippo Mack (2025). *A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing*. JAMIA Open. Tier: T2. DOI: [10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058). Link: <https://doi.org/10.1093/jamiaopen/ooaf058>. Evidence IDs: id-0152.

7. Prateek Chhikara (2025). *Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models*. Transactions on machine learning research. Tier: T3. DOI: [10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028). Link: <https://openreview.net/forum?id=lyaHnHDdZl>. Evidence IDs: id-0267.

8. Sebastian Daniel Boie; Florian Reis; Nicolas Frey; Elias Grünewald; Felix Balzer (2026). *Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering*. Journal of Medical Systems. Tier: T3. DOI: [10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0). Link: <https://doi.org/10.1007/s10916-026-02430-0>. Evidence IDs: id-0150.
