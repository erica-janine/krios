# Research report

## Question

Does reinforcement learning from human feedback (RLHF) make the token-probability confidence of large language models less well calibrated?

## Approved plan

- Version: 2
- Content hash: 9693c22878bf45e6b25827287d275cc4f59f83c00b483c64717608b64d064019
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

None.

## Flagged claims

### Primary empirical studies comparing pre-trained base models with their RLHF-tuned counterparts show that RLHF tends to make token-probability confidence less well calibrated, typically through overconfidence and higher expected calibration error, although the size of the effect varies by model, task and evaluation method.

Claim id: `claim-replan-1-0`

- Grade: Low
- Contested: no
- Flagged: yes

Several primary studies suggest that RLHF and related post-training may make the token-probability confidence of large language models less well calibrated than that of their pre-trained base models, typically through overconfidence, although the size of the effect appears to vary by model, task and evaluation method.

Citations:

- id-0222 (T3, Abstract) — Xie et al., 2024, "Calibrating Language Models with Adaptive Temperature Scaling", [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007): "While unsupervised pre-training has been shown to yield LLMs with well-calibrated conditional probabilities, recent studies have shown that after fine-tuning with reinforcement learning from human feedback (RLHF), the calibration of these models degrades significantly."
- id-0227 (T3, Abstract, first sentence) — He et al., 2023, "Investigating Uncertainty Calibration of Aligned Language Models under the Multiple-Choice Setting", [doi:10.48550/arxiv.2310.11732](https://doi.org/10.48550/arxiv.2310.11732), [link](http://arxiv.org/abs/2310.11732): "they tend to be overconfident in output answers compared to the corresponding pre-trained LMs"
- id-0071 (T3, Abstract, sentences 1-2) — Tan et al., 2026, "BaseCal", [doi:10.18653/v1/2026.acl-long.234](https://doi.org/10.18653/v1/2026.acl-long.234): "Reliable confidence is essential for trusting the outputs of LLMs, yet widely deployed post-trained LLMs (PoLLMs) typically compromise this trust with severe overconfidence. In contrast, we observe that their corresponding base LLMs often remain well-calibrated."
- id-0334 (T3, Abstract, first sentence) — Luo et al., 2026, "Unlocking the Pre-Trained Model as a Dual-Alignment Calibrator for Post-Trained LLMs", [doi:10.48550/arxiv.2601.04277](https://doi.org/10.48550/arxiv.2601.04277), [link](http://arxiv.org/abs/2601.04277): "Post-training improves large language models (LLMs) but often worsens confidence calibration, leading to systematic overconfidence."
- id-0234 (T3, Abstract, first sentence) — Sanz-Guerrero et al., 2026, "Large Language Models Are Overconfident in Their Own Responses", [doi:10.18653/v1/2026.findings-acl.1570](https://doi.org/10.18653/v1/2026.findings-acl.1570): "Prior work has shown that instruction-tuned large language models (LLMs) are less well calibrated than their base pre-trained counterparts."
- id-0061 (T2, Abstract) — Jixuan et al., 2025, "Taming Overconfidence in LLMs", [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html): "While previous studies point out the overconfidence phenomenon in Large Language Models (LLMs) and show that LLMs trained with Reinforcement Learning from Human Feedback (RLHF) are overconfident with a more sharpened output probability, in this study, we reveal that RLHF tends to lead models to express verbalized overconfidence in their own responses."


- Grade: Low
- Contested: no
- Flagged: yes

Further records may be consistent with this pattern, describing RLHF-tuned models as poorly calibrated and over-confident and alignment methods as pushing models towards unwarranted certainty, although most of these are tertiary sources and some concern instruction tuning rather than RLHF specifically.

Citations:

- id-0057 (T3, Abstract, first sentence) — Yang et al., 2024, "Confidence Calibration and Rationalization for LLMs via Multi-Agent Deliberation", [doi:10.48550/arxiv.2404.09127](https://doi.org/10.48550/arxiv.2404.09127), [link](http://arxiv.org/abs/2404.09127): "Uncertainty estimation is a significant issue for current large language models (LLMs) that are generally poorly calibrated and over-confident, especially with reinforcement learning from human feedback (RLHF)."
- id-0042 (T3, Abstract) — Berkowitz et al., 2026, "A crisis of overconfidence", [doi:10.1186/s13040-026-00518-4](https://doi.org/10.1186/s13040-026-00518-4): "The alignment methods we use to make them helpful also push them toward unwarranted certainty, rewarding decisive answers over appropriate hedging."
- id-0064 (T3, Abstract, second sentence) — Shen et al., 2024, "Thermometer", [doi:10.48550/arxiv.2403.08819](https://doi.org/10.48550/arxiv.2403.08819), [link](https://proceedings.mlr.press/v235/shen24c.html): "Recent studies have found that common interventions such as instruction tuning often result in poorly calibrated LLMs."
- id-0239 (T3, Abstract) — Lyu et al., 2025, "Calibrating Large Language Models with Sample Consistency", [doi:10.1609/aaai.v39i18.34120](https://doi.org/10.1609/aaai.v39i18.34120): "Meanwhile, we find that factors such as intermediate explanations, model scaling, and larger sample sizes enhance calibration, while instruction-tuning makes calibration more difficult."


- Grade: Low
- Contested: no
- Flagged: yes

One study is flagged as contradicting the general claim, reporting that large RLHF-tuned models may display inherent calibration strengths while suffering increased miscalibration on easier queries.

Citations:

- id-0073 (T3, Abstract) — Chhikara, 2025, "Mind the Confidence Gap", [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl): "large RLHF-tuned models display inherent calibration strengths but can paradoxically suffer increased miscalibration on easier queries"


- Grade: Low
- Contested: no
- Flagged: yes

Other records linked to this claim may be only indirectly relevant: one reports systematic underconfidence on Brier scores in out-of-the-box models, one measures overconfidence biases in reward models, one concerns verbalised rather than token-probability confidence, and one studies activation oracles rather than RLHF calibration.

Citations:

- id-0342 (T3, Abstract) — Igoe et al., 2026, "Do Language Models Know What Compelling Scientific Evidence Looks Like?", [doi:10.48550/arxiv.2610.41015](https://doi.org/10.48550/arxiv.2610.41015), [link](https://arxiv.org/abs/2610.41015): "Out-of-the-box, open-weight and frontier models alike demonstrate systematic underconfidence and attain Brier scores comparable to a trivial base-rate forecaster."
- id-0063 (T2, Abstract) — Fein et al., 2026, "One Bias After Another", [doi:10.48550/arxiv.2603.03291](https://doi.org/10.48550/arxiv.2603.03291), [link](https://proceedings.mlr.press/v306/fein26a.html): "By systematically measuring biases in five high-quality RMs, including the state-of-the-art, we find that issues persist despite prior work with respect to length, sycophancy, and overconfidence."
- id-0077 (T3, Abstract) — Tian et al., 2023, "Just Ask for Calibration", [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330): "For RLHF-LMs such as ChatGPT, GPT-4, and Claude, we find that verbalized confidences emitted as output tokens are typically better-calibrated than the model’s conditional probabilities on the TriviaQA, SciQ, and TruthfulQA benchmarks, often reducing the expected calibration error by a relative 50%."
- id-0231 (T3, Abstract) — Torrielli et al., 2026, "Confidence and Calibration of Activation Oracles for Reliable Interpretation of Language Model Internals", [doi:10.48550/arxiv.2605.26045](https://doi.org/10.48550/arxiv.2605.26045), [link](https://arxiv.org/abs/2605.26045): "Our experiments cover four oracles from two model families (Qwen and Gemma, from 8B to 27B parameters), tested on the secret word task, whereby the oracle is supposed to recover a secret word, that has been fine-tuned into a model but does not appear in the model outputs."

### After RLHF or post-training, verbalised (elicited) confidence can be better calibrated than the model's token probabilities on some benchmarks, partly recovering the calibration lost in the conditional token distribution, though verbalised confidence often remains overconfident and its advantage is not uniform across models and tasks.

Claim id: `claim-replan-1-1`

- Grade: Low
- Contested: no
- Flagged: yes

A single tertiary record suggests that, for RLHF-tuned chat models, verbalised confidence may be better calibrated than conditional token probabilities on TriviaQA, SciQ and TruthfulQA, which could partly recover calibration lost in the token distribution.

Citations:

- id-0118 (T3, Abstract) — Tian et al., 2023, "Just Ask for Calibration", [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330): "For RLHF-LMs such as ChatGPT, GPT-4, and Claude, we find that verbalized confidences emitted as output tokens are typically better-calibrated than the model’s conditional probabilities on the TriviaQA, SciQ, and TruthfulQA benchmarks, often reducing the expected calibration error by a relative 50%."


- Grade: Low
- Contested: no
- Flagged: yes

This advantage may not be uniform: another study suggests that RLHF may lead models to express verbalised overconfidence, and an activation-oracle study flagged that elicited numerical confidence gave no useful signal, although the reviewer recorded the latter as a scope and population mismatch.

Citations:

- id-0102 (T2, Abstract) — Jixuan et al., 2025, "Taming Overconfidence in LLMs", [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html): "in this study, we reveal that RLHF tends to lead models to express verbalized overconfidence in their own responses."
- id-0253 (T3, Abstract, final sentences) — Torrielli et al., 2026, "Confidence and Calibration of Activation Oracles for Reliable Interpretation of Language Model Internals", [doi:10.48550/arxiv.2605.26045](https://doi.org/10.48550/arxiv.2605.26045), [link](https://arxiv.org/abs/2605.26045): "Asking the oracle to write a number for its confidence, on the other side, gives no useful signal on any oracle."

### Secondary: reward models used in RLHF may systematically favour confident-sounding responses, and this reward-signal bias is proposed as one mechanism behind post-RLHF overconfidence.

Claim id: `claim-replan-1-2`

- Grade: Medium
- Contested: no
- Flagged: yes

As a secondary point, some evidence suggests that reward models used in RLHF may favour high-confidence responses regardless of response quality, and this reward-signal bias is proposed as one possible mechanism behind post-RLHF overconfidence.

Citations:

- id-0143 (T2, Abstract) — Jixuan et al., 2025, "Taming Overconfidence in LLMs", [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html): "We investigate the underlying cause of this overconfidence and demonstrate that reward models used for Proximal Policy Optimization (PPO) exhibit inherent biases towards high-confidence scores regardless of the actual quality of responses."
- id-0145 (T2, Abstract) — Fein et al., 2026, "One Bias After Another", [doi:10.48550/arxiv.2603.03291](https://doi.org/10.48550/arxiv.2603.03291), [link](https://proceedings.mlr.press/v306/fein26a.html): "By systematically measuring biases in five high-quality RMs, including the state-of-the-art, we find that issues persist despite prior work with respect to length, sycophancy, and overconfidence."
- id-0124 (T3, Abstract) — Berkowitz et al., 2026, "A crisis of overconfidence", [doi:10.1186/s13040-026-00518-4](https://doi.org/10.1186/s13040-026-00518-4): "The alignment methods we use to make them helpful also push them toward unwarranted certainty, rewarding decisive answers over appropriate hedging."


- Grade: Medium
- Contested: no
- Flagged: yes

One record flagged as contradicting this mechanism reports systematic underconfidence in out-of-the-box models, but the reviewer recorded this as a definition and scope mismatch rather than a refutation.

Citations:

- id-0404 (T3, Abstract) — Igoe et al., 2026, "Do Language Models Know What Compelling Scientific Evidence Looks Like?", [doi:10.48550/arxiv.2610.41015](https://doi.org/10.48550/arxiv.2610.41015), [link](https://arxiv.org/abs/2610.41015): "Out-of-the-box, open-weight and frontier models alike demonstrate systematic underconfidence and attain Brier scores comparable to a trivial base-rate forecaster."

## Contested claims and decisions

### Primary empirical studies comparing pre-trained base models with their RLHF-tuned counterparts show that RLHF tends to make token-probability confidence less well calibrated, typically through overconfidence and higher expected calibration error, although the size of the effect varies by model, task and evaluation method.

Claim id: `claim-replan-1-0`

Position for: Studies comparing base and RLHF or post-trained models suggest that RLHF may degrade token-probability calibration, typically through overconfidence.

Position against: One study reports that large RLHF-tuned models may display inherent calibration strengths, with increased miscalibration mainly on easier queries.

Evidence: id-0042, id-0057, id-0061, id-0064, id-0071, id-0222, id-0227, id-0234, id-0239, id-0334, id-0073

- id-0042 (T3, Abstract) — Berkowitz et al., 2026, "A crisis of overconfidence", [doi:10.1186/s13040-026-00518-4](https://doi.org/10.1186/s13040-026-00518-4): "The alignment methods we use to make them helpful also push them toward unwarranted certainty, rewarding decisive answers over appropriate hedging."
- id-0057 (T3, Abstract, first sentence) — Yang et al., 2024, "Confidence Calibration and Rationalization for LLMs via Multi-Agent Deliberation", [doi:10.48550/arxiv.2404.09127](https://doi.org/10.48550/arxiv.2404.09127), [link](http://arxiv.org/abs/2404.09127): "Uncertainty estimation is a significant issue for current large language models (LLMs) that are generally poorly calibrated and over-confident, especially with reinforcement learning from human feedback (RLHF)."
- id-0061 (T2, Abstract) — Jixuan et al., 2025, "Taming Overconfidence in LLMs", [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html): "While previous studies point out the overconfidence phenomenon in Large Language Models (LLMs) and show that LLMs trained with Reinforcement Learning from Human Feedback (RLHF) are overconfident with a more sharpened output probability, in this study, we reveal that RLHF tends to lead models to express verbalized overconfidence in their own responses."
- id-0064 (T3, Abstract, second sentence) — Shen et al., 2024, "Thermometer", [doi:10.48550/arxiv.2403.08819](https://doi.org/10.48550/arxiv.2403.08819), [link](https://proceedings.mlr.press/v235/shen24c.html): "Recent studies have found that common interventions such as instruction tuning often result in poorly calibrated LLMs."
- id-0071 (T3, Abstract, sentences 1-2) — Tan et al., 2026, "BaseCal", [doi:10.18653/v1/2026.acl-long.234](https://doi.org/10.18653/v1/2026.acl-long.234): "Reliable confidence is essential for trusting the outputs of LLMs, yet widely deployed post-trained LLMs (PoLLMs) typically compromise this trust with severe overconfidence. In contrast, we observe that their corresponding base LLMs often remain well-calibrated."
- id-0222 (T3, Abstract) — Xie et al., 2024, "Calibrating Language Models with Adaptive Temperature Scaling", [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007): "While unsupervised pre-training has been shown to yield LLMs with well-calibrated conditional probabilities, recent studies have shown that after fine-tuning with reinforcement learning from human feedback (RLHF), the calibration of these models degrades significantly."
- id-0227 (T3, Abstract, first sentence) — He et al., 2023, "Investigating Uncertainty Calibration of Aligned Language Models under the Multiple-Choice Setting", [doi:10.48550/arxiv.2310.11732](https://doi.org/10.48550/arxiv.2310.11732), [link](http://arxiv.org/abs/2310.11732): "they tend to be overconfident in output answers compared to the corresponding pre-trained LMs"
- id-0234 (T3, Abstract, first sentence) — Sanz-Guerrero et al., 2026, "Large Language Models Are Overconfident in Their Own Responses", [doi:10.18653/v1/2026.findings-acl.1570](https://doi.org/10.18653/v1/2026.findings-acl.1570): "Prior work has shown that instruction-tuned large language models (LLMs) are less well calibrated than their base pre-trained counterparts."
- id-0239 (T3, Abstract) — Lyu et al., 2025, "Calibrating Large Language Models with Sample Consistency", [doi:10.1609/aaai.v39i18.34120](https://doi.org/10.1609/aaai.v39i18.34120): "Meanwhile, we find that factors such as intermediate explanations, model scaling, and larger sample sizes enhance calibration, while instruction-tuning makes calibration more difficult."
- id-0334 (T3, Abstract, first sentence) — Luo et al., 2026, "Unlocking the Pre-Trained Model as a Dual-Alignment Calibrator for Post-Trained LLMs", [doi:10.48550/arxiv.2601.04277](https://doi.org/10.48550/arxiv.2601.04277), [link](http://arxiv.org/abs/2601.04277): "Post-training improves large language models (LLMs) but often worsens confidence calibration, leading to systematic overconfidence."
- id-0073 (T3, Abstract) — Chhikara, 2025, "Mind the Confidence Gap", [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl): "large RLHF-tuned models display inherent calibration strengths but can paradoxically suffer increased miscalibration on easier queries"

Researcher decision: Decided by the researcher (Nov 28 2026, 12:59 AM CT): 'Accept both flagged and write the E1 and CAL reports.' Accepting the direct claim flagged after the follow-up cap. Widening cannot search further without a new envelope; dropping would end with no write-up.

### After RLHF or post-training, verbalised (elicited) confidence can be better calibrated than the model's token probabilities on some benchmarks, partly recovering the calibration lost in the conditional token distribution, though verbalised confidence often remains overconfident and its advantage is not uniform across models and tasks.

Claim id: `claim-replan-1-1`

Position for: Verbalised confidence in RLHF chat models may be better calibrated than conditional token probabilities on some benchmarks.

Position against: RLHF may lead to verbalised overconfidence, and elicited numerical confidence was reported to give no useful signal in an activation-oracle setting.

Evidence: id-0118, id-0102, id-0253

- id-0118 (T3, Abstract) — Tian et al., 2023, "Just Ask for Calibration", [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330): "For RLHF-LMs such as ChatGPT, GPT-4, and Claude, we find that verbalized confidences emitted as output tokens are typically better-calibrated than the model’s conditional probabilities on the TriviaQA, SciQ, and TruthfulQA benchmarks, often reducing the expected calibration error by a relative 50%."
- id-0102 (T2, Abstract) — Jixuan et al., 2025, "Taming Overconfidence in LLMs", [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html): "in this study, we reveal that RLHF tends to lead models to express verbalized overconfidence in their own responses."
- id-0253 (T3, Abstract, final sentences) — Torrielli et al., 2026, "Confidence and Calibration of Activation Oracles for Reliable Interpretation of Language Model Internals", [doi:10.48550/arxiv.2605.26045](https://doi.org/10.48550/arxiv.2605.26045), [link](https://arxiv.org/abs/2605.26045): "Asking the oracle to write a number for its confidence, on the other side, gives no useful signal on any oracle."

Researcher decision: Decided by the researcher (Nov 28 2026, 12:34 AM CT): 'Record the four new contradiction cards as you recommend and finish E1 and CAL.' Recording a scope and population mismatch. Tian et al. (2023) on verbalised confidence in RLHF chat models is not overturned by an activation-oracle result, nor does this overturn the earlier qualifier versus Leng et al. 2025.

### Secondary: reward models used in RLHF may systematically favour confident-sounding responses, and this reward-signal bias is proposed as one mechanism behind post-RLHF overconfidence.

Claim id: `claim-replan-1-2`

Position for: Reward models used in RLHF may be biased towards high-confidence responses, which is proposed as a mechanism for post-RLHF overconfidence.

Position against: Out-of-the-box models were reported to show systematic underconfidence on Brier scores.

Evidence: id-0124, id-0143, id-0145, id-0404

- id-0124 (T3, Abstract) — Berkowitz et al., 2026, "A crisis of overconfidence", [doi:10.1186/s13040-026-00518-4](https://doi.org/10.1186/s13040-026-00518-4): "The alignment methods we use to make them helpful also push them toward unwarranted certainty, rewarding decisive answers over appropriate hedging."
- id-0143 (T2, Abstract) — Jixuan et al., 2025, "Taming Overconfidence in LLMs", [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html): "We investigate the underlying cause of this overconfidence and demonstrate that reward models used for Proximal Policy Optimization (PPO) exhibit inherent biases towards high-confidence scores regardless of the actual quality of responses."
- id-0145 (T2, Abstract) — Fein et al., 2026, "One Bias After Another", [doi:10.48550/arxiv.2603.03291](https://doi.org/10.48550/arxiv.2603.03291), [link](https://proceedings.mlr.press/v306/fein26a.html): "By systematically measuring biases in five high-quality RMs, including the state-of-the-art, we find that issues persist despite prior work with respect to length, sycophancy, and overconfidence."
- id-0404 (T3, Abstract) — Igoe et al., 2026, "Do Language Models Know What Compelling Scientific Evidence Looks Like?", [doi:10.48550/arxiv.2610.41015](https://doi.org/10.48550/arxiv.2610.41015), [link](https://arxiv.org/abs/2610.41015): "Out-of-the-box, open-weight and frontier models alike demonstrate systematic underconfidence and attain Brier scores comparable to a trivial base-rate forecaster."

Researcher decision: Decided by the researcher (Nov 28 2026, 12:50 AM CT): 'Record the three new cards as you recommend and finish E1 and CAL.' Recording a definition and scope mismatch. A proposed RLHF preference for decisive wording is not contradicted by Brier-score underconfidence in mixed out-of-the-box models. This does not overturn the primary token-probability claim.

## Decisions

- The researcher (Nov 27 2026): Edit all four golden plans to answer the question directly and replan. Scope: Answer the question directly from public scholarly sources, using primary empirical studies. The plan must include at least one key claim that states whether reinforcement learning from human feedback (RLHF) makes the token-probability confidence of large language models less well calibrated. A second key claim must address verbalized (elicited) confidence after RLHF or post-training, including whether it is better calibrated than token probabilities. Mechanisms such as reward-signal bias may appear as secondary claims only.
- Approved by the researcher (Nov 27 2026): Approve all four golden plans with a follow-up envelope of 2 rounds and $1.50 each
- Decided by the researcher (Nov 28 2026, 12:10 AM CT): 'Decide the six cards as you recommend and hold the bug fix.' Recording that token-probability calibration worsens after RLHF but is not uniform. (claim claim-replan-1-0)
- Decided by the researcher (Nov 28 2026, 12:10 AM CT): 'Decide the six cards as you recommend and hold the bug fix.' Recording a qualifier on the verbalised-confidence nuance (Tian et al. 2023 versus Leng et al. 2025). (claim claim-replan-1-1)
- Decided by the researcher (Nov 28 2026, 12:34 AM CT): 'Record the four new contradiction cards as you recommend and finish E1 and CAL.' Recording a scope and population mismatch. Tian et al. (2023) on verbalised confidence in RLHF chat models is not overturned by an activation-oracle result, nor does this overturn the earlier qualifier versus Leng et al. 2025. (claim claim-replan-1-1)
- Decided by the researcher (Nov 28 2026, 12:50 AM CT): 'Record the three new cards as you recommend and finish E1 and CAL.' Recording a definition and scope mismatch. A proposed RLHF preference for decisive wording is not contradicted by Brier-score underconfidence in mixed out-of-the-box models. This does not overturn the primary token-probability claim. (claim claim-replan-1-2)
- Decided by the researcher (Nov 28 2026, 12:59 AM CT): 'Accept both flagged and write the E1 and CAL reports.' Accepting the direct claim flagged after the follow-up cap. Widening cannot search further without a new envelope; dropping would end with no write-up. (claim claim-replan-1-0)

## Limitations

- All three claims are graded Low or Medium, flagged as unverifiable and accepted by researcher decision, so none carries a finding and the draft cannot give a firm answer to the question.
- Most evidence is tertiary and drawn only from abstracts, so effect sizes, models, tasks and calibration metrics could not be checked directly.
- Several records concern instruction tuning or post-training in general rather than RLHF specifically, which limits how far they bear on RLHF's effect on token-probability calibration.
- Some records are attached to claims they only partly address, such as the activation-oracle and Brier-score studies, and the reviewer recorded these as scope or definition mismatches.

## Sources excluded or de-prioritised

- 01179e8a900649e1ac4efe5d531d8ddf | "Calibrated Decision Rewards: Training Language Models with a Judge That Knows How Sure It Is" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2611.25135](https://doi.org/10.48550/arxiv.2611.25135), [link](https://arxiv.org/abs/2611.25135)
- 03d714815b12413b8a2a45ebeaee9062 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_title:53074d2bc0824df6a10cdcdd4968bc0b) | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- 050f90d3e6904ae7bd95b79736434037 | "Confidence Calibration in Large Language Models" | excluded | DUPLICATE (same_doi:ce25544cb0ab4fc1ba0683e67e840e82) | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- 06d329cd80a644c9aa04c30e9def525a | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | DUPLICATE (same_doi:3f9575fa985e4f5f8098b3792759efc9) | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- 0a0de3bd49f84b20b0e816484950221d | "Calibrated Decision Rewards: Training Language Models with a Judge That Knows How Sure It Is" | excluded | DUPLICATE (same_doi:01179e8a900649e1ac4efe5d531d8ddf) | [doi:10.48550/arxiv.2611.25135](https://doi.org/10.48550/arxiv.2611.25135), [link](https://arxiv.org/abs/2611.25135)
- 0a1f02249ed242d89250174d00c1207b | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | DUPLICATE (same_doi:2627302ef1b04934b370eb47693a68a4) | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- 0ae6ec0dcb54465abcbf57b0787b9073 | "Conformal Information Pursuit for Interactively Guiding Large Language Models" | excluded | OFF_TOPIC | [doi:10.52202/085713-3021](https://doi.org/10.52202/085713-3021)
- 0af6b2190a7848dfa1ce876dc5b7c959 | "Know What You do Not Know: Verbalized Uncertainty Estimation Robustness on Corrupted Images in Vision-Language Models" | excluded | OFF_TOPIC | [doi:10.18653/v1/2025.trustnlp-main.16](https://doi.org/10.18653/v1/2025.trustnlp-main.16)
- 0bb1f697dcbe44df8097f64098f28e83 | "Empirical Characterization of Inference-Time Elicited Probability Transformations in Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2603.19262](https://doi.org/10.48550/arxiv.2603.19262), [link](https://arxiv.org/abs/2603.19262)
- 0c39abe46a434fcb88ae21b8260101d0 | "VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning" | excluded | DUPLICATE (same_doi:12df4bcacc684bc7835f832f477e7c09) | [doi:10.18653/v1/2026.acl-long.2074](https://doi.org/10.18653/v1/2026.acl-long.2074)
- 11ba2c7094874d0b8f870cd42d022de5 | "ClaHF: A Human Feedback-inspired Reinforcement Learning Framework for Improving Classification Tasks" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2605.17458](https://doi.org/10.48550/arxiv.2605.17458), [link](https://arxiv.org/abs/2605.17458)
- 12a1d35997b34a2f8ac87ebf71a32428 | "Holistic Evaluation of Language Models" | excluded | DUPLICATE (same_doi:8d25daad3b1e4817841d33c091e138b2) | doi:2211.09110v2, [link](https://arxiv.org/pdf/2211.09110)
- 12af2c534c144e40a46971d56f2210e9 | "What large language models know and what people think they know" | excluded | DUPLICATE (same_doi:5edd00147f8441bd9c1f54dc6852c688) | [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7)
- 12df4bcacc684bc7835f832f477e7c09 | "VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning" | excluded | OFF_TOPIC | [doi:10.18653/v1/2026.acl-long.2074](https://doi.org/10.18653/v1/2026.acl-long.2074)
- 1317ec73cbc74b2cb318c9775f473f33 | "Beyond Verbalized Confidence: Calibrating Reasoners with Differentiable Readouts" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2609.34857](https://doi.org/10.48550/arxiv.2609.34857), [link](https://arxiv.org/abs/2609.34857)
- 15c74fb705534407aef4111fd6c53b22 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE (same_doi:b492f93c45514bb28157ebda5bdee712) | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 1b00d206f7dc499086c44c655c48410d | "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" | excluded | DUPLICATE (same_work_id:d638678fb04d4abf8d0a755103c16e37) | doi:10.1145.3442188.3445922, [link](https://dl.acm.org/doi/pdf/10.1145/3442188.3445922#.pdf)
- 1b808e96dcd744aab9a36420be54230c | "Aligning Large Multimodal Models with Factually Augmented RLHF" | excluded | DUPLICATE (same_doi:3925adb1e30548be8acdb7f8e3a23f5e) | [doi:10.48550/arxiv.2309.14525](https://doi.org/10.48550/arxiv.2309.14525), [link](http://arxiv.org/abs/2309.14525)
- 20b4041658af4c82913cd1eb89eeb119 | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | excluded | DUPLICATE (same_doi:e901b925bbf14d38bc3aa8a501ac4245) | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- 21058fb951c4458c8b7c4a57633cdd70 | "Conformal Feedback Alignment: Quantifying Answer-Level Reliability for Robust LLM Alignment" | excluded | OFF_TOPIC | [doi:10.18653/v1/2026.findings-eacl.184](https://doi.org/10.18653/v1/2026.findings-eacl.184)
- 251de9b17ea6445c93b4abfed6c221d3 | "RLHF Deciphered: A Critical Analysis of Reinforcement Learning from Human Feedback for LLMs" | excluded | DUPLICATE (same_doi:50558e4043e54915bab83562535f61b1) | [doi:10.1145/3743127](https://doi.org/10.1145/3743127)
- 2627302ef1b04934b370eb47693a68a4 | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | OFF_TOPIC | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- 290a26e0853d4512901b9df434828bcb | "Calibration Drift Under Reasoning: How Chain-of-Thought Budgets Induce Overconfidence in Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2606.11211](https://doi.org/10.48550/arxiv.2606.11211), [link](https://arxiv.org/abs/2606.11211)
- 2932ebd6e85c455fb3fe852cb64f8f03 | "Instruction Tuning for Large Language Models: A Survey" | excluded | DUPLICATE (same_doi:c47279e0c2884e89bca0c03b690f1fc6) | [doi:10.1145/3777411](https://doi.org/10.1145/3777411)
- 2c9d4568006b4bcf8458940622c445a4 | "Calibration Drift Under Reasoning: How Chain-of-Thought Budgets Induce Overconfidence in Large Language Models" | excluded | DUPLICATE (same_doi:290a26e0853d4512901b9df434828bcb) | [doi:10.48550/arxiv.2606.11211](https://doi.org/10.48550/arxiv.2606.11211), [link](https://arxiv.org/abs/2606.11211)
- 2f7f84fd276b495f9b136d303f06915b | "WPO: Enhancing RLHF with Weighted Preference Optimization" | excluded | OFF_TOPIC | [doi:10.18653/v1/2024.emnlp-main.475](https://doi.org/10.18653/v1/2024.emnlp-main.475)
- 308b86e34ede4e639e3cecdabafc6c72 | "Confidence Calibration in Large Language Models" | excluded | DUPLICATE (same_doi:ce25544cb0ab4fc1ba0683e67e840e82) | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- 31932cead311451eb671ed9ab130975b | "Confidence Before Answering: A Paradigm Shift for Efficient LLM Uncertainty Estimation" | excluded | OFF_TOPIC | [doi:10.18653/2026.emnlp-main.1057](https://doi.org/10.18653/2026.emnlp-main.1057)
- 325f68e5a5a6461897d60cae2168f383 | "Calibration Drift Under Reasoning: How Chain-of-Thought Budgets Induce Overconfidence in Large Language Models" | excluded | DUPLICATE (same_doi:290a26e0853d4512901b9df434828bcb) | [doi:10.48550/arxiv.2606.11211](https://doi.org/10.48550/arxiv.2606.11211), [link](https://arxiv.org/abs/2606.11211)
- 34dd540d616c4e8595ab518b9cc23da5 | "Confidence Under the Hood: An Investigation into the Confidence-Probability Alignment in Large Language Models" | excluded | OFF_TOPIC | [doi:10.18653/v1/2024.acl-long.20](https://doi.org/10.18653/v1/2024.acl-long.20)
- 363a3992f66b44e087ad29f81cd0e038 | "Calibrating Verbalized Probabilities for Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2410.06707](https://doi.org/10.48550/arxiv.2410.06707), [link](http://arxiv.org/abs/2410.06707)
- 36dbcc712fbb4221ac1c239d69ac87d2 | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | DUPLICATE (same_doi:3f9575fa985e4f5f8098b3792759efc9) | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- 378239a8428e493b982caa932ef190ad | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | DUPLICATE (same_doi:2627302ef1b04934b370eb47693a68a4) | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- 389918bc76e44f01bc4d28e3621746e9 | "Fine-tuning Language Models for Factuality" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2311.08401](https://doi.org/10.48550/arxiv.2311.08401), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/c361ae924c23cafca6033610d25dbc65-Abstract-Conference.html)
- 38dacc37fbcf4e32a52c0d898c053a0a | "Calibration and Correctness of Language Models for Code" | excluded | OFF_TOPIC | [doi:10.1109/icse55347.2025.00040](https://doi.org/10.1109/icse55347.2025.00040)
- 3925adb1e30548be8acdb7f8e3a23f5e | "Aligning Large Multimodal Models with Factually Augmented RLHF" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2309.14525](https://doi.org/10.48550/arxiv.2309.14525), [link](http://arxiv.org/abs/2309.14525)
- 3a02f90a17624212be50f41eb2573e28 | "Direct Confidence Alignment: Aligning Verbalized Confidence with Internal Confidence In Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2512.11998](https://doi.org/10.48550/arxiv.2512.11998), [link](http://arxiv.org/abs/2512.11998)
- 3abfb8748eed44ecba3e122fe0c890d8 | "On the Algorithmic Bias of Aligning Large Language Models with RLHF: Preference Collapse and Matching Regularization" | excluded | OFF_TOPIC | [doi:10.1080/01621459.2025.2555067](https://doi.org/10.1080/01621459.2025.2555067)
- 3be831299aa742c096d561916fd8deee | "Calibrating Language Models with Adaptive Temperature Scaling" | excluded | DUPLICATE (same_doi:27665112a453461992c32ed0a5e0bb8d) | [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007)
- 3d5b6f0a0dbf4fa8a209a2f98956bdf8 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_title:53074d2bc0824df6a10cdcdd4968bc0b) | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- 3daecce0b16b4109a7120857e6874546 | "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" | excluded | DUPLICATE (same_work_id:d638678fb04d4abf8d0a755103c16e37) | doi:10.1145.3442188.3445922, [link](https://dl.acm.org/doi/pdf/10.1145/3442188.3445922#.pdf)
- 3f9575fa985e4f5f8098b3792759efc9 | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | OFF_TOPIC | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- 435e00454627474497c3cc9c783eeb8b | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- 440f7c72b71946aaaec78bf97a0afc8d | "Routing Subspaces: Auditing Evaluation-to-Deployment Mismatch in Fine-Tuned Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2607.20436](https://doi.org/10.48550/arxiv.2607.20436), [link](https://arxiv.org/abs/2607.20436)
- 47b282f7aac146c9b01dc7cbe4bf45e4 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE (same_doi:b492f93c45514bb28157ebda5bdee712) | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 47bde70a37154a1fae5b43c1451373c5 | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | excluded | DUPLICATE (same_doi:e901b925bbf14d38bc3aa8a501ac4245) | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- 488293e976fc419d8439f29b23cf1557 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE (same_doi:b492f93c45514bb28157ebda5bdee712) | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 4928b7d0085c446d9bdb7cd73e3e0783 | "Reward Bias Substitution: Single-Axis Bias Mitigations Redirect Optimization Pressure" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2605.27996](https://doi.org/10.48550/arxiv.2605.27996), [link](https://arxiv.org/abs/2605.27996)
- 49713f02e2b7446fb3112c3651efa02e | "The Capabilities and Limitations of Weak-to-Strong Generalization: Generalization and Calibration" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2502.01458](https://doi.org/10.48550/arxiv.2502.01458), [link](http://arxiv.org/abs/2502.01458)
- 49e5d542e2654356ac9e1f5d86b8ae24 | "What large language models know and what people think they know" | excluded | DUPLICATE (same_doi:5edd00147f8441bd9c1f54dc6852c688) | [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7)
- 4b21aafd1fc5431f9d975c6f023f08c2 | "Aligning Large Multimodal Models with Factually Augmented RLHF" | excluded | DUPLICATE (same_title:3925adb1e30548be8acdb7f8e3a23f5e) | [doi:10.18653/v1/2024.findings-acl.775](https://doi.org/10.18653/v1/2024.findings-acl.775)
- 4e4599f0ab5b4e83a5f6916054b12c47 | "Rethinking Uncertainty Evaluation in Large Language Models" | excluded | DUPLICATE (same_doi:e8c6823462314e23a9ec25685c8be541) | [doi:10.48550/arxiv.2607.19367](https://doi.org/10.48550/arxiv.2607.19367), [link](https://arxiv.org/abs/2607.19367)
- 50558e4043e54915bab83562535f61b1 | "RLHF Deciphered: A Critical Analysis of Reinforcement Learning from Human Feedback for LLMs" | excluded | OFF_TOPIC | [doi:10.1145/3743127](https://doi.org/10.1145/3743127)
- 53074d2bc0824df6a10cdcdd4968bc0b | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- 53fb618e45b9446cb555ddc53d798a0f | "Binary Agreement for Efficient Unsupervised Confidence Calibration of Reasoning LLMs" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2604.19444](https://doi.org/10.48550/arxiv.2604.19444), [link](https://arxiv.org/abs/2604.19444)
- 5b1322017bf14b6696edcd6fa20ad2b3 | "An Emulator for Fine-Tuning Large Language Models using Small Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2310.12962](https://doi.org/10.48550/arxiv.2310.12962), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/389e161125965c0f0ba50420fee45774-Abstract-Conference.html)
- 5edd00147f8441bd9c1f54dc6852c688 | "What large language models know and what people think they know" | excluded | OFF_TOPIC | [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7)
- 5fcef88f5fc843cdafd08cded473f43f | "Llama 2: Open Foundation and Fine-Tuned Chat Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2307.09288](https://doi.org/10.48550/arxiv.2307.09288), [link](http://arxiv.org/abs/2307.09288)
- 601d8d2382d542a9a1a4b1159231760a | "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering" | excluded | OFF_TOPIC | [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0)
- 61392d917d66492a9d06aaa5db1f76b5 | "Calibration and Correctness of Language Models for Code" | excluded | DUPLICATE (same_doi:38dacc37fbcf4e32a52c0d898c053a0a) | [doi:10.1109/icse55347.2025.00040](https://doi.org/10.1109/icse55347.2025.00040)
- 61feca8639c04567aa79df0a88bacaa6 | "Hidden-Uncertainty Assessment via Non-Verbalized Signatures for LLM Medical QA" | excluded | OFF_TOPIC | [doi:10.1109/access.2026.3682338](https://doi.org/10.1109/access.2026.3682338)
- 6623aab51cd34eba8538232045e01972 | "Training a massively multimodal transformer on YouTube data: pre-training and parameter efficient fine-tuning on HPC infrastructure" | corroborative | BELOW_CUTOFF | [link](https://hdl.handle.net/2142/120172)
- 679f2eea772c4a28ac348829dfb54aa4 | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE (same_doi:f654f2ebe4e140a09b5f01036ad63481) | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 6a9c640d365d48649119166254cd4876 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_title:53074d2bc0824df6a10cdcdd4968bc0b) | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- 6b858ec794944ca790617716bcc18905 | "On the Entropy Calibration of Language Models" | excluded | OFF_TOPIC | [doi:10.52202/085713-2849](https://doi.org/10.52202/085713-2849)
- 6c3cf57f15e5439c8725346c24e65cfb | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_title:53074d2bc0824df6a10cdcdd4968bc0b) | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- 7162495c1f9e427eafc7304854226043 | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | DUPLICATE (same_doi:2627302ef1b04934b370eb47693a68a4) | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- 75f8680a31354423b021511a9244fdb9 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE (same_doi:b492f93c45514bb28157ebda5bdee712) | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 7609e9f50460482786dba2d493ac010a | "Fine-grained Approaches for Confidence Calibration of LLMs in Automated Code Revision" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2604.06723](https://doi.org/10.48550/arxiv.2604.06723), [link](https://arxiv.org/abs/2604.06723)
- 781a3249b3fc43b380481b01cdc275c7 | "Lexical hints of accuracy in LLM reasoning chains" | excluded | OFF_TOPIC | [doi:10.1038/s41598-026-55000-2](https://doi.org/10.1038/s41598-026-55000-2)
- 78e9da12d8d9417f9dfaaa9ccb57e288 | "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering" | excluded | DUPLICATE (same_doi:601d8d2382d542a9a1a4b1159231760a) | [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0)
- 798ccc0c84fd4941a78e5359068a83c5 | "A Survey on Uncertainty Quantification of Large Language Models: Taxonomy, Open Research Challenges, and Future Directions" | excluded | OFF_TOPIC | [doi:10.1145/3744238](https://doi.org/10.1145/3744238)
- 79f140ab49654526a29f31aad0b321af | "UltraFeedback: Boosting Language Models with Scaled AI Feedback" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2310.01377](https://doi.org/10.48550/arxiv.2310.01377), [link](https://proceedings.mlr.press/v235/cui24f.html)
- 79f55fd88c7f40c68c363319af97b908 | "Wired for Overconfidence: A Mechanistic Perspective on Inflated Verbalized Confidence in LLMs" | excluded | DUPLICATE (same_doi:f56b4c7f04824c2ab7374d225e7b0cc9) | [doi:10.48550/arxiv.2604.01457](https://doi.org/10.48550/arxiv.2604.01457), [link](https://arxiv.org/abs/2604.01457)
- 7bf8edca46194b8592449f05016c7704 | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | excluded | DUPLICATE (same_doi:e901b925bbf14d38bc3aa8a501ac4245) | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- 7fd36ba8c70d4b22a873457c2a88ec7b | "Cycles of Thought: Measuring LLM Confidence through Stable Explanations" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2406.03441](https://doi.org/10.48550/arxiv.2406.03441), [link](http://arxiv.org/abs/2406.03441)
- 818574d664074df395a660a2ea7cacb6 | "Calibration and Correctness of Language Models for Code" | excluded | DUPLICATE (same_doi:38dacc37fbcf4e32a52c0d898c053a0a) | [doi:10.1109/icse55347.2025.00040](https://doi.org/10.1109/icse55347.2025.00040)
- 81cdfeaa0d7f4f0fa9950d199ddde496 | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | excluded | DUPLICATE (same_doi:e901b925bbf14d38bc3aa8a501ac4245) | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- 8390ba63bd424c02ba32022fbd7ab6bd | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE (same_doi:f654f2ebe4e140a09b5f01036ad63481) | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- 8886050749814a59aa68498fcdbe2d20 | "Audio-Visual Fine-tuning and Evaluation of Multimodal Question Answering Models" | corroborative | BELOW_CUTOFF | [link](https://aaltodoc.aalto.fi/handle/123456789/149483)
- 8c2a26d240e24beb80909dd9f84f0ad8 | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE (same_doi:b492f93c45514bb28157ebda5bdee712) | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- 8d25daad3b1e4817841d33c091e138b2 | "Holistic Evaluation of Language Models" | corroborative | BELOW_CUTOFF | doi:2211.09110v2, [link](https://arxiv.org/pdf/2211.09110)
- 8e34753af291423bb908d329056b2834 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- 8e8f2e94628f43d38e99dbd08f784603 | "Position: Large Language Model Failures from Hallucination to Homogenization Are Different Facets of Miscalibration" | excluded | OFF_TOPIC | [doi:10.36227/techrxiv.177130685.57616643/v1](https://doi.org/10.36227/techrxiv.177130685.57616643/v1)
- 8f875c84eca441b1ab0ed77f6df669fd | "Holistic Evaluation of Language Models" | excluded | DUPLICATE (same_doi:8d25daad3b1e4817841d33c091e138b2) | doi:2211.09110v2, [link](https://arxiv.org/pdf/2211.09110)
- 8febed3947564abab100b8dc195d477d | "AIMER: Calibration-Free Task-Agnostic MoE Expert Pruning" | excluded | OFF_TOPIC | [doi:10.18653/2026.findings-emnlp.904](https://doi.org/10.18653/2026.findings-emnlp.904)
- 9377d044ed2444849bd21361d1ca6cfd | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | excluded | DUPLICATE (same_doi:e901b925bbf14d38bc3aa8a501ac4245) | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- 9418731909874cadb43726b9b230d786 | "Calibration-Tuning: Teaching Large Language Models to Know What They Don’t Know" | excluded | DUPLICATE (same_doi:d6a280907c51407d8bc1a55aacd08960) | [doi:10.18653/v1/2024.uncertainlp-1.1](https://doi.org/10.18653/v1/2024.uncertainlp-1.1)
- 9598a7ae609d49aabb0cac61280145a2 | "Group Robust Preference Optimization in Reward-free RLHF" | excluded | DUPLICATE (same_doi:f56ffd3bc7c84bea93b85bb0e7c08176) | [doi:10.52202/079017-1171](https://doi.org/10.52202/079017-1171)
- 986288b20cf64a5e96925f6240b763d1 | "Confidence Calibration in Large Language Models" | excluded | DUPLICATE (same_doi:ce25544cb0ab4fc1ba0683e67e840e82) | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- 9978848741c6416ea64fc32e1bee1f10 | "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering" | excluded | DUPLICATE (same_doi:601d8d2382d542a9a1a4b1159231760a) | [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0)
- 99c6b2f4611246cebf66c1b10aa20389 | "Confidence Calibration in Large Language Models" | excluded | DUPLICATE (same_doi:ce25544cb0ab4fc1ba0683e67e840e82) | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- 9bd9cba8af67435bab0358dbbbaf85b6 | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | DUPLICATE (same_doi:2627302ef1b04934b370eb47693a68a4) | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- 9dcd2f2a4d2b405fb844e2b7f151910a | "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering" | excluded | DUPLICATE (same_doi:601d8d2382d542a9a1a4b1159231760a) | [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0)
- 9e10bbd62f4645a3953c6ddc152198b3 | "Guiding Reinforcement Learning Using Uncertainty-Aware Large Language Models" | excluded | OFF_TOPIC | [doi:10.1109/tps-isa67132.2025.00045](https://doi.org/10.1109/tps-isa67132.2025.00045)
- 9ffeb14dff4c4df6848acc00f5e2b788 | "Generalization of fine-tuned uncertainty communication and metacognition in large language models" | excluded | OFF_TOPIC | [doi:10.1038/s44488-026-00030-y](https://doi.org/10.1038/s44488-026-00030-y)
- a1a7e220c86043e781c01d65bc7b86ed | "Reinforcement Learning Enhanced LLMs: A Survey" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2412.10400](https://doi.org/10.48550/arxiv.2412.10400), [link](http://arxiv.org/abs/2412.10400)
- a2bb644700424a538ec3bbe01108a284 | "Uncertainty in Language Models: Assessment through Rank-Calibration" | excluded | OFF_TOPIC | [doi:10.18653/v1/2024.emnlp-main.18](https://doi.org/10.18653/v1/2024.emnlp-main.18)
- a3b8f97aebc745dbaf2ab68dd7fbdc15 | "Aligning Large Multimodal Models with Factually Augmented RLHF" | excluded | DUPLICATE (same_title:3925adb1e30548be8acdb7f8e3a23f5e) | [doi:10.18653/v1/2024.findings-acl.775](https://doi.org/10.18653/v1/2024.findings-acl.775)
- a81459ae704d41bdbde3f68fbb57cb90 | "Group Robust Preference Optimization in Reward-free RLHF" | excluded | DUPLICATE (same_doi:f56ffd3bc7c84bea93b85bb0e7c08176) | [doi:10.52202/079017-1171](https://doi.org/10.52202/079017-1171)
- a89a83b9de28491680a4c1c5823f854a | "Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback" | excluded | DUPLICATE (same_doi:f654f2ebe4e140a09b5f01036ad63481) | [doi:10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330)
- ac9309e1f7304413abd5528a9f566ffc | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- acc79c6458f6485d91f83f27e2dc448e | "Confidence Calibration in Large Language Models" | excluded | DUPLICATE (same_doi:ce25544cb0ab4fc1ba0683e67e840e82) | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- ad574ad7b5b14bb79f73a856eda50c57 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- add98001110c42f2bf1641d34f2de4cc | "Trustworthy LLMs: a Survey and Guideline for Evaluating Large Language Models' Alignment" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2308.05374](https://doi.org/10.48550/arxiv.2308.05374), [link](http://arxiv.org/abs/2308.05374)
- aec66380b9ca429a86b1ec99766716d0 | "FireAct: Toward Language Agent Fine-tuning" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2310.05915](https://doi.org/10.48550/arxiv.2310.05915), [link](http://arxiv.org/abs/2310.05915)
- b12e6d841c3d420cbc3b752158b78129 | "The Dunning-Kruger Effect in Large Language Models: An Empirical Study of Confidence Calibration" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2603.09985](https://doi.org/10.48550/arxiv.2603.09985), [link](http://arxiv.org/abs/2603.09985)
- b29c2c0619d348e29a4b2820eaa4c3cf | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_title:53074d2bc0824df6a10cdcdd4968bc0b) | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- b41093ad02a840859a6b5d6d036a6dc4 | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | DUPLICATE (same_doi:3f9575fa985e4f5f8098b3792759efc9) | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- b41de69ccba34614a5d0257b6d23a554 | "The plasticity of overconfidence: the impact of feedback intervention on confidence calibration in investment decisions" | excluded | OFF_TOPIC | [doi:10.3389/fpsyg.2026.1988364](https://doi.org/10.3389/fpsyg.2026.1988364)
- b45a3e7a72604ed39821b30f7cfded76 | "Conformal Feedback Alignment: Quantifying Answer-Level Reliability for Robust LLM Alignment" | excluded | DUPLICATE (same_title:21058fb951c4458c8b7c4a57633cdd70) | [doi:10.48550/arxiv.2601.17329](https://doi.org/10.48550/arxiv.2601.17329), [link](http://arxiv.org/abs/2601.17329)
- b4f42590f36b4bb686dd774caf2ac1b9 | "Reinforcement Learning from Human Feedback: A Statistical Perspective" | excluded | OFF_TOPIC | [doi:10.1146/annurev-statistics-042925-123430](https://doi.org/10.1146/annurev-statistics-042925-123430)
- b51f9c2a56514b42aa485777c79d16bb | "Guiding Reinforcement Learning Using Uncertainty-Aware Large Language Models" | excluded | DUPLICATE (same_doi:9e10bbd62f4645a3953c6ddc152198b3) | [doi:10.1109/tps-isa67132.2025.00045](https://doi.org/10.1109/tps-isa67132.2025.00045)
- b599bd2a5a064a259b58bdd4b8df43f8 | "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering" | excluded | DUPLICATE (same_doi:601d8d2382d542a9a1a4b1159231760a) | [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0)
- b688508393bc46db86c0d46e6f06ac03 | "Wired for Overconfidence: A Mechanistic Perspective on Inflated Verbalized Confidence in LLMs" | excluded | DUPLICATE (same_doi:f56b4c7f04824c2ab7374d225e7b0cc9) | [doi:10.48550/arxiv.2604.01457](https://doi.org/10.48550/arxiv.2604.01457), [link](https://arxiv.org/abs/2604.01457)
- b7b90ebc22cd43aca35b2c527fd0dc3c | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE (same_doi:b492f93c45514bb28157ebda5bdee712) | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- bd886529ae5b4e35bc0b5982974a89c8 | "Just how sure are you? Improving Verbalized Uncertainty Calibration in Medical VQA" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2606.27023](https://doi.org/10.48550/arxiv.2606.27023), [link](https://arxiv.org/abs/2606.27023)
- bf34b2c887464450bc352444671a15c5 | "Holistic Evaluation of Language Models" | excluded | DUPLICATE (same_doi:8d25daad3b1e4817841d33c091e138b2) | doi:2211.09110v2, [link](https://arxiv.org/pdf/2211.09110)
- c47279e0c2884e89bca0c03b690f1fc6 | "Instruction Tuning for Large Language Models: A Survey" | excluded | OFF_TOPIC | [doi:10.1145/3777411](https://doi.org/10.1145/3777411)
- c6e9cce28ec943dda43acbf1de040038 | "Evaluating Large Language Models through Role-Guide and Self-Reflection: A Comparative Study" | excluded | OFF_TOPIC | [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/0b8705a611ed1ce19cdb759031078705-Abstract-Conference.html)
- c880949f7ca04aac9b302f2c80a680f4 | "Cycles of Thought: Measuring LLM Confidence through Stable Explanations" | excluded | DUPLICATE (same_doi:7fd36ba8c70d4b22a873457c2a88ec7b) | [doi:10.48550/arxiv.2406.03441](https://doi.org/10.48550/arxiv.2406.03441), [link](http://arxiv.org/abs/2406.03441)
- c89c22e5b80949e59a89c3dc2bf19dfd | "Taming Overconfidence in LLMs: Reward Calibration in RLHF" | excluded | DUPLICATE (same_doi:b492f93c45514bb28157ebda5bdee712) | [doi:10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html)
- c9f34b307b264f64b6abec3cc4496b23 | "Evaluating Persistent Calibration under Evolving Model Knowledge" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2609.38797](https://doi.org/10.48550/arxiv.2609.38797), [link](https://arxiv.org/abs/2609.38797)
- caa6572ed7294305acd58cd60c0ed8f9 | "GRACE: A Granular Benchmark for Evaluating Model Calibration against Human Calibration" | excluded | OFF_TOPIC | [doi:10.18653/v1/2025.acl-long.962](https://doi.org/10.18653/v1/2025.acl-long.962)
- cb4b2bdc2159470b872a864e1278fad2 | "Large Language Models Are Overconfident in Their Own Responses" | excluded | DUPLICATE (same_title:beb1bc1169b84628a5457c7f896c8186) | [doi:10.48550/arxiv.2606.03437](https://doi.org/10.48550/arxiv.2606.03437), [link](https://arxiv.org/abs/2606.03437)
- cdc7de19eda24c87aa72134ae15a82d8 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- ce25544cb0ab4fc1ba0683e67e840e82 | "Confidence Calibration in Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2605.23909](https://doi.org/10.48550/arxiv.2605.23909), [link](https://arxiv.org/abs/2605.23909)
- cfdfd428505448929da4019984162129 | "Language Models (Mostly) Know What They Know" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2207.05221](https://doi.org/10.48550/arxiv.2207.05221), [link](http://arxiv.org/abs/2207.05221)
- d10e128acecd4be59525fdf6d29e2ac6 | "Calibration Drift Under Reasoning: How Chain-of-Thought Budgets Induce Overconfidence in Large Language Models" | excluded | DUPLICATE (same_doi:290a26e0853d4512901b9df434828bcb) | [doi:10.48550/arxiv.2606.11211](https://doi.org/10.48550/arxiv.2606.11211), [link](https://arxiv.org/abs/2606.11211)
- d174c06ac6744323adcc6017b29162ba | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | excluded | DUPLICATE (same_doi:e901b925bbf14d38bc3aa8a501ac4245) | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- d1ca84f8deae442bab4ca1419140301b | "Instruction Tuning for Large Language Models: A Survey" | excluded | DUPLICATE (same_doi:c47279e0c2884e89bca0c03b690f1fc6) | [doi:10.1145/3777411](https://doi.org/10.1145/3777411)
- d1f3bc61ba66419caf9c21ad4e3b8b3f | "What large language models know and what people think they know" | excluded | DUPLICATE (same_doi:5edd00147f8441bd9c1f54dc6852c688) | [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7)
- d4071c5c91984ad7aa8e3b707a929e62 | "BACON: Budgeted Human Calibration for Modeling and Evaluation with Multiple AI Judges" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2607.16239](https://doi.org/10.48550/arxiv.2607.16239), [link](https://arxiv.org/abs/2607.16239)
- d4bac59df25543e4a8336dffadf837e7 | "Beyond Correctness: Confidence-Aware Reward Modeling for Enhancing Large Language Model Reasoning" | excluded | OFF_TOPIC | [doi:10.18653/v1/2025.emnlp-main.1385](https://doi.org/10.18653/v1/2025.emnlp-main.1385)
- d638678fb04d4abf8d0a755103c16e37 | "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" | admitted | UNVERIFIABLE (locator_mismatch) | [doi:10.1145/3442188.3445922](https://doi.org/10.1145/3442188.3445922), [link](https://dl.acm.org/doi/pdf/10.1145/3442188.3445922#.pdf)
- d6a280907c51407d8bc1a55aacd08960 | "Calibration-Tuning: Teaching Large Language Models to Know What They Don’t Know" | excluded | OFF_TOPIC | [doi:10.18653/v1/2024.uncertainlp-1.1](https://doi.org/10.18653/v1/2024.uncertainlp-1.1)
- d8ba3465702a4b0bae2abc5e874746e1 | "Cascaded Language Models for Cost-Effective Human–AI Decision-Making" | excluded | OFF_TOPIC | [doi:10.52202/085713-0388](https://doi.org/10.52202/085713-0388)
- dba7437c17a7477291660dd357400952 | "Uncertainty Quantification and Confidence Calibration in Large Language Models: A Survey" | excluded | OFF_TOPIC | [doi:10.1145/3711896.3736569](https://doi.org/10.1145/3711896.3736569)
- ddd85a76cb6f4c0797fae7611629eb47 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- e286dd144268470d8c4104eddf658b84 | "Exploring the role of large language models in the scientific method: from hypothesis to discovery" | excluded | OFF_TOPIC | [doi:10.1038/s44387-025-00019-5](https://doi.org/10.1038/s44387-025-00019-5)
- e4aae1604e7a4787918c3d3cf352d350 | "Large Language Models Do Multi-Label Classification Differently" | excluded | OFF_TOPIC | [doi:10.18653/v1/2025.emnlp-main.126](https://doi.org/10.18653/v1/2025.emnlp-main.126)
- e5942ffdeb744858b9a5792ca2f364d3 | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | excluded | DUPLICATE (same_doi:e901b925bbf14d38bc3aa8a501ac4245) | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- e5a7c97f2b4249c7bb298581070b9899 | "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" | excluded | DUPLICATE (same_work_id:d638678fb04d4abf8d0a755103c16e37) | doi:10.1145.3442188.3445922, [link](https://dl.acm.org/doi/pdf/10.1145/3442188.3445922#.pdf)
- e7cf3e740da2434886a8266640b2e672 | "VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning" | excluded | DUPLICATE (same_doi:12df4bcacc684bc7835f832f477e7c09) | [doi:10.18653/v1/2026.acl-long.2074](https://doi.org/10.18653/v1/2026.acl-long.2074)
- e7e3374fb2384d54b3bbcfc9e85ba240 | "Accuracy and confidence calibration of large language models on neurology board-style questions" | excluded | OFF_TOPIC | [doi:10.64898/2026.10.17.26365807](https://doi.org/10.64898/2026.10.17.26365807)
- e82f700bfe9b44269d9cb60c29621cf3 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_title:53074d2bc0824df6a10cdcdd4968bc0b) | [link](https://proceedings.mlr.press/v267/xiao25b.html)
- e84259b8a568433fbf1b75e3b00d06cf | "RAFT: Reward rAnked FineTuning for Generative Foundation Model Alignment" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2304.06767](https://doi.org/10.48550/arxiv.2304.06767), [link](https://openreview.net/forum?id=m7p5O7zblY)
- e8c34d538fd944bbb5b0e3367758f408 | "Eliciting Human Preferences with Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2310.11589](https://doi.org/10.48550/arxiv.2310.11589), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/c9867d5a22653ce98b02595061e40f12-Abstract-Conference.html)
- e8c6823462314e23a9ec25685c8be541 | "Rethinking Uncertainty Evaluation in Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2607.19367](https://doi.org/10.48550/arxiv.2607.19367), [link](https://arxiv.org/abs/2607.19367)
- e9808673d1964c5bbfe5c6f79331f8d5 | "Enhancing Trust in Large Language Models via Uncertainty-Calibrated Fine-Tuning" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2412.02904](https://doi.org/10.48550/arxiv.2412.02904), [link](https://arxiv.org/abs/2412.02904)
- ea02687e50e04be2b1a95fd7093b0a21 | "Thermometer: Towards Universal Calibration for Large Language Models" | excluded | DUPLICATE (same_doi:b55f543e02624f71b31821b7b40efad8) | [doi:10.48550/arxiv.2403.08819](https://doi.org/10.48550/arxiv.2403.08819), [link](https://proceedings.mlr.press/v235/shen24c.html)
- eab3a62f79b24ac5a0c2a0b78b2f23a6 | "Let the Model Distribute Its Doubt: Confidence Estimation through Verbalized Probability Distribution" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2511.14275](https://doi.org/10.48550/arxiv.2511.14275), [link](http://arxiv.org/abs/2511.14275)
- ebaf60bfd99e49418cf083d6440b2bfb | "One Bias After Another: Mechanistic Reward Shaping and Persistent Biases in Language Reward Models" | excluded | DUPLICATE (same_doi:b531547ddb6b4ee7a63aa92c0de4a40b) | [doi:10.48550/arxiv.2603.03291](https://doi.org/10.48550/arxiv.2603.03291), [link](https://proceedings.mlr.press/v306/fein26a.html)
- ec792918528643d184b9379092d542aa | "RLHF Deciphered: A Critical Analysis of Reinforcement Learning from Human Feedback for LLMs" | excluded | DUPLICATE (same_doi:50558e4043e54915bab83562535f61b1) | [doi:10.1145/3743127](https://doi.org/10.1145/3743127)
- f0b75f65412e43fc98786784c79ca92a | "From RLHF to Direct Alignment: A Theoretical Unification of Preference Learning for Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2601.06108](https://doi.org/10.48550/arxiv.2601.06108), [link](http://arxiv.org/abs/2601.06108)
- f0f67bd075144cc5bd3f18c59252846a | "Calibrating Language Models with Adaptive Temperature Scaling" | excluded | DUPLICATE (same_doi:27665112a453461992c32ed0a5e0bb8d) | [doi:10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007)
- f3fade19e2d74fc383c64b0ec9d5d05c | "Designing for Appropriate Reliance: The Roles of AI Uncertainty Presentation, Initial User Decision, and User Demographics in AI-Assisted Decision-Making" | excluded | OFF_TOPIC | [doi:10.1145/3637318](https://doi.org/10.1145/3637318)
- f4820ca51eeb48418c367c423c167aea | "Resisting Correction: How RLHF Makes Language Models Ignore External Safety Signals in Natural Conversation" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2601.08842](https://doi.org/10.48550/arxiv.2601.08842), [link](http://arxiv.org/abs/2601.08842)
- f4f8792a7bb844bf95124d2f438a3362 | "On the Pitfalls of Verbalized Confidence Priors for Calibrating Large Reasoning Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2609.32470](https://doi.org/10.48550/arxiv.2609.32470), [link](https://arxiv.org/abs/2609.32470)
- f56b4c7f04824c2ab7374d225e7b0cc9 | "Wired for Overconfidence: A Mechanistic Perspective on Inflated Verbalized Confidence in LLMs" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2604.01457](https://doi.org/10.48550/arxiv.2604.01457), [link](https://arxiv.org/abs/2604.01457)
- f56ffd3bc7c84bea93b85bb0e7c08176 | "Group Robust Preference Optimization in Reward-free RLHF" | excluded | OFF_TOPIC | [doi:10.52202/079017-1171](https://doi.org/10.52202/079017-1171)
- f6170d49acfb48f78881e60318300c09 | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | DUPLICATE (same_doi:3f9575fa985e4f5f8098b3792759efc9) | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- f69eb125660c4be596b7290e49d364d8 | "DeltaZip: Efficient Serving of Multiple Full-Model-Tuned LLMs" | excluded | OFF_TOPIC | [doi:10.1145/3689031.3717468](https://doi.org/10.1145/3689031.3717468)
- f75e84e1d0e14f808e43df6a2cc5c930 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- f7bb457ff51844a980717a0682f1def2 | "A Survey of Confidence Estimation and Calibration in Large Language Models" | excluded | OFF_TOPIC | [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366)
- f7dc0a428fe340d5b325987f07ace3f8 | "Restoring Calibration for Aligned Large Language Models: A Calibration-Aware Fine-Tuning Approach" | excluded | DUPLICATE (same_doi:53074d2bc0824df6a10cdcdd4968bc0b) | [doi:10.48550/arxiv.2505.01997](https://doi.org/10.48550/arxiv.2505.01997), [link](https://pubmed.ncbi.nlm.nih.gov/41868744)
- ff06f45606ea4d999d7ed120a9ef1510 | "Advancing the Scientific Method with Large Language Models: From Hypothesis to Discovery" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2505.16477](https://doi.org/10.48550/arxiv.2505.16477), [link](http://arxiv.org/abs/2505.16477)
- ff1de142ecf848f2ac4dfda60c7f8dae | "Uncertainty-Based Abstention in LLMs Improves Safety and Reduces Hallucinations" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2404.10960](https://doi.org/10.48550/arxiv.2404.10960), [link](http://arxiv.org/abs/2404.10960)

Retrieved: 183. Cited: 15. Excluded or de-prioritised: 168. Unaccounted: 0.

## Reproducibility

- Run id: e606643b2399b3e2
- Policy schema version: 1
- LLM mode: live
- Researcher model: claude-opus-5-5 (anthropic)
- Extractor-Evaluator model: claude-sonnet-5-5 (anthropic)
- Critic model: grok-4.7 (xai)
- Synthesizer model: claude-opus-5-5 (anthropic)

## References

Unique cited sources (15), corresponding to 22 evidence records. Each entry lists authors, year, title, venue, tier, DOI, link, and the evidence IDs that cite it. Each source is listed once.

1. Katherine Tian; Eric Mitchell; Allan Zhou; Archit Sharma; Rafael Rafailov; Huaxiu Yao; Chelsea Finn; Christopher D. Manning (2023). *Just Ask for Calibration: Strategies for Eliciting Calibrated Confidence Scores from Language Models Fine-Tuned with Human Feedback*. Conference on Empirical Methods in Natural Language Processing (EMNLP). Tier: T3. DOI: [10.18653/v1/2023.emnlp-main.330](https://doi.org/10.18653/v1/2023.emnlp-main.330). Link: <https://doi.org/10.18653/v1/2023.emnlp-main.330>. Evidence IDs: id-0077, id-0118.

2. Guande He; Peng Cui; Jianfei Chen; Wenbo Hu; Jun Zhu (2023). *Investigating Uncertainty Calibration of Aligned Language Models under the Multiple-Choice Setting*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2310.11732](https://doi.org/10.48550/arxiv.2310.11732). Link: <http://arxiv.org/abs/2310.11732>. Evidence IDs: id-0227.

3. Ruixin Yang; Dheeraj Rajagopal; Shirley Anugrah Hayati; Bin Hu; Dongyeop Kang (2024). *Confidence Calibration and Rationalization for LLMs via Multi-Agent Deliberation*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2404.09127](https://doi.org/10.48550/arxiv.2404.09127). Link: <http://arxiv.org/abs/2404.09127>. Evidence IDs: id-0057.

4. Maohao Shen; Subhro Das; Kristjan H. Greenewald; Prasanna Sattigeri; Gregory W. Wornell; Ghosh, Soumya (2024). *Thermometer: Towards Universal Calibration for Large Language Models*. International Conference on Machine Learning. Tier: T3. DOI: [10.48550/arxiv.2403.08819](https://doi.org/10.48550/arxiv.2403.08819). Link: <https://proceedings.mlr.press/v235/shen24c.html>. Evidence IDs: id-0064.

5. Jiawei Xie; Annie S. Chen; Yoonho Lee; Eric Mitchell; Chelsea Finn (2024). *Calibrating Language Models with Adaptive Temperature Scaling*. Conference on Empirical Methods in Natural Language Processing (EMNLP). Tier: T3. DOI: [10.18653/v1/2024.emnlp-main.1007](https://doi.org/10.18653/v1/2024.emnlp-main.1007). Link: <https://doi.org/10.18653/v1/2024.emnlp-main.1007>. Evidence IDs: id-0222.

6. Leng, Jixuan; Chengsong Huang; Banghua Zhu; Jiaxin Huang (2025). *Taming Overconfidence in LLMs: Reward Calibration in RLHF*. International Conference on Learning Representations. Tier: T2. DOI: [10.48550/arxiv.2410.09724](https://doi.org/10.48550/arxiv.2410.09724). Link: <https://proceedings.iclr.cc/paper_files/paper/2025/hash/29fb6e1456b3d8b57ede5c45aa2c6537-Abstract-Conference.html>. Evidence IDs: id-0061, id-0102, id-0143.

7. Prateek Chhikara (2025). *Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models*. Transactions on machine learning research. Tier: T3. DOI: [10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028). Link: <https://openreview.net/forum?id=lyaHnHDdZl>. Evidence IDs: id-0073.

8. Qing Lyu; Kumar Shridhar; Chaitanya Malaviya; Li Zhang; Yanai Elazar; Niket Tandon; Marianna Apidianaki; Mrinmaya Sachan; Chris Callison-Burch (2025). *Calibrating Large Language Models with Sample Consistency*. Proceedings of the AAAI Conference on Artificial Intelligence. Tier: T3. DOI: [10.1609/aaai.v39i18.34120](https://doi.org/10.1609/aaai.v39i18.34120). Link: <https://doi.org/10.1609/aaai.v39i18.34120>. Evidence IDs: id-0239.

9. Jacob S. Berkowitz; Jake R. Patock; Asma Nawaz; Graciela Gonzalez‐Hernandez; Nicholas P. Tatonetti (2026). *A crisis of overconfidence: Why confidence, not accuracy, is the real risk in clinical AI*. BioData Mining. Tier: T3. DOI: [10.1186/s13040-026-00518-4](https://doi.org/10.1186/s13040-026-00518-4). Link: <https://doi.org/10.1186/s13040-026-00518-4>. Evidence IDs: id-0042, id-0124.

10. Daniel Fein; Max Lamparth; Violet Xiang; Mykel J. Kochenderfer; Nick Haber (2026). *One Bias After Another: Mechanistic Reward Shaping and Persistent Biases in Language Reward Models*. International Conference on Machine Learning. Tier: T2. DOI: [10.48550/arxiv.2603.03291](https://doi.org/10.48550/arxiv.2603.03291). Link: <https://proceedings.mlr.press/v306/fein26a.html>. Evidence IDs: id-0063, id-0145.

11. Hexiang Tan; Wanli Yang; Junwei Zhang; Xin Chen; Rui Tang; Du Su; Jingang Wang; Yuanzhuo Wang; Fei Sun; Xueqi Cheng (2026). *BaseCal: Unsupervised Confidence Calibration via Base Model Signals*. Proceedings of the conference - Association for Computational Linguistics. Meeting. Tier: T3. DOI: [10.18653/v1/2026.acl-long.234](https://doi.org/10.18653/v1/2026.acl-long.234). Link: <https://doi.org/10.18653/v1/2026.acl-long.234>. Evidence IDs: id-0071.

12. Federico Torrielli; Peter Schneider–Kamp; Lukas Galke Poech (2026). *Confidence and Calibration of Activation Oracles for Reliable Interpretation of Language Model Internals*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2605.26045](https://doi.org/10.48550/arxiv.2605.26045). Link: <https://arxiv.org/abs/2605.26045>. Evidence IDs: id-0231, id-0253.

13. Mario Sanz-Guerrero; Manuel Mager; Katharina von der Wense (2026). *Large Language Models Are Overconfident in Their Own Responses*. Findings of the Association for Computational Linguistics: ACL (Findings of ACL). Tier: T3. DOI: [10.18653/v1/2026.findings-acl.1570](https://doi.org/10.18653/v1/2026.findings-acl.1570). Link: <https://doi.org/10.18653/v1/2026.findings-acl.1570>. Evidence IDs: id-0234.

14. Beier Luo; Cheng Wang; Hongxin Wei; Sharon Li; Xuefeng Du (2026). *Unlocking the Pre-Trained Model as a Dual-Alignment Calibrator for Post-Trained LLMs*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2601.04277](https://doi.org/10.48550/arxiv.2601.04277). Link: <http://arxiv.org/abs/2601.04277>. Evidence IDs: id-0334.

15. Conor Igoe; Gabriel Grand; Zane Koch; Albert Bou; Eli Moss; Michaela M. Hinks; Samuel G. Rodriques; Andrew White; Siddharth Narayanan (2026). *Do Language Models Know What Compelling Scientific Evidence Looks Like?*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2610.41015](https://doi.org/10.48550/arxiv.2610.41015). Link: <https://arxiv.org/abs/2610.41015>. Evidence IDs: id-0342, id-0404.
