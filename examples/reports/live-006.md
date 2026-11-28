# Research report

## Question

What are the main risks of relying on large language models, and how can their outputs be evaluated?

## Approved plan

- Version: 2
- Content hash: 5b46095e44ce6e253de10da48f0fbac0ba65059ae7c46b7a8355e2875a09de77
- Critic review: the researcher accepted this draft with flags. The Critic did not accept it.
- Critic reasons:
  - "Revision 0 (decline): The draft cannot be accepted because its precise figures and study findings, including the 24-model non-hallucination rate and the physician diagnostic trial, are not anchored to evidence records supplied for this review."
  - "Revision 0 issue: Precise quantitative claims are not traceable to the listed evidence records."
  - "Revision 0 issue: Clinical-trial and benchmark findings are stated as fact without verifiable record support."
  - "Revision 1 (decline): The draft is not accepted. Analysed against the listed claim records, it asserts precise results and method names, including that 18 of 24 models had non-hallucination rates below 50%, without tying those statements to evidence excerpts. The ranking of hallucination as the most widely documented risk, and the claim that clinical limitations are why holistic assessments track further dimensions, are likewise unsupported."
  - "Revision 1 issue: Precise 18-of-24 non-hallucination statistic is not grounded in the listed evidence"
  - "Revision 1 issue: Superlative ranking of hallucination as the most widely documented risk is unsupported"
  - "Revision 1 issue: Causal link from clinical evaluations to holistic assessment design is an overclaim"
  - "Revision 1 issue: Named benchmarks, attacks and clinical effects are not tied to supplied excerpts"
  - "Revision 2 (decline): The draft should not be accepted. It ranks hallucination as the most widely documented risk without comparative support, and it states precise rates that are not securely tied to the records, with the 24% figure readable as covering more than one attack type. Results from particular studies of explanations, reasoning tasks and physicians are written as general findings, and the over-reliance sentence restates the risk as its own cause."
  - "Revision 2 issue: Unsupported superlative calling hallucination the most widely documented risk."
  - "Revision 2 issue: Precise figures (18 of 24 models; 24% vulnerability) are not clearly anchored, and the 24% rate is ambiguously attached to several distinct failures."
  - "Revision 2 issue: Single-study findings on explanations, reasoning tasks and clinicians are overgeneralised as general facts."
  - "Revision 2 issue: Over-reliance is described circularly as creating a risk of over-reliance."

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

The researcher accepted this draft with flags. The claims below are released and labelled as flagged. They are not official findings.

### Relying on large language models carries documented risks: hallucination and factual error, bias and toxicity, privacy and security weaknesses (such as training-data leakage and prompt injection), and over-reliance or automation bias among users.

Claim id: `claim-replan-1-0`

- Grade: High
- Contested: no
- Flagged: yes

The most widely documented risk of relying on large language models is hallucination. These models can produce fluent, convincing text that is factually incorrect, contradicts earlier context or is entirely fabricated, and in one Chinese-language benchmark 18 of 24 models achieved non-hallucination rates below 50%.

Citations:

- id-0037 (T2, Abstract) — Cheng et al., 2023, "Evaluating Hallucinations in Chinese Large Language Models", [doi:10.48550/arxiv.2310.03368](https://doi.org/10.48550/arxiv.2310.03368), [link](http://arxiv.org/abs/2310.03368): "We conduct extensive experiments on 24 large language models, including ERNIE-Bot, Baichuan2, ChatGLM, Qwen, SparkDesk and etc. Out of the 24 models, 18 achieved non-hallucination rates lower than 50%."
- id-0032 (T3, Abstract) — Anh-Hoang et al., 2025, "Survey and analysis of hallucinations in large language models", [doi:10.3389/frai.2025.1622292](https://doi.org/10.3389/frai.2025.1622292): "Hallucination in Large Language Models (LLMs) refers to outputs that appear fluent and coherent but are factually incorrect, logically inconsistent, or entirely fabricated."
- id-0034 (T3, Abstract) — Zhang et al., 2025, "🧜Siren’s Song in the AI Ocean", [doi:10.1162/coli.a.16](https://doi.org/10.1162/coli.a.16): "a significant concern revolves around their propensity to exhibit hallucinations: LLMs occasionally generate content that diverges from the user input, contradicts previously generated context, or misaligns with established world knowledge. This phenomenon poses a substantial challenge to the reliability of LLMs in real-world scenarios."
- id-0045 (T3, Abstract, sentence 1) — Chen et al., 2024, "DiaHalu", [doi:10.18653/v1/2024.findings-emnlp.529](https://doi.org/10.18653/v1/2024.findings-emnlp.529): "Though large language models (LLMs) achieve significant success in recent years, the hallucination issue remains a challenge, and numerous benchmarks are proposed for hallucination detection."
- id-0048 (T3, Abstract) — Wang et al., 2025, "Survey on Factuality in Large Language Models", [doi:10.1145/3742420](https://doi.org/10.1145/3742420): "We define the “factuality issue” as the probability of LLMs to produce content inconsistent with established facts."
- id-0049 (T3, Abstract) — Tonmoy et al., 2024, "A Comprehensive Survey of Hallucination Mitigation Techniques in Large Language Models", [doi:10.48550/arxiv.2401.01313](https://doi.org/10.48550/arxiv.2401.01313), [link](http://arxiv.org/abs/2401.01313): "This issue of hallucination is arguably the biggest hindrance to safely deploying these powerful LLMs into real-world production systems that impact people's lives."
- id-0052 (T3, Abstract, first sentence) — Zhang et al., 2025, "Alleviating Hallucinations of Large Language Models through Induced Hallucinations", [doi:10.18653/v1/2025.findings-naacl.459](https://doi.org/10.18653/v1/2025.findings-naacl.459): "large language models (LLMs) have been observed to generate responses that include inaccurate or fabricated information, a phenomenon commonly known as hallucination."
- id-0061 (T3, Abstract, first sentence) — Chuang et al., 2024, "DoLa", [doi:10.48550/arxiv.2309.03883](https://doi.org/10.48550/arxiv.2309.03883), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/edc36117f795ca52a0cbf6a7b3882859-Abstract-Conference.html): "Despite their impressive capabilities, large language models (LLMs) are prone to hallucinations, i.e., generating content that deviates from facts seen during pretraining."
- id-0066 (T3, Abstract) — Geng et al., 2024, "A Survey of Confidence Estimation and Calibration in Large Language Models", [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366): "Despite their impressive performance, they can be unreliable due to factual errors in their generations."
- id-0073 (T3, Abstract) — Wang et al., 2024, "Factuality of Large Language Models", [doi:10.18653/v1/2024.emnlp-main.1088](https://doi.org/10.18653/v1/2024.emnlp-main.1088): "Unfortunately, in many cases, LLM responses are factually incorrect, which limits their applicability in real-world scenarios."
- id-0083 (T3, Abstract, first sentence) — Rawte et al., 2023, "A Survey of Hallucination in Large Foundation Models", [doi:10.48550/arxiv.2309.05922](https://doi.org/10.48550/arxiv.2309.05922), [link](http://arxiv.org/abs/2309.05922): "Hallucination in a foundation model (FM) refers to the generation of content that strays from factual reality or includes fabricated information."
- id-0095 (T3, Abstract, first sentence) — Kalai et al., 2026, "Evaluating large language models for accuracy incentivizes hallucinations", [doi:10.1038/s41586-026-10549-w](https://doi.org/10.1038/s41586-026-10549-w): "Large language models sometimes produce confident, plausible falsehoods ('hallucinations'), limiting their reliability1,2."
- id-0101 (T3, Abstract) — Ahadian et al., 2025, "A Survey on Hallucination in Large Language and Foundation Models", [doi:10.20944/preprints202504.1236.v2](https://doi.org/10.20944/preprints202504.1236.v2): "However, where accuracy and reliability are critical, generative text models pose a significant risk due to hallucination, where generated outputs include incorrect factuality, fabricated, or misleading information."
- id-0103 (T3, Abstract, first sentence) — Li et al., 2024, "The Dawn After the Dark", [doi:10.18653/v1/2024.acl-long.586](https://doi.org/10.18653/v1/2024.acl-long.586): "hallucination (the tendency to generate factually incorrect content) poses great challenges to trustworthy and reliable deployment of LLMs in real-world applications."
- id-0104 (T3, Abstract) — Ji et al., 2023, "Survey of Hallucination in Natural Language Generation", [doi:10.1145/3571730](https://doi.org/10.1145/3571730): "However, it is also apparent that deep learning based generation is prone to hallucinate unintended text, which degrades the system performance and fails to meet user expectations in many real-world scenarios."
- id-0043 (T3, Abstract) — Rahman et al., 2026, "Hallucination to truth", [doi:10.1007/s10462-025-11454-w](https://doi.org/10.1007/s10462-025-11454-w): "Large language models (LLMs) are trained on vast and diverse internet corpora that often include inaccurate or misleading content. Consequently, LLMs can generate misinformation, making robust fact-checking essential."
- id-0086 (T3, Abstract, first sentence) — Muhlgay et al., 2023, "Generating Benchmarks for Factuality Evaluation of Language Models", [doi:10.48550/arxiv.2307.06908](https://doi.org/10.48550/arxiv.2307.06908), [link](http://arxiv.org/abs/2307.06908): "Before deploying a language model (LM) within a given domain, it is important to measure its tendency to generate factually incorrect information in that domain."
- id-0098 (T3, Abstract) — Liu et al., 2024, "A Survey on Hallucination in Large Vision-Language Models", [doi:10.48550/arxiv.2402.00253](https://doi.org/10.48550/arxiv.2402.00253), [link](http://arxiv.org/abs/2402.00253): "However, ``hallucination'', or more specifically, the misalignment between factual visual content and corresponding textual generation, poses a significant challenge of utilizing LVLMs."


- Grade: High
- Contested: no
- Flagged: yes

Factual error is compounded by overconfident responses and poorly calibrated uncertainty. Errors can be camouflaged by fluency, and high accuracy alone does not guarantee reliable uncertainty estimation.

Citations:

- id-0060 (T3, Abstract, first sentence) — KOMSANI, 2026, "Proactive Trust Calibration for Large Language Models", [doi:10.56975/ijrti.v11i9.300739](https://doi.org/10.56975/ijrti.v11i9.300739): "however, their reliability is frequently compromised by hallucinations, overconfident responses, and poorly calibrated uncertainty."
- id-0047 (T3, Abstract, Discussion) — Boie et al., 2026, "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering", [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0): "Our results demonstrate that high accuracy does not guarantee reliable uncertainty estimation."
- id-0107 (T3, Abstract) — Xia et al., 2025, "A Survey of Uncertainty Estimation Methods on Large Language Models", [doi:10.18653/v1/2025.findings-acl.1101](https://doi.org/10.18653/v1/2025.findings-acl.1101): "However, these models could offer biased, hallucinated, or non-factual responses camouflaged by their fluency and realistic appearance."


- Grade: High
- Contested: no
- Flagged: yes

A second group of risks concerns bias and toxicity. Models can learn, perpetuate and amplify harmful social biases, express gendered occupational assumptions and geographic biases, produce discriminatory outcomes for marginalised groups, and generate toxic content, including implicit toxicity that is hard to detect.

Citations:

- id-0046 (T2, Abstract) — Gallegos et al., 2024, "Bias and Fairness in Large Language Models", [doi:10.1162/coli_a_00524](https://doi.org/10.1162/coli_a_00524): "Despite this success, these models can learn, perpetuate, and amplify harmful social biases."
- id-0096 (T2, Abstract, first sentence) — Stephen et al., 2023, "Explore, Establish, Exploit", [doi:10.48550/arxiv.2306.09442](https://doi.org/10.48550/arxiv.2306.09442), [link](http://arxiv.org/abs/2306.09442): "Deploying large language models (LMs) can pose hazards from harmful outputs such as toxic or false text."
- id-0035 (T3, Abstract) — Manvi et al., 2024, "Large Language Models are Geographically Biased", [doi:10.48550/arxiv.2402.02680](https://doi.org/10.48550/arxiv.2402.02680), [link](https://proceedings.mlr.press/v235/manvi24a.html): "We show various problematic geographic biases, which we define as systemic errors in geospatial predictions."
- id-0042 (T3, Abstract) — Chu et al., 2024, "Fairness in Large Language Models", [doi:10.1145/3682112.3682117](https://doi.org/10.1145/3682112.3682117): "most of these algorithms lack fairness considerations. Consequently, they may lead to discriminatory outcomes against certain communities, particularly marginalized populations, prompting extensive study in fair LLMs."
- id-0050 (T3, Abstract, first sentence) — Guo et al., 2026, "Bias in Large Language Models", [doi:10.3390/electronics15091824](https://doi.org/10.3390/electronics15091824): "Large language models (LLMs) have revolutionized natural language processing, but their susceptibility to biases poses significant challenges."
- id-0056 (T3, Abstract) — Esiobu et al., 2023, "ROBBIE", [doi:10.18653/v1/2023.emnlp-main.230](https://doi.org/10.18653/v1/2023.emnlp-main.230): "Different prompt-based datasets can be used to measure social bias across multiple text domains and demographic axes, meaning that testing LLMs on more datasets can potentially help us characterize their biases more fully"
- id-0076 (T3, Abstract, sentence 2) — Rauh et al., 2022, "Characteristics of Harmful Text", [doi:10.52202/068431-1793](https://doi.org/10.52202/068431-1793): "However, recent literature and, increasingly, real world observations, have demonstrated that these models can generate language that is toxic, biased, untruthful or otherwise harmful."
- id-0081 (T3, Abstract) — Giuseppe et al., 2025, "BeaverTails-IT", [link](https://ceur-ws.org/Vol-4112/59_main_long.pdf): "However, their deployment raises significant safety concerns, including the risk of generating harmful, biased, or culturally inappropriate content."
- id-0087 (T3, Abstract) — Perez et al., 2022, "Red Teaming Language Models with Language Models", [doi:10.18653/v1/2022.emnlp-main.225](https://doi.org/10.18653/v1/2022.emnlp-main.225): "uncovering tens of thousands of offensive replies in a 280B parameter LM chatbot."
- id-0088 (T3, Abstract) — Kotek et al., 2023, "Gender bias and stereotypes in Large Language Models", [doi:10.1145/3582269.3615599](https://doi.org/10.1145/3582269.3615599): "We test four recently published LLMs and demonstrate that they express biased assumptions about men and women’s occupations."
- id-0093 (T3, Abstract, sentence 2) — Wang et al., 2023, "Aligning Large Language Models with Human", [doi:10.48550/arxiv.2307.12966](https://doi.org/10.48550/arxiv.2307.12966), [link](http://arxiv.org/abs/2307.12966): "Despite their notable performance, these models are prone to certain limitations such as misunderstanding human instructions, generating potentially biased content, or factually incorrect (hallucinated) information."
- id-0094 (T3, Abstract) — Zhuo et al., 2023, "Red teaming ChatGPT via Jailbreaking", [doi:10.48550/arxiv.2301.12867](https://doi.org/10.48550/arxiv.2301.12867), [link](http://arxiv.org/abs/2301.12867): "Observations indicate, however, that LLMs may exhibit social prejudice and toxicity, posing ethical and societal dangers of consequences resulting from irresponsibility."
- id-0106 (T3, Abstract) — Wen et al., 2023, "Unveiling the Implicit Toxicity in Large Language Models", [doi:10.18653/v1/2023.emnlp-main.84](https://doi.org/10.18653/v1/2023.emnlp-main.84): "Our findings suggest that LLMs pose a significant threat in generating undetectable implicit toxic outputs."
- id-0109 (T3, Abstract) — Yue et al., 2023, "TrustGPT", [doi:10.48550/arxiv.2306.11507](https://doi.org/10.48550/arxiv.2306.11507), [link](http://arxiv.org/abs/2306.11507): "TrustGPT provides a comprehensive evaluation of LLMs in three crucial areas: toxicity, bias, and value-alignment."
- id-0080 (T3, Abstract) — Wang et al., 2025, "CEB", [doi:10.48550/arxiv.2407.02408](https://doi.org/10.48550/arxiv.2407.02408), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/38e491559eb9e4cf31b8cd3a4e222436-Abstract-Conference.html): "concerns regarding the potential negative societal impacts of LLM-generated content have also arisen."


- Grade: High
- Contested: no
- Flagged: yes

Privacy and security weaknesses form a third group of risks. These include leakage of sensitive or training data, susceptibility to membership inference and data extraction, prompt extraction and indirect prompt injection, with ReAct-prompted GPT-4 agents vulnerable 24% of the time. Jailbreak and red-teaming attacks can also elicit harmful content despite safety measures.

Citations:

- id-0038 (T3, Abstract) — Yang, 2024, "Large language models privacy and security", [doi:10.54254/2755-2721/76/20240584](https://doi.org/10.54254/2755-2721/76/20240584): "this study places emphasis on the examination of privacy concerns that may emerge in the context of LLM's handling of personal and sensitive data. It also explores the potential hazards associated with information leakage and misuse, as well as the existing privacy safeguards and the obstacles encountered in their implementation."
- id-0068 (T3, Abstract) — Wang et al., 2025, "Unique Security and Privacy Threats of Large Language Models", [doi:10.1145/3764113](https://doi.org/10.1145/3764113): "However, LLMs have revealed a variety of privacy and security issues throughout their life cycle, drawing significant academic and industrial attention."
- id-0072 (T3, Abstract) — Agarwal et al., 2025, "Sensitive Data Extraction from Black Box Large Language Models", [doi:10.36227/techrxiv.175321762.23238855/v1](https://doi.org/10.36227/techrxiv.175321762.23238855/v1): "Through systematic analysis of membership inference attacks, prompt injection techniques, and model inversion methods, we demonstrate that current LLMs exhibit substantial susceptibility to data extraction attacks."
- id-0090 (T3, Abstract) — Yan et al., 2024, "On Protecting the Data Privacy of Large Language Models (LLMs)", [doi:10.1109/icmc60390.2024.00008](https://doi.org/10.1109/icmc60390.2024.00008): "When LLMs process and generate large amounts of data, there is a risk of leaking sensitive information, which may threaten data privacy."
- id-0105 (T3, Abstract) — Das et al., 2025, "Security and Privacy Challenges of Large Language Models", [doi:10.1145/3712001](https://doi.org/10.1145/3712001): "While offering significant advantages, these models are also vulnerable to security and privacy attacks, such as jailbreaking attacks, data poisoning attacks, and personally identifiable information leakage attacks."
- id-0075 (T3, Abstract) — Yao et al., 2024, "A survey on large language model (LLM) security and privacy", [doi:10.1016/j.hcc.2024.100211](https://doi.org/10.1016/j.hcc.2024.100211): "This paper explores the intersection of LLMs with security and privacy. Specifically, we investigate how LLMs positively impact security and privacy, potential risks and threats associated with their use, and inherent vulnerabilities within LLMs."
- id-0044 (T3, Abstract) — Zhan et al., 2024, "InjecAgent", [doi:10.18653/v1/2024.findings-acl.624](https://doi.org/10.18653/v1/2024.findings-acl.624): "We conduct a comprehensive evaluation of 30 different LLM agents and show that agents are vulnerable to IPI attacks, with ReAct-prompted GPT-4 vulnerable to attacks 24% of the time."
- id-0057 (T3, Abstract) — Zhang et al., 2023, "Effective Prompt Extraction from Language Models", [doi:10.48550/arxiv.2307.06865](https://doi.org/10.48550/arxiv.2307.06865), [link](http://arxiv.org/abs/2307.06865): "In experiments with 3 different sources of prompts and 11 underlying large language models, we find that simple text-based attacks can in fact reveal prompts with high probability."
- id-0059 (T3, Abstract) — Yu et al., 2023, "GPTFUZZER", [doi:10.48550/arxiv.2309.10253](https://doi.org/10.48550/arxiv.2309.10253), [link](http://arxiv.org/abs/2309.10253): "However, despite their considerable success, LLMs are not entirely reliable and can give detailed guidance on how to conduct harmful or illegal activities. While safety measures can reduce the risk of such outputs, adversarial jailbreak attacks can still exploit LLMs to produce harmful content."
- id-0077 (T3, Abstract) — Bhardwaj et al., 2023, "Red-Teaming Large Language Models using Chain of Utterances for Safety-Alignment", [doi:10.48550/arxiv.2308.09662](https://doi.org/10.48550/arxiv.2308.09662), [link](http://arxiv.org/abs/2308.09662): "We show that even widely deployed models are susceptible to the Chain of Utterances-based (CoU) prompting, jailbreaking closed source LLM-based systems such as GPT-4 and ChatGPT to unethically respond to more than 65% and 73% of harmful queries."
- id-0100 (T3, Abstract, sentence 1) — Deng et al., 2023, "Attack Prompt Generation for Red Teaming and Defending Large Language Models", [doi:10.18653/v1/2023.findings-emnlp.143](https://doi.org/10.18653/v1/2023.findings-emnlp.143): "Large language models (LLMs) are susceptible to red teaming attacks, which can induce LLMs to generate harmful content."
- id-0082 (T3, Abstract) — Derner et al., 2024, "A Security Risk Taxonomy for Prompt-Based Interaction With Large Language Models", [doi:10.1109/access.2024.3450388](https://doi.org/10.1109/access.2024.3450388): "The potential for exploitation by malicious actors, ranging from disinformation to data breaches and reputation damage, is substantial."


- Grade: High
- Contested: no
- Flagged: yes

Users may over-rely on confidently stated but wrong outputs, which creates a risk of over-reliance and automation bias. Longer explanations raised user confidence without improving accuracy. Faulty AI support sharply reduced performance on reasoning tasks, and erroneous recommendations degraded physicians' diagnostic performance even among AI-trained clinicians.

Citations:

- id-0040 (T3, Abstract) — Bo et al., 2025, "To Rely or Not to Rely? Evaluating Interventions for Appropriate Reliance on Large Language Models", [doi:10.1145/3706598.3714097](https://doi.org/10.1145/3706598.3714097): "Users may over-rely on LLM advice that is confidently stated but wrong, or under-rely due to mistrust."
- id-0054 (T3, Abstract, first sentence) — Kim et al., 2025, "Fostering Appropriate Reliance on Large Language Models", [doi:10.1145/3706598.3714020](https://doi.org/10.1145/3706598.3714020): "Large language models (LLMs) can produce erroneous responses that sound fluent and convincing, raising the risk that users will rely on these responses as if they were correct."
- id-0069 (T3, Abstract) — Steyvers et al., 2025, "What large language models know and what people think they know", [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "users tend to overestimate the accuracy of LLM responses when provided with default explanations. Moreover, longer explanations increased user confidence, even when the extra length did not improve answer accuracy."
- id-0070 (T3, Abstract, Conclusions and Relevance) — Qazi et al., 2025, "Automation Bias in Large Language Model Assisted Diagnostic Reasoning Among AI-Trained Physicians", [doi:10.1101/2025.08.23.25334280](https://doi.org/10.1101/2025.08.23.25334280): "This trial demonstrates that erroneous LLM recommendations significantly degrade physicians’ diagnostic performance by inducing automation bias, even in AI-trained physicians."
- id-0097 (T3, Abstract) — Cheng, 2024, "Applications of Large Language Models in Pathology", [doi:10.3390/bioengineering11040342](https://doi.org/10.3390/bioengineering11040342): "Caution must be exercised on how these models are integrated into clinical practice, as these models can produce hallucinations and incorrect results, and an over-reliance on artificial intelligence may lead to de-skilling and automation bias."
- id-0102 (T3, Abstract) — Wingerter et al., 2025, "Mitigating Automation Bias in Generative AI Through Nudges", [doi:10.1016/j.procs.2025.09.331](https://doi.org/10.1016/j.procs.2025.09.331): "Results indicate that participants who received faulty AI support performed significantly worse on CRT questions, answering fewer than half as many CRT items correctly compared to the control group without any support. This effect shows that users often uncritically accept AI outputs."
- id-0084 (T2, Abstract, final sentence) — Singhal et al., 2023, "Large language models encode clinical knowledge", [doi:10.1038/s41586-023-06291-2](https://doi.org/10.1038/s41586-023-06291-2): "Our human evaluations reveal limitations of today's models, reinforcing the importance of both evaluation frameworks and method development in creating safe, helpful LLMs for clinical applications."


- Grade: High
- Contested: no
- Flagged: yes

Broader taxonomies organise these harms into areas such as discrimination, information hazards, misinformation, malicious uses and human-computer interaction harms. Holistic evaluations also assess several of these dimensions together.

Citations:

- id-0108 (T3, Abstract) — Weidinger et al., 2022, "Taxonomy of Risks posed by Language Models", [doi:10.1145/3531146.3533088](https://doi.org/10.1145/3531146.3533088): "We identify twenty-one risks, drawing on expertise and literature from computer science, linguistics, and the social sciences. We situate these risks in our taxonomy of six risk areas: I. Discrimination, Hate speech and Exclusion, II. Information Hazards, III. Misinformation Harms, IV. Malicious Uses, V. Human-Computer Interaction Harms, and VI. Environmental and Socioeconomic harms."
- id-0053 (T3, Abstract) — Weidinger et al., 2021, "Ethical and social risks of harm from Language Models", [doi:10.48550/arxiv.2112.04359](https://doi.org/10.48550/arxiv.2112.04359), [link](http://arxiv.org/abs/2112.04359): "The first area concerns the perpetuation of stereotypes, unfair discrimination, exclusionary norms, toxic language, and lower performance by social group for LMs. The second focuses on risks from private data leaks or LMs correctly inferring sensitive information. The third addresses risks arising from poor, false or misleading information including in sensitive domains, and knock-on risks such as the erosion of trust in shared information."
- id-0092 (T3, Abstract) — Cui et al., 2024, "Risk Taxonomy, Mitigation, and Assessment Benchmarks of Large Language Model Systems", [doi:10.48550/arxiv.2401.05778](https://doi.org/10.48550/arxiv.2401.05778), [link](http://arxiv.org/abs/2401.05778): "Many studies have extensively investigated risks in LLM systems and developed the corresponding mitigation strategies."
- id-0041 (T2, Abstract) — Liang et al., 2022, "Holistic Evaluation of Language Models", [doi:10.48550/arxiv.2211.09110](https://doi.org/10.48550/arxiv.2211.09110), [link](http://arxiv.org/abs/2211.09110): "We measure 7 metrics (accuracy, calibration, robustness, fairness, bias, toxicity, and efficiency) for each of 16 core scenarios when possible (87.5% of the time)."

### Large language model outputs can be evaluated through factuality and hallucination benchmarks, calibration measurement, bias and toxicity benchmarks, structured human evaluation, and red-teaming, each with known strengths and limitations.

Claim id: `claim-replan-1-1`

- Grade: High
- Contested: no
- Flagged: yes

Outputs can be evaluated for factuality and hallucination using dedicated benchmarks and methods. These include HalluQA, TruthfulQA, FActScore, FEVER, HaluEval 2.0 and FACTOR, but surveys note persistent obstacles to automated factuality evaluation of open-ended text.

Citations:

- id-0115 (T2, Abstract) — Cheng et al., 2023, "Evaluating Hallucinations in Chinese Large Language Models", [doi:10.48550/arxiv.2310.03368](https://doi.org/10.48550/arxiv.2310.03368), [link](http://arxiv.org/abs/2310.03368): "In this paper, we establish a benchmark named HalluQA (Chinese Hallucination Question-Answering) to measure the hallucination phenomenon in Chinese large language models."
- id-0110 (T3, Abstract) — Anh-Hoang et al., 2025, "Survey and analysis of hallucinations in large language models", [doi:10.3389/frai.2025.1622292](https://doi.org/10.3389/frai.2025.1622292): "We evaluate state-of-the-art LLMs-including GPT-4, LLaMA 2, DeepSeek, and others-under various controlled prompting conditions, using established benchmarks (TruthfulQA, HallucinationEval) to judge factuality."
- id-0112 (T3, Abstract) — Zhang et al., 2025, "🧜Siren’s Song in the AI Ocean", [doi:10.1162/coli.a.16](https://doi.org/10.1162/coli.a.16): "We present taxonomies of the LLM hallucination phenomena and evaluation benchmarks, analyze existing approaches aiming at mitigating LLM hallucination, and discuss potential directions for future research."
- id-0121 (T3, Abstract) — Rahman et al., 2026, "Hallucination to truth", [doi:10.1007/s10462-025-11454-w](https://doi.org/10.1007/s10462-025-11454-w): "This review systematically analyzes how LLM-generated content is evaluated for factual accuracy by exploring key challenges such as hallucinations, dataset limitations, and the reliability of evaluation metrics."
- id-0123 (T3, Abstract, sentence 1) — Chen et al., 2024, "DiaHalu", [doi:10.18653/v1/2024.findings-emnlp.529](https://doi.org/10.18653/v1/2024.findings-emnlp.529): "Though large language models (LLMs) achieve significant success in recent years, the hallucination issue remains a challenge, and numerous benchmarks are proposed for hallucination detection."
- id-0126 (T3, Abstract) — Wang et al., 2025, "Survey on Factuality in Large Language Models", [doi:10.1145/3742420](https://doi.org/10.1145/3742420): "Our discussion then transitions to methodologies for evaluating LLM factuality, emphasizing key metrics, benchmarks, and studies."
- id-0130 (T3, Abstract) — Zhang et al., 2025, "Alleviating Hallucinations of Large Language Models through Induced Hallucinations", [doi:10.18653/v1/2025.findings-naacl.459](https://doi.org/10.18653/v1/2025.findings-naacl.459): "Experimental results on both discrimination-based and generation-based hallucination evaluation benchmarks, such as TruthfulQA and FActScore, demonstrate that our proposed ICD methods can effectively enhance the factuality of LLMs across various task formats, model sizes, and model families."
- id-0139 (T3, Abstract) — Chuang et al., 2024, "DoLa", [doi:10.48550/arxiv.2309.03883](https://doi.org/10.48550/arxiv.2309.03883), [link](https://proceedings.iclr.cc/paper_files/paper/2024/hash/edc36117f795ca52a0cbf6a7b3882859-Abstract-Conference.html): "DoLa consistently improves the truthfulness across multiple choices tasks and open-ended generation tasks, for example improving the performance of LLaMA family models on TruthfulQA by 12-17% absolute points"
- id-0150 (T3, Abstract) — Wang et al., 2024, "Factuality of Large Language Models", [doi:10.18653/v1/2024.emnlp-main.1088](https://doi.org/10.18653/v1/2024.emnlp-main.1088): "research on evaluating and improving the factuality of LLMs has attracted a lot of research attention recently. In this survey, we critically analyze existing work with the aim to identify the major challenges and their associated causes, pointing out to potential solutions for improving the factuality of LLMs, and analyzing the obstacles to automated factuality evaluation for open-ended text generation."
- id-0160 (T3, Abstract) — Rawte et al., 2023, "A Survey of Hallucination in Large Foundation Models", [doi:10.48550/arxiv.2309.05922](https://doi.org/10.48550/arxiv.2309.05922), [link](http://arxiv.org/abs/2309.05922): "The paper classifies various types of hallucination phenomena that are specific to LFMs and establishes evaluation criteria for assessing the extent of hallucination."
- id-0163 (T3, Abstract) — Muhlgay et al., 2023, "Generating Benchmarks for Factuality Evaluation of Language Models", [doi:10.48550/arxiv.2307.06908](https://doi.org/10.48550/arxiv.2307.06908), [link](http://arxiv.org/abs/2307.06908): "We propose FACTOR: Factual Assessment via Corpus TransfORmation, a scalable approach for evaluating LM factuality."
- id-0175 (T3, Abstract) — Liu et al., 2024, "A Survey on Hallucination in Large Vision-Language Models", [doi:10.48550/arxiv.2402.00253](https://doi.org/10.48550/arxiv.2402.00253), [link](http://arxiv.org/abs/2402.00253): "Subsequently, we outline the benchmarks and methodologies tailored specifically for evaluating hallucinations unique to LVLMs."
- id-0178 (T3, Abstract) — Ahadian et al., 2025, "A Survey on Hallucination in Large Language and Foundation Models", [doi:10.20944/preprints202504.1236.v2](https://doi.org/10.20944/preprints202504.1236.v2): "Additionally, we review key evaluation metrics and benchmarks, including FEVER, TruthfulQA, HALL-E, and Entity-Relationship-Based Hallucination Benchmarks (ERBench), which serve as standardized measures for assessing hallucination severity."
- id-0180 (T3, Abstract) — Li et al., 2024, "The Dawn After the Dark", [doi:10.18653/v1/2024.acl-long.586](https://doi.org/10.18653/v1/2024.acl-long.586): "Specially, we construct a new hallucination benchmark HaluEval 2.0, and design a simple yet effective detection method for LLM hallucinations."
- id-0181 (T3, Abstract) — Ji et al., 2023, "Survey of Hallucination in Natural Language Generation", [doi:10.1145/3571730](https://doi.org/10.1145/3571730): "many studies have been presented in measuring and mitigating hallucinated texts, but these have never been reviewed in a comprehensive manner before."
- id-0127 (T3, Abstract) — Tonmoy et al., 2024, "A Comprehensive Survey of Hallucination Mitigation Techniques in Large Language Models", [doi:10.48550/arxiv.2401.01313](https://doi.org/10.48550/arxiv.2401.01313), [link](http://arxiv.org/abs/2401.01313): "This paper presents a comprehensive survey of over 32 techniques developed to mitigate hallucination in LLMs."


- Grade: High
- Contested: no
- Flagged: yes

Calibration measurement is a second evaluation approach, using metrics such as Expected Calibration Error and Brier Score. It is recommended alongside accuracy because headline accuracy metrics can reward guessing over admitting uncertainty, and uneven overconfidence persists even in larger models.

Citations:

- id-0119 (T2, Abstract) — Liang et al., 2022, "Holistic Evaluation of Language Models", [doi:10.48550/arxiv.2211.09110](https://doi.org/10.48550/arxiv.2211.09110), [link](http://arxiv.org/abs/2211.09110): "We measure 7 metrics (accuracy, calibration, robustness, fairness, bias, toxicity, and efficiency) for each of 16 core scenarios when possible (87.5% of the time)."
- id-0125 (T3, Abstract, Conclusion) — Boie et al., 2026, "Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering", [doi:10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0): "We recommend incorporating calibration reporting into LLM evaluations, as larger models exhibit improved “self-knowledge”, but uneven overconfidence persists."
- id-0138 (T3, Abstract, penultimate sentence) — KOMSANI, 2026, "Proactive Trust Calibration for Large Language Models", [doi:10.56975/ijrti.v11i9.300739](https://doi.org/10.56975/ijrti.v11i9.300739): "The framework is designed to be evaluated using established hallucination and factuality benchmarks, with metrics including accuracy, Expected Calibration Error (ECE), Brier Score, F1-score, AUROC, and selective risk."
- id-0143 (T3, Abstract) — Geng et al., 2024, "A Survey of Confidence Estimation and Calibration in Large Language Models", [doi:10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366): "Assessing their confidence and calibrating them across different tasks can help mitigate risks and enable LLMs to produce better generations."
- id-0146 (T3, Abstract) — Steyvers et al., 2025, "What large language models know and what people think they know", [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "To earn human trust, LLMs must be well calibrated such that they can accurately assess and communicate the likelihood of their predictions being correct."
- id-0172 (T3, Abstract) — Kalai et al., 2026, "Evaluating large language models for accuracy incentivizes hallucinations", [doi:10.1038/s41586-026-10549-w](https://doi.org/10.1038/s41586-026-10549-w): "dominant headline metrics such as accuracy systematically reward guessing over admitting uncertainty."
- id-0184 (T3, Abstract) — Xia et al., 2025, "A Survey of Uncertainty Estimation Methods on Large Language Models", [doi:10.18653/v1/2025.findings-acl.1101](https://doi.org/10.18653/v1/2025.findings-acl.1101): "However, these models could offer biased, hallucinated, or non-factual responses camouflaged by their fluency and realistic appearance. Uncertainty estimation is the key method to address this challenge."


- Grade: High
- Contested: no
- Flagged: yes

Bias and toxicity benchmarks and metrics operate at the data, model and output levels and include bias scores, prompt-based toxicity metrics and suites such as TrustGPT. However, inconsistent metrics hinder comparison across datasets and models, and implicit toxicity can evade existing classifiers.

Citations:

- id-0124 (T2, Abstract) — Gallegos et al., 2024, "Bias and Fairness in Large Language Models", [doi:10.1162/coli_a_00524](https://doi.org/10.1162/coli_a_00524): "We then unify the literature by proposing three intuitive taxonomies, two for bias evaluation, namely, metrics and datasets, and one for mitigation."
- id-0113 (T3, Abstract) — Manvi et al., 2024, "Large Language Models are Geographically Biased", [doi:10.48550/arxiv.2402.02680](https://doi.org/10.48550/arxiv.2402.02680), [link](https://proceedings.mlr.press/v235/manvi24a.html): "Finally, we introduce a bias score to quantify this and find that there is significant variation in the magnitude of bias across existing LLMs."
- id-0120 (T3, Abstract) — Chu et al., 2024, "Fairness in Large Language Models", [doi:10.1145/3682112.3682117](https://doi.org/10.1145/3682112.3682117): "summarizing metrics for evaluating bias in LLMs and existing algorithms for promoting fairness. Furthermore, resources for evaluating bias in LLMs, including toolkits and datasets, are summarized."
- id-0128 (T3, Abstract) — Guo et al., 2026, "Bias in Large Language Models", [doi:10.3390/electronics15091824](https://doi.org/10.3390/electronics15091824): "The review critically assesses a range of bias evaluation methods, including data-level, model-level, and output-level approaches, providing researchers with a robust toolkit for bias detection."
- id-0134 (T3, Abstract) — Esiobu et al., 2023, "ROBBIE", [doi:10.18653/v1/2023.emnlp-main.230](https://doi.org/10.18653/v1/2023.emnlp-main.230): "a comparison of 6 different prompt-based bias and toxicity metrics across 12 demographic axes and 5 families of generative LLMs."
- id-0157 (T3, Abstract) — Wang et al., 2025, "CEB", [doi:10.48550/arxiv.2407.02408](https://doi.org/10.48550/arxiv.2407.02408), [link](https://proceedings.iclr.cc/paper_files/paper/2025/hash/38e491559eb9e4cf31b8cd3a4e222436-Abstract-Conference.html): "existing bias evaluation efforts often focus on only a particular type of bias and employ inconsistent evaluation metrics, leading to difficulties in comparison across different datasets and LLMs."
- id-0158 (T3, Abstract) — Giuseppe et al., 2025, "BeaverTails-IT", [link](https://ceur-ws.org/Vol-4112/59_main_long.pdf): "Our benchmark enables the preliminary evaluation of Italian LLMs across key safety dimensions such as toxicity, bias, and ethical compliance."
- id-0165 (T3, Abstract) — Kotek et al., 2023, "Gender bias and stereotypes in Large Language Models", [doi:10.1145/3582269.3615599](https://doi.org/10.1145/3582269.3615599): "We use a simple paradigm to test the presence of gender bias, building on but differing from WinoBias, a commonly used gender bias dataset, which is likely to be included in the training data of current LLMs."
- id-0186 (T3, Abstract) — Yue et al., 2023, "TrustGPT", [doi:10.48550/arxiv.2306.11507](https://doi.org/10.48550/arxiv.2306.11507), [link](http://arxiv.org/abs/2306.11507): "TrustGPT provides a comprehensive evaluation of LLMs in three crucial areas: toxicity, bias, and value-alignment."
- id-0183 (T3, Abstract) — Wen et al., 2023, "Unveiling the Implicit Toxicity in Large Language Models", [doi:10.18653/v1/2023.emnlp-main.84](https://doi.org/10.18653/v1/2023.emnlp-main.84): "While recent studies primarily focus on probing toxic outputs that can be easily detected with existing toxicity classifiers, we show that LLMs can generate diverse implicit toxic outputs that are exceptionally difficult to detect via simply zero-shot prompting."
- id-0171 (T3, Abstract) — Zhuo et al., 2023, "Red teaming ChatGPT via Jailbreaking", [doi:10.48550/arxiv.2301.12867](https://doi.org/10.48550/arxiv.2301.12867), [link](http://arxiv.org/abs/2301.12867): "We analyze ChatGPT comprehensively from four perspectives: 1) \textit{Bias} 2) \textit{Reliability} 3) \textit{Robustness} 4) \textit{Toxicity}. In accordance with our stated viewpoints, we empirically benchmark ChatGPT on multiple sample datasets. We find that a significant number of ethical risks cannot be addressed by existing benchmarks, and hence illustrate them via additional case studies."


- Grade: High
- Contested: no
- Flagged: yes

Structured human evaluation complements automated benchmarks. Examples include multi-axis frameworks that rate factuality, reasoning, possible harm and bias, blinded expert rubrics in clinical settings, and controlled user experiments that measure reliance and critical reflection.

Citations:

- id-0161 (T2, Abstract) — Singhal et al., 2023, "Large language models encode clinical knowledge", [doi:10.1038/s41586-023-06291-2](https://doi.org/10.1038/s41586-023-06291-2): "Attempts to assess the clinical knowledge of models typically rely on automated evaluations based on limited benchmarks. Here, to address these limitations, we present MultiMedQA, a benchmark combining six existing medical question answering datasets spanning professional medicine, research and consumer queries and a new dataset of medical questions searched online, HealthSearchQA. We propose a human evaluation framework for model answers along multiple axes including factuality, comprehension, reasoning, possible harm and bias."
- id-0147 (T3, Abstract, Main Outcomes and Measures) — Qazi et al., 2025, "Automation Bias in Large Language Model Assisted Diagnostic Reasoning Among AI-Trained Physicians", [doi:10.1101/2025.08.23.25334280](https://doi.org/10.1101/2025.08.23.25334280): "assessed by three blinded physicians using an expert-validated rubric to evaluate: differential diagnosis accuracy, appropriateness of supporting and opposing evidence, and quality of recommended diagnostic steps."
- id-0118 (T3, Abstract) — Bo et al., 2025, "To Rely or Not to Rely? Evaluating Interventions for Appropriate Reliance on Large Language Models", [doi:10.1145/3706598.3714097](https://doi.org/10.1145/3706598.3714097): "We benchmark the performance of three relevant interventions by conducting a randomized online experiment with 400 participants attempting two challenging tasks: LSAT logical reasoning and image-based numerical estimation."
- id-0132 (T3, Abstract) — Kim et al., 2025, "Fostering Appropriate Reliance on Large Language Models", [doi:10.1145/3706598.3714020](https://doi.org/10.1145/3706598.3714020): "Through a large-scale, pre-registered, controlled experiment (N=308), we isolate and study the effects of these features on users’ reliance, accuracy, and other measures."
- id-0179 (T3, Abstract) — Wingerter et al., 2025, "Mitigating Automation Bias in Generative AI Through Nudges", [doi:10.1016/j.procs.2025.09.331](https://doi.org/10.1016/j.procs.2025.09.331): "This paper presents a quantitative experiment employing the Cognitive Reflection Test (CRT) to measure whether users critically reflect on AI-generated responses."
- id-0174 (T3, Abstract) — Cheng, 2024, "Applications of Large Language Models in Pathology", [doi:10.3390/bioengineering11040342](https://doi.org/10.3390/bioengineering11040342): "LLMs have immense potential in transforming pathology practice and education, but these models are not infallible, so any artificial intelligence generated content must be verified with reputable sources."


- Grade: High
- Contested: no
- Flagged: yes

Red-teaming, both manual and automated, probes models for harmful behaviour before it reaches users, using tools such as RED-EVAL, GPTFuzz and InjecAgent. These approaches are limited by the cost and quality of attack construction and by the need for a reliable way to classify undesirable outputs.

Citations:

- id-0173 (T2, Abstract) — Stephen et al., 2023, "Explore, Establish, Exploit", [doi:10.48550/arxiv.2306.09442](https://doi.org/10.48550/arxiv.2306.09442), [link](http://arxiv.org/abs/2306.09442): "Prior work has introduced automated tools that elicit harmful outputs to identify these risks. While this is a valuable step toward securing models, these approaches rely on a pre-existing way to efficiently classify undesirable outputs."
- id-0154 (T3, Abstract) — Bhardwaj et al., 2023, "Red-Teaming Large Language Models using Chain of Utterances for Safety-Alignment", [doi:10.48550/arxiv.2308.09662](https://doi.org/10.48550/arxiv.2308.09662), [link](http://arxiv.org/abs/2308.09662): "In this work, we propose a new safety evaluation benchmark RED-EVAL that carries out red-teaming."
- id-0164 (T3, Abstract, final sentence) — Perez et al., 2022, "Red Teaming Language Models with Language Models", [doi:10.18653/v1/2022.emnlp-main.225](https://doi.org/10.18653/v1/2022.emnlp-main.225): "Overall, LM-based red teaming is one promising tool (among many needed) for finding and fixing diverse, undesirable LM behaviors before impacting users."
- id-0137 (T3, Abstract) — Yu et al., 2023, "GPTFUZZER", [doi:10.48550/arxiv.2309.10253](https://doi.org/10.48550/arxiv.2309.10253), [link](http://arxiv.org/abs/2309.10253): "Instead of manual engineering, GPTFuzz automates the generation of jailbreak templates for red-teaming LLMs."
- id-0122 (T3, Abstract) — Zhan et al., 2024, "InjecAgent", [doi:10.18653/v1/2024.findings-acl.624](https://doi.org/10.18653/v1/2024.findings-acl.624): "In this work, we introduce InjecAgent, a benchmark designed to assess the vulnerability of tool-integrated LLM agents to IPI attacks."
- id-0135 (T3, Abstract) — Zhang et al., 2023, "Effective Prompt Extraction from Language Models", [doi:10.48550/arxiv.2307.06865](https://doi.org/10.48550/arxiv.2307.06865), [link](http://arxiv.org/abs/2307.06865): "In this paper, we present a framework for systematically measuring the effectiveness of these attacks."
- id-0177 (T3, Abstract) — Deng et al., 2023, "Attack Prompt Generation for Red Teaming and Defending Large Language Models", [doi:10.18653/v1/2023.findings-emnlp.143](https://doi.org/10.18653/v1/2023.findings-emnlp.143): "Previous research constructs attack prompts via manual or automatic methods, which have their own limitations on construction cost and quality."
- id-0149 (T3, Abstract) — Agarwal et al., 2025, "Sensitive Data Extraction from Black Box Large Language Models", [doi:10.36227/techrxiv.175321762.23238855/v1](https://doi.org/10.36227/techrxiv.175321762.23238855/v1): "We evaluate the effectiveness of different attack methodologies and examine existing defense mechanisms, including differential privacy, output filtering, and prompt sanitization."


- Grade: High
- Contested: no
- Flagged: yes

Surveys of risk assessment, privacy protection and security threats review existing benchmarks and defences, and identify gaps in the current toolkit for evaluating language model risks.

Citations:

- id-0131 (T3, Abstract, final sentence) — Weidinger et al., 2021, "Ethical and social risks of harm from Language Models", [doi:10.48550/arxiv.2112.04359](https://doi.org/10.48550/arxiv.2112.04359), [link](http://arxiv.org/abs/2112.04359): "We highlight directions for further research, particularly on expanding the toolkit for assessing and evaluating the outlined risks in LMs."
- id-0185 (T3, Abstract, final sentence) — Weidinger et al., 2022, "Taxonomy of Risks posed by Language Models", [doi:10.1145/3531146.3533088](https://doi.org/10.1145/3531146.3533088): "We close by highlighting challenges and directions for further research on risk evaluation and mitigation with the goal of ensuring that language models are developed responsibly."
- id-0153 (T3, Abstract) — Rauh et al., 2022, "Characteristics of Harmful Text", [doi:10.52202/068431-1793](https://doi.org/10.52202/068431-1793): "We then use these characteristics as a lens to identify trends and gaps in existing benchmarks."
- id-0169 (T3, Abstract) — Cui et al., 2024, "Risk Taxonomy, Mitigation, and Assessment Benchmarks of Large Language Model Systems", [doi:10.48550/arxiv.2401.05778](https://doi.org/10.48550/arxiv.2401.05778), [link](http://arxiv.org/abs/2401.05778): "Furthermore, we review prevalent benchmarks, aiming to facilitate the risk assessment of LLM systems."
- id-0170 (T3, Abstract) — Wang et al., 2023, "Aligning Large Language Models with Human", [doi:10.48550/arxiv.2307.12966](https://doi.org/10.48550/arxiv.2307.12966), [link](http://arxiv.org/abs/2307.12966): "(3) Model Evaluation: the methods for evaluating the effectiveness of these human-aligned LLMs, presenting a multifaceted approach towards their assessment."
- id-0116 (T3, Abstract) — Yang, 2024, "Large language models privacy and security", [doi:10.54254/2755-2721/76/20240584](https://doi.org/10.54254/2755-2721/76/20240584): "The paper does a comprehensive literature study to thoroughly examine the fundamental principles of LLM."
- id-0145 (T3, Abstract) — Wang et al., 2025, "Unique Security and Privacy Threats of Large Language Models", [doi:10.1145/3764113](https://doi.org/10.1145/3764113): "Given that current surveys lack a clear taxonomy of unique threat models across diverse scenarios, we emphasize the unique privacy and security threats associated with four specific scenarios: pre-training, fine-tuning, deployment, and LLM-based agents."
- id-0152 (T3, Abstract) — Yao et al., 2024, "A survey on large language model (LLM) security and privacy", [doi:10.1016/j.hcc.2024.100211](https://doi.org/10.1016/j.hcc.2024.100211): "This paper explores the intersection of LLMs with security and privacy."
- id-0159 (T3, Abstract) — Derner et al., 2024, "A Security Risk Taxonomy for Prompt-Based Interaction With Large Language Models", [doi:10.1109/access.2024.3450388](https://doi.org/10.1109/access.2024.3450388): "This paper addresses a gap in current research by specifically focusing on security risks posed by LLMs within the prompt-based interaction scheme, which extends beyond the widely covered ethical and societal implications."
- id-0167 (T3, Abstract) — Yan et al., 2024, "On Protecting the Data Privacy of Large Language Models (LLMs)", [doi:10.1109/icmc60390.2024.00008](https://doi.org/10.1109/icmc60390.2024.00008): "Subsequently, we conduct an assessment of the privacy protection mechanisms employed by LLMs at various stages, followed by a detailed examination of their efficacy and constraints."
- id-0182 (T3, Abstract) — Das et al., 2025, "Security and Privacy Challenges of Large Language Models", [doi:10.1145/3712001](https://doi.org/10.1145/3712001): "This survey provides a thorough review of the security and privacy challenges of LLMs, along with the application-based risks in various domains, such as transportation, education, and healthcare."

## Flagged claims

None. The released claims are listed under Findings and labelled as flagged.

## Contested claims and decisions

None.

## Decisions

- The researcher (Nov 27 2026): broaden from the bias/toxicity child to the full risk and evaluation landscape.
- Approved by the researcher (Nov 27 2026); envelope 2 rounds / $1.50
- The researcher (Nov 27 2026): release revision 2 flagged; Critic objections on record (unanchored figures, unsupported superlative, overgeneralised single studies). Evidence mostly T3/abstract-level.

## Limitations

- Most evidence records are T3 and are drawn from abstracts only, so specific figures and methods have not been checked against full texts.
- Both claims carry the reason code UNVERIFIABLE in the packet, so independent verification of the synthesis was not possible.
- Several sources address specific domains (clinical practice, Chinese-language models, Italian models) or vision-language models, which may limit how far their findings generalise to large language models in general.
- Many evaluation sources are neutral in stance and describe methods rather than validate them, so the relative strengths of each evaluation approach are summarised rather than compared quantitatively.

## Sources excluded or de-prioritised

- 032ed4741fc24d04877a876da0555951 | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | OFF_TOPIC | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- 0813855e9a144d60a944ac274c6fb134 | "Navigating the Sea of LLM Evaluation: Investigating Bias in Toxicity Benchmarks" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2605.10639](https://doi.org/10.48550/arxiv.2605.10639), [link](https://arxiv.org/abs/2605.10639)
- 113040eb0dde479fa47470103c2339c7 | "Calibrating Uncertainty: A Calibration Audit of Large Language Models for Cardiovascular Risk Estimation with Real-Time Error Warning" | corroborative | BELOW_CUTOFF | [doi:10.5281/zenodo.21970824](https://doi.org/10.5281/zenodo.21970824)
- 153f3afa26cc4c1fa0b096d78d2bc3cc | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | DUPLICATE (same_doi:032ed4741fc24d04877a876da0555951) | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- 1717c0c928224b1a8a1c8bc2bb8e8105 | "From language to action: a review of large language models as autonomous agents and tool users" | excluded | OFF_TOPIC | [doi:10.1007/s10462-025-11471-9](https://doi.org/10.1007/s10462-025-11471-9)
- 36b183f8726f4ad0a035fa40c08c729f | "Rethinking Legal Compliance Automation: Opportunities with Large Language Models" | excluded | OFF_TOPIC | [doi:10.1109/re59067.2024.00051](https://doi.org/10.1109/re59067.2024.00051)
- 4e243d777e554df7a47327a7d889d0b4 | "Navigating the Risks and Safeguards of Large Language Models (LLMs): Addressing Data Privacy, Security, and Ethical Concerns" | corroborative | BELOW_CUTOFF | [link](http://hdl.handle.net/10362/190605)
- 4e9016a5063b428c88c922072c751085 | "Can Large Language Models Be an Alternative to Human Evaluations?" | excluded | OFF_TOPIC | [doi:10.18653/v1/2023.acl-long.870](https://doi.org/10.18653/v1/2023.acl-long.870)
- 53ba6cd0f0944b998f0e4a224ff939df | "Bias and Fairness in Large Language Models: A Survey" | excluded | DUPLICATE (same_doi:2e8c4126b0044ec69c91aaf1645a38ab) | [doi:10.1162/coli_a_00524](https://doi.org/10.1162/coli_a_00524)
- 55c7f3f14bbc4170bdceebb27fc6d9aa | "Mitigating Societal Harms in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.18653/v1/2023.emnlp-tutorial.5](https://doi.org/10.18653/v1/2023.emnlp-tutorial.5)
- 5618064a38a144cba62f3977b398c767 | "Toward a Philosophical Taxonomy of Bias in Large Language Models: A Survey" | excluded | OFF_TOPIC | [doi:10.36227/techrxiv.177273600.04458982/v1](https://doi.org/10.36227/techrxiv.177273600.04458982/v1)
- 5d2845e7d24441c5a1d92dfa97ccc35c | "Mind the Confidence Gap: Overconfidence, Calibration, and Distractor Effects in Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2502.11028](https://doi.org/10.48550/arxiv.2502.11028), [link](https://openreview.net/forum?id=lyaHnHDdZl)
- 670bbfe5417049e285d13128f289f151 | "Operationalizing a Threat Model for Red-Teaming Large Language Models (LLMs)" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2407.14937](https://doi.org/10.48550/arxiv.2407.14937), [link](https://openreview.net/pdf?id=sSAp8ITBpC)
- 686b74d2ebff4a4b99ea31a442dfd58a | "A comprehensive taxonomy of hallucinations in Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2508.01781](https://doi.org/10.48550/arxiv.2508.01781), [link](http://arxiv.org/abs/2508.01781)
- 68b595f9ec1e452db9f6f4705215de7d | "Red Teaming Language Model Detectors with Language Models" | excluded | OFF_TOPIC | [doi:10.1162/tacl_a_00639](https://doi.org/10.1162/tacl_a_00639)
- 6f92b84f4fe048aa9193745ca27db51d | "Large Language Models: A Survey" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2402.06196](https://doi.org/10.48550/arxiv.2402.06196), [link](http://arxiv.org/abs/2402.06196)
- 74f457c36c3e4d8e8f14a32715d22378 | "Privacy Issues in Large Language Models: A Survey" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2312.06717](https://doi.org/10.48550/arxiv.2312.06717), [link](http://arxiv.org/abs/2312.06717)
- 7b84c9c0759641169eeb8b3179b1d70b | "Uncertainty Quantification and Confidence Calibration in Large Language Models: A Survey" | excluded | OFF_TOPIC | [doi:10.1145/3711896.3736569](https://doi.org/10.1145/3711896.3736569)
- 8038cf29236d4fedaf0903a3b95b0523 | "GPT4AIGChip: Towards Next-Generation AI Accelerator Design Automation via Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.1109/iccad57390.2023.10323953](https://doi.org/10.1109/iccad57390.2023.10323953)
- 8d51d2a2abba4318b43cae7cd2d6fb80 | "Large language models hallucination: A comprehensive survey" | pending | NO_TEXT (no_extractable_text) | [doi:10.1016/j.cosrev.2026.100970](https://doi.org/10.1016/j.cosrev.2026.100970)
- 8fd966710eb34f98ab051d71ff21a79e | "On the Dangers of Stochastic Parrots: Can Language Models Be Too Big?" | admitted | UNVERIFIABLE (locator_mismatch) | [doi:10.1145/3442188.3445922](https://doi.org/10.1145/3442188.3445922), [link](https://dl.acm.org/doi/pdf/10.1145/3442188.3445922#.pdf)
- 9e17565849e549ed87f7bb842225986a | "Holistic Evaluation of Language Models" | excluded | DUPLICATE (same_arxiv:1b3d9ac77fec400384890187613ef3e4) | doi:2211.09110v2, [link](https://arxiv.org/pdf/2211.09110)
- a529f1053a62438b8baecb9189218802 | "Systematic Evaluation of Uncertainty Estimation Methods in Large Language Models" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2510.20460](https://doi.org/10.48550/arxiv.2510.20460), [link](http://arxiv.org/abs/2510.20460)
- abccbb8c7ea241aeb88761af7a6935b3 | "Towards Harmonized Uncertainty Estimation for Large Language Models" | excluded | OFF_TOPIC | [doi:10.18653/v1/2025.acl-long.1118](https://doi.org/10.18653/v1/2025.acl-long.1118)
- ba0b454007e342d893a83878daba40e2 | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | OFF_TOPIC | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- d407127c4437437d9fdf95c967135380 | "Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2302.09664](https://doi.org/10.48550/arxiv.2302.09664), [link](https://openreview.net/forum?id=VD-AYtP0dve)
- e6800bf7cc6f4334b507dd18c076f15b | "Revisiting Uncertainty Estimation and Calibration of Large Language Models" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2505.23854](https://doi.org/10.48550/arxiv.2505.23854), [link](https://ora.ox.ac.uk/objects/uuid:602ae47f-1fbc-456a-af2e-bd0b12eaad8d/files/st722hc22q)
- fd33c4e1075747e89e4041bf114aa5a3 | "Automatic Evaluation of Hallucinations in Large Language Models with Semantic Inference" | corroborative | BELOW_CUTOFF | [doi:10.1007/978-3-032-10486-1_35](https://doi.org/10.1007/978-3-032-10486-1_35)

Retrieved: 87. Cited: 59. Excluded or de-prioritised: 28. Unaccounted: 0.

## Reproducibility

- Run id: 26630f83c1c08fd3
- Policy schema version: 1
- LLM mode: live
- Researcher model: claude-opus-5-5 (anthropic)
- Extractor-Evaluator model: claude-sonnet-5-5 (anthropic)
- Critic model: grok-4.7 (xai)
- Synthesizer model: claude-opus-5-5 (anthropic)

## References

Unique cited sources (59), corresponding to 118 evidence records. Each entry lists authors, year, title, venue, tier, DOI, link, and the evidence IDs that cite it. Each source is listed once.

1. Laura Weidinger; John Mellor; Maribeth Rauh; Conor Griffin; Jonathan Uesato; Po-Sen Huang; Myra Cheng; Mia Glaese; Borja Balle; Atoosa Kasirzadeh; Zac Kenton; Sasha Brown; Will Hawkins; Tom Stepleton; Courtney Biles; Abeba Birhane; Haas, Julia; Laura Rimell; Lisa Anne Hendricks; Isaac, William; Sean Legassick; Geoffrey Irving; Iason Gabriel (2021). *Ethical and social risks of harm from Language Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2112.04359](https://doi.org/10.48550/arxiv.2112.04359). Link: <http://arxiv.org/abs/2112.04359>. Evidence IDs: id-0053, id-0131.

2. Percy Liang; Rishi Bommasani; Tong Lee; Dimitris Tsipras; Dilara Soylu; Michihiro Yasunaga; Yian Zhang; Deepak Narayanan; Yuhuai Wu; Ananya Kumar; Newman, Benjamin; Binhang Yuan; Bobby Yan; Ce Zhang; Christian Cosgrove; Christopher D. Manning; Christopher Ré; Diana Acosta-Navas; Drew A. Hudson; Eric Zelikman; Esin Durmus; Faisal Ladhak; Frieda Rong; Hongyu Ren; Huaxiu Yao; Jue Wang; Keshav Santhanam; Laurel Orr; Lucia Zheng; Mert Yüksekgönül; Mirac Süzgün; Nathan Kim; Neel Guha; Niladri S. Chatterji; Omar Khattab; Peter Henderson; Qian Huang; Ryan Chi; Sang Michael Xie; Shibani Santurkar; Surya Ganguli; Tatsunori Hashimoto; Thomas Icard; Tianyi Zhang; Vishrav Chaudhary; William Yang Wang; Xuechen Li; Yifan Mai; Yuhui Zhang; Yuta Koreeda (2022). *Holistic Evaluation of Language Models*. arXiv. Tier: T2. DOI: [10.48550/arxiv.2211.09110](https://doi.org/10.48550/arxiv.2211.09110). Link: <http://arxiv.org/abs/2211.09110>. Evidence IDs: id-0041, id-0119.

3. Maribeth Rauh; John Mellor; Jonathan Uesato; Po-Sen Huang; Johannes Welbl; Laura Weidinger; Sumanth Dathathri; Amelia Glaese; Geoffrey Irving; Iason Gabriel; William Samuel Isaac; Lisa Anne Hendricks (2022). *Characteristics of Harmful Text: Towards Rigorous Benchmarking of Language Models*. neural information processing systems. Tier: T3. DOI: [10.52202/068431-1793](https://doi.org/10.52202/068431-1793). Link: <https://doi.org/10.52202/068431-1793>. Evidence IDs: id-0076, id-0153.

4. Ethan Perez; Saffron Huang; Francis Song; Trevor Y. Cai; Roman Ring; John Aslanides; Amelia Glaese; Nat McAleese; Geoffrey Irving (2022). *Red Teaming Language Models with Language Models*. Conference on Empirical Methods in Natural Language Processing (EMNLP). Tier: T3. DOI: [10.18653/v1/2022.emnlp-main.225](https://doi.org/10.18653/v1/2022.emnlp-main.225). Link: <https://doi.org/10.18653/v1/2022.emnlp-main.225>. Evidence IDs: id-0087, id-0164.

5. Laura Weidinger; Jonathan Uesato; Maribeth Rauh; Conor Griffin; Po-Sen Huang; John Mellor; Amelia Glaese; Myra Cheng; Borja Balle; Atoosa Kasirzadeh; Courtney Biles; Sasha Brown; Zac Kenton; Will Hawkins; Tom Stepleton; Abeba Birhane; Lisa Anne Hendricks; Laura Rimell; William Samuel Isaac; Julia Haas; Sean Legassick; Geoffrey Irving; Iason Gabriel (2022). *Taxonomy of Risks posed by Language Models*. ACM Conference on Fairness, Accountability, and Transparency (FAccT). Tier: T3. DOI: [10.1145/3531146.3533088](https://doi.org/10.1145/3531146.3533088). Link: <https://doi.org/10.1145/3531146.3533088>. Evidence IDs: id-0108, id-0185.

6. Qinyuan Cheng; Tianxiang Sun; Wenwei Zhang; Siyin Wang; Xiangyang Liu; Mozhi Zhang; Junliang He; Mianqiu Huang; Zhangyue Yin; Kai Chen; Xipeng Qiu (2023). *Evaluating Hallucinations in Chinese Large Language Models*. arXiv. Tier: T2. DOI: [10.48550/arxiv.2310.03368](https://doi.org/10.48550/arxiv.2310.03368). Link: <http://arxiv.org/abs/2310.03368>. Evidence IDs: id-0037, id-0115.

7. David Esiobu; Xiaoqing Tan; Saghar Hosseini; Megan Ung; Yuchen Zhang; Jude Fernandes; Jane Dwivedi-Yu; Eleonora Presani; Adina Williams; Eric Smith (2023). *ROBBIE: Robust Bias Evaluation of Large Generative Language Models*. Conference on Empirical Methods in Natural Language Processing (EMNLP). Tier: T3. DOI: [10.18653/v1/2023.emnlp-main.230](https://doi.org/10.18653/v1/2023.emnlp-main.230). Link: <https://doi.org/10.18653/v1/2023.emnlp-main.230>. Evidence IDs: id-0056, id-0134.

8. Yiming Zhang; Carlini, Nicholas; Ippolito, Daphne (2023). *Effective Prompt Extraction from Language Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2307.06865](https://doi.org/10.48550/arxiv.2307.06865). Link: <http://arxiv.org/abs/2307.06865>. Evidence IDs: id-0057, id-0135.

9. Jiahao Yu; Xingwei Lin; Yu, Zheng; Xing, Xinyu (2023). *GPTFUZZER: Red Teaming Large Language Models with Auto-Generated Jailbreak Prompts*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2309.10253](https://doi.org/10.48550/arxiv.2309.10253). Link: <http://arxiv.org/abs/2309.10253>. Evidence IDs: id-0059, id-0137.

10. Rishabh Bhardwaj; Soujanya Poria (2023). *Red-Teaming Large Language Models using Chain of Utterances for Safety-Alignment*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2308.09662](https://doi.org/10.48550/arxiv.2308.09662). Link: <http://arxiv.org/abs/2308.09662>. Evidence IDs: id-0077, id-0154.

11. Vipula Rawte; Amit Sheth; Das, Amitava (2023). *A Survey of Hallucination in Large Foundation Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2309.05922](https://doi.org/10.48550/arxiv.2309.05922). Link: <http://arxiv.org/abs/2309.05922>. Evidence IDs: id-0083, id-0160.

12. Karan Singhal; Shekoofeh Azizi; Tao Tu; S. Sara Mahdavi; Jason Wei; Hyung Won Chung; Nathan Scales; Ajay Kumar Tanwani; Heather J. Cole-Lewis; Stephen Pfohl; Perry W. Payne; Martin G. Seneviratne; Paul R Gamble; Christopher J. Kelly; Abubakr Babiker; Nathanael Schärli; Aakanksha Chowdhery; Philip Mansfield; Dina Demner‐Fushman; Blaise Agüera y Arcas; Dale R. Webster; Greg S. Corrado; Yossi Matias; Katherine Chou; Juraj Gottweis; Nenad Tomašev; Yun Liu; Alvin Rajkomar; Joelle K. Barral; Christopher Semturs; Alan Karthikesalingam; Vivek Natarajan (2023). *Large language models encode clinical knowledge*. Nature. Tier: T2. DOI: [10.1038/s41586-023-06291-2](https://doi.org/10.1038/s41586-023-06291-2). Link: <https://doi.org/10.1038/s41586-023-06291-2>. Evidence IDs: id-0084, id-0161.

13. Dor Muhlgay; Ori Ram; Inbal Magar; Yoav Levine; Nir Ratner; Yonatan Belinkov; Omri Abend; Kevin Leyton‐Brown; Amnon Shashua; Yoav Shoham (2023). *Generating Benchmarks for Factuality Evaluation of Language Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2307.06908](https://doi.org/10.48550/arxiv.2307.06908). Link: <http://arxiv.org/abs/2307.06908>. Evidence IDs: id-0086, id-0163.

14. Hadas Kotek; Rikker Dockum; David Sun (2023). *Gender bias and stereotypes in Large Language Models*. ACM Collective Intelligence Conference (CI). Tier: T3. DOI: [10.1145/3582269.3615599](https://doi.org/10.1145/3582269.3615599). Link: <https://doi.org/10.1145/3582269.3615599>. Evidence IDs: id-0088, id-0165.

15. Yufei Wang; Wanjun Zhong; Liangyou Li; Fei Mi; Xingshan Zeng; Wenyong Huang; Lifeng Shang; Xin Jiang; Liu, Qun (2023). *Aligning Large Language Models with Human: A Survey*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2307.12966](https://doi.org/10.48550/arxiv.2307.12966). Link: <http://arxiv.org/abs/2307.12966>. Evidence IDs: id-0093, id-0170.

16. Terry Yue Zhuo; Yujin Huang; Chunyang Chen; Zhenchang Xing (2023). *Red teaming ChatGPT via Jailbreaking: Bias, Robustness, Reliability and Toxicity*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2301.12867](https://doi.org/10.48550/arxiv.2301.12867). Link: <http://arxiv.org/abs/2301.12867>. Evidence IDs: id-0094, id-0171.

17. Casper, Stephen; Jason Lin; Joe Kwon; Gatlen Culp; Dylan Hadfield-Menell (2023). *Explore, Establish, Exploit: Red Teaming Language Models from Scratch*. arXiv. Tier: T2. DOI: [10.48550/arxiv.2306.09442](https://doi.org/10.48550/arxiv.2306.09442). Link: <http://arxiv.org/abs/2306.09442>. Evidence IDs: id-0096, id-0173.

18. Boyi Deng; Wenjie Wang; Fuli Feng; Yang Deng; Qifan Wang; Xiangnan He (2023). *Attack Prompt Generation for Red Teaming and Defending Large Language Models*. Findings of the Association for Computational Linguistics: EMNLP (Findings of EMNLP). Tier: T3. DOI: [10.18653/v1/2023.findings-emnlp.143](https://doi.org/10.18653/v1/2023.findings-emnlp.143). Link: <https://doi.org/10.18653/v1/2023.findings-emnlp.143>. Evidence IDs: id-0100, id-0177.

19. Ziwei Ji; Nayeon Lee; Rita Frieske; Tiezheng Yu; Dan Su; Yan Xu; Etsuko Ishii; Ye Jin Bang; Andrea Madotto; Pascale Fung (2023). *Survey of Hallucination in Natural Language Generation*. ACM Computing Surveys. Tier: T3. DOI: [10.1145/3571730](https://doi.org/10.1145/3571730). Link: <https://doi.org/10.1145/3571730>. Evidence IDs: id-0104, id-0181.

20. Jiaxin Wen; Pei Ke; Hao Sun; Zhexin Zhang; Chengfei Li; Jinfeng Bai; Minlie Huang (2023). *Unveiling the Implicit Toxicity in Large Language Models*. Conference on Empirical Methods in Natural Language Processing (EMNLP). Tier: T3. DOI: [10.18653/v1/2023.emnlp-main.84](https://doi.org/10.18653/v1/2023.emnlp-main.84). Link: <https://doi.org/10.18653/v1/2023.emnlp-main.84>. Evidence IDs: id-0106, id-0183.

21. Huang, Yue; Qihui Zhang; Philip S. Y; Lichao Sun (2023). *TrustGPT: A Benchmark for Trustworthy and Responsible Large Language Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2306.11507](https://doi.org/10.48550/arxiv.2306.11507). Link: <http://arxiv.org/abs/2306.11507>. Evidence IDs: id-0109, id-0186.

22. Rohin Manvi; Samar Khanna; Marshall Burke; David B. Lobell; Stefano Ermon (2024). *Large Language Models are Geographically Biased*. International Conference on Machine Learning. Tier: T3. DOI: [10.48550/arxiv.2402.02680](https://doi.org/10.48550/arxiv.2402.02680). Link: <https://proceedings.mlr.press/v235/manvi24a.html>. Evidence IDs: id-0035, id-0113.

23. Jidong J. Yang (2024). *Large language models privacy and security*. Applied and Computational Engineering. Tier: T3. DOI: [10.54254/2755-2721/76/20240584](https://doi.org/10.54254/2755-2721/76/20240584). Link: <https://doi.org/10.54254/2755-2721/76/20240584>. Evidence IDs: id-0038, id-0116.

24. Zhibo Chu; Zichong Wang; Wenbin Zhang (2024). *Fairness in Large Language Models: A Taxonomic Survey*. ACM SIGKDD Explorations Newsletter. Tier: T3. DOI: [10.1145/3682112.3682117](https://doi.org/10.1145/3682112.3682117). Link: <https://doi.org/10.1145/3682112.3682117>. Evidence IDs: id-0042, id-0120.

25. Qiusi Zhan; Zhixiang Liang; Zifan Ying; Daniel D. Kang (2024). *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents*. Findings of the Association for Computational Linguistics: ACL (Findings of ACL). Tier: T3. DOI: [10.18653/v1/2024.findings-acl.624](https://doi.org/10.18653/v1/2024.findings-acl.624). Link: <https://doi.org/10.18653/v1/2024.findings-acl.624>. Evidence IDs: id-0044, id-0122.

26. Kedi Chen; Qin Chen; Jie Zhou; Yishen He; Liang He (2024). *DiaHalu: A Dialogue-level Hallucination Evaluation Benchmark for Large Language Models*. Findings of the Association for Computational Linguistics: EMNLP (Findings of EMNLP). Tier: T3. DOI: [10.18653/v1/2024.findings-emnlp.529](https://doi.org/10.18653/v1/2024.findings-emnlp.529). Link: <https://doi.org/10.18653/v1/2024.findings-emnlp.529>. Evidence IDs: id-0045, id-0123.

27. Isabel O. Gallegos; Ryan A. Rossi; Joe Barrow; Md Mehrab Tanjim; Sungchul Kim; Franck Dernoncourt; Tong Yu; Ruiyi Zhang; Nesreen K. Ahmed (2024). *Bias and Fairness in Large Language Models: A Survey*. Computational Linguistics. Tier: T2. DOI: [10.1162/coli_a_00524](https://doi.org/10.1162/coli_a_00524). Link: <https://doi.org/10.1162/coli_a_00524>. Evidence IDs: id-0046, id-0124.

28. S. M Towhidul Islam Tonmoy; S M Mehedi Zaman; Vinija Jain; Anku Rani; Vipula Rawte; Aman R. Chadha; Das, Amitava (2024). *A Comprehensive Survey of Hallucination Mitigation Techniques in Large Language Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2401.01313](https://doi.org/10.48550/arxiv.2401.01313). Link: <http://arxiv.org/abs/2401.01313>. Evidence IDs: id-0049, id-0127.

29. Yung-Sung Chuang; Yujia Xie; Hongyin Luo; Yoon Kim; James Robert Glass; Pengcheng He (2024). *DoLa: Decoding by Contrasting Layers Improves Factuality in Large Language Models*. International Conference on Learning Representations. Tier: T3. DOI: [10.48550/arxiv.2309.03883](https://doi.org/10.48550/arxiv.2309.03883). Link: <https://proceedings.iclr.cc/paper_files/paper/2024/hash/edc36117f795ca52a0cbf6a7b3882859-Abstract-Conference.html>. Evidence IDs: id-0061, id-0139.

30. Jiahui Geng; Fengyu Cai; Yuxia Wang; Heinz Koeppl; Preslav Nakov; Iryna Gurevych (2024). *A Survey of Confidence Estimation and Calibration in Large Language Models*. Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (NAACL-HLT). Tier: T3. DOI: [10.18653/v1/2024.naacl-long.366](https://doi.org/10.18653/v1/2024.naacl-long.366). Link: <https://doi.org/10.18653/v1/2024.naacl-long.366>. Evidence IDs: id-0066, id-0143.

31. Yuxia Wang; Minghan Wang; Muhammad Arslan Manzoor; Fei Liu; Georgi Nenkov Georgiev; Rocktim Jyoti Das; Preslav Nakov (2024). *Factuality of Large Language Models: A Survey*. Conference on Empirical Methods in Natural Language Processing (EMNLP). Tier: T3. DOI: [10.18653/v1/2024.emnlp-main.1088](https://doi.org/10.18653/v1/2024.emnlp-main.1088). Link: <https://doi.org/10.18653/v1/2024.emnlp-main.1088>. Evidence IDs: id-0073, id-0150.

32. Yifan Yao; Jinhao Duan; Kaidi Xu; Yuanfang Cai; Zhibo Sun; Yue Zhang (2024). *A survey on large language model (LLM) security and privacy: The Good, The Bad, and The Ugly*. High-Confidence Computing. Tier: T3. DOI: [10.1016/j.hcc.2024.100211](https://doi.org/10.1016/j.hcc.2024.100211). Link: <https://doi.org/10.1016/j.hcc.2024.100211>. Evidence IDs: id-0075, id-0152.

33. Erik Derner; Kristina Batistič; Jan Zahálka; Robert Babuška (2024). *A Security Risk Taxonomy for Prompt-Based Interaction With Large Language Models*. IEEE Access. Tier: T3. DOI: [10.1109/access.2024.3450388](https://doi.org/10.1109/access.2024.3450388). Link: <https://doi.org/10.1109/access.2024.3450388>. Evidence IDs: id-0082, id-0159.

34. Biwei Yan; Kun Li; Minghui Xu; Yueyan Dong; Yue Zhang; Zhaochun Ren; Xiuzhen Cheng (2024). *On Protecting the Data Privacy of Large Language Models (LLMs): A Survey*. International Conference on Meta Computing (ICMC). Tier: T3. DOI: [10.1109/icmc60390.2024.00008](https://doi.org/10.1109/icmc60390.2024.00008). Link: <https://doi.org/10.1109/icmc60390.2024.00008>. Evidence IDs: id-0090, id-0167.

35. Tianyu Cui; Yanling Wang; Chuanpu Fu; Yong Jun Xiao; Sijia Li; Xinhao Deng; Liu, Yunpeng; Qinglin Zhang; Ziyi Qiu; Peiyang Li; Zhixing Tan; Junwu Xiong; Xinyu Kong; Zujie Wen; Ke Xu; Li, Qi (2024). *Risk Taxonomy, Mitigation, and Assessment Benchmarks of Large Language Model Systems*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2401.05778](https://doi.org/10.48550/arxiv.2401.05778). Link: <http://arxiv.org/abs/2401.05778>. Evidence IDs: id-0092, id-0169.

36. Jerome Cheng (2024). *Applications of Large Language Models in Pathology*. Bioengineering. Tier: T3. DOI: [10.3390/bioengineering11040342](https://doi.org/10.3390/bioengineering11040342). Link: <https://doi.org/10.3390/bioengineering11040342>. Evidence IDs: id-0097, id-0174.

37. Hanchao Liu; Wenyuan Xue; Yifei Chen; Dapeng Chen; Xiutian Zhao; Ke Wang; Liping Hou; Rongjun Li; Wei Peng (2024). *A Survey on Hallucination in Large Vision-Language Models*. arXiv. Tier: T3. DOI: [10.48550/arxiv.2402.00253](https://doi.org/10.48550/arxiv.2402.00253). Link: <http://arxiv.org/abs/2402.00253>. Evidence IDs: id-0098, id-0175.

38. Junyi Li; Jie Chen; Ruiyang Ren; Xiaoxue Cheng; Xin Zhao; Jian‐Yun Nie; Ji-Rong Wen (2024). *The Dawn After the Dark: An Empirical Study on Factuality Hallucination in Large Language Models*. Proceedings of the conference - Association for Computational Linguistics. Meeting. Tier: T3. DOI: [10.18653/v1/2024.acl-long.586](https://doi.org/10.18653/v1/2024.acl-long.586). Link: <https://doi.org/10.18653/v1/2024.acl-long.586>. Evidence IDs: id-0103, id-0180.

39. Dang Anh-Hoang; Vu Tran; Le-Minh Nguyen (2025). *Survey and analysis of hallucinations in large language models: attribution to prompting strategies or model behavior*. Frontiers in Artificial Intelligence. Tier: T3. DOI: [10.3389/frai.2025.1622292](https://doi.org/10.3389/frai.2025.1622292). Link: <https://doi.org/10.3389/frai.2025.1622292>. Evidence IDs: id-0032, id-0110.

40. Yue Zhang; Yafu Li; Leyang Cui; Deng Cai; Lemao Liu; Tingchen Fu; Xinting Huang; Enbo Zhao; Yu Zhang; Yulong Chen; Longyue Wang; Anh Tuan Luu; Wei Bi; Freda Shi; Shuming Shi (2025). *🧜Siren’s Song in the AI Ocean: A Survey on Hallucination in Large Language Models*. Computational Linguistics. Tier: T3. DOI: [10.1162/coli.a.16](https://doi.org/10.1162/coli.a.16). Link: <https://doi.org/10.1162/coli.a.16>. Evidence IDs: id-0034, id-0112.

41. Jessica Y. Bo; Sophia Wan; Ashton Anderson (2025). *To Rely or Not to Rely? Evaluating Interventions for Appropriate Reliance on Large Language Models*. CHI Conference on Human Factors in Computing Systems. Tier: T3. DOI: [10.1145/3706598.3714097](https://doi.org/10.1145/3706598.3714097). Link: <https://doi.org/10.1145/3706598.3714097>. Evidence IDs: id-0040, id-0118.

42. Cunxiang Wang; Xiaoze Liu; Yuanhao Yue; Qipeng Guo; Xiangkun Hu; Xiangru Tang; Tianhang Zhang; Jiayang Cheng; Yunzhi Yao; Xuming Hu; Zehan Qi; Wenyang Gao; Yidong Wang; Linyi Yang; Jindong Wang; Xing Xie; Zheng Zhang; Yue Zhang (2025). *Survey on Factuality in Large Language Models*. ACM Computing Surveys. Tier: T3. DOI: [10.1145/3742420](https://doi.org/10.1145/3742420). Link: <https://doi.org/10.1145/3742420>. Evidence IDs: id-0048, id-0126.

43. Yue Zhang; Leyang Cui; V. W.; Shuming Shi (2025). *Alleviating Hallucinations of Large Language Models through Induced Hallucinations*. Findings of the Association for Computational Linguistics: NAACL. Tier: T3. DOI: [10.18653/v1/2025.findings-naacl.459](https://doi.org/10.18653/v1/2025.findings-naacl.459). Link: <https://doi.org/10.18653/v1/2025.findings-naacl.459>. Evidence IDs: id-0052, id-0130.

44. Sunnie S. Y. Kim; Jennifer Wortman Vaughan; Q. Vera Liao; Tania Lombrozo; Olga Russakovsky (2025). *Fostering Appropriate Reliance on Large Language Models: The Role of Explanations, Sources, and Inconsistencies*. CHI Conference on Human Factors in Computing Systems. Tier: T3. DOI: [10.1145/3706598.3714020](https://doi.org/10.1145/3706598.3714020). Link: <https://doi.org/10.1145/3706598.3714020>. Evidence IDs: id-0054, id-0132.

45. Shang Wang; Tianqing Zhu; Bo Liu; Ming Ding; Dayong Ye; Wanlei Zhou; Philip S. Yu (2025). *Unique Security and Privacy Threats of Large Language Models: A Comprehensive Survey*. ACM Computing Surveys. Tier: T3. DOI: [10.1145/3764113](https://doi.org/10.1145/3764113). Link: <https://doi.org/10.1145/3764113>. Evidence IDs: id-0068, id-0145.

46. Mark Steyvers; Heliodoro Tejeda; Aakriti Kumar; Catarina Belem; Sheer Karny; Xinyue Hu; Lukas W. Mayer; Padhraic Smyth (2025). *What large language models know and what people think they know*. Nature Machine Intelligence. Tier: T3. DOI: [10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7). Link: <https://doi.org/10.1038/s42256-024-00976-7>. Evidence IDs: id-0069, id-0146.

47. Ihsan Ayyub Qazi; Ayesha Ali; Asad Ullah Khawaja; Muhammad Junaid Akhtar; Ali Zafar Sheikh; Muhammad Hamad Alizai (2025). *Automation Bias in Large Language Model Assisted Diagnostic Reasoning Among AI-Trained Physicians*. medRxiv. Tier: T3. DOI: [10.1101/2025.08.23.25334280](https://doi.org/10.1101/2025.08.23.25334280). Link: <https://doi.org/10.1101/2025.08.23.25334280>. Evidence IDs: id-0070, id-0147.

48. Kinshuk Agarwal; Kushagra Awasthi; Lvs Aditya; Lvs Alekhya; Saksham Jindal; D V Sindhu (2025). *Sensitive Data Extraction from Black Box Large Language Models: Attack Vectors, Vulnerabilities, and Defense Mechanisms*. TechRxiv. Tier: T3. DOI: [10.36227/techrxiv.175321762.23238855/v1](https://doi.org/10.36227/techrxiv.175321762.23238855/v1). Link: <https://doi.org/10.36227/techrxiv.175321762.23238855/v1>. Evidence IDs: id-0072, id-0149.

49. Song Wang; Peng Wang; Tong Zhou; Yushun Dong; Zhen Wah Tan; Jundong Li (2025). *CEB: Compositional Evaluation Benchmark for Fairness in Large Language Models*. International Conference on Learning Representations. Tier: T3. DOI: [10.48550/arxiv.2407.02408](https://doi.org/10.48550/arxiv.2407.02408). Link: <https://proceedings.iclr.cc/paper_files/paper/2025/hash/38e491559eb9e4cf31b8cd3a4e222436-Abstract-Conference.html>. Evidence IDs: id-0080, id-0157.

50. Magazzù Giuseppe; A Sormani; Giulia Rizzi; Francesca Pulerà; Scalena Daniel; Cariddi Stefano; Edoardo Michielon; Pasqualini Marco; Claudio Stamile; Elisabetta Fersini (2025). *BeaverTails-IT: Towards a Safety Benchmark for Evaluating Italian Large Language Models*. CEUR Workshop Proceedings. Tier: T3. Link: <https://ceur-ws.org/Vol-4112/59_main_long.pdf>. Evidence IDs: id-0081, id-0158.

51. Pegah Ahadian; Qiang Guan (2025). *A Survey on Hallucination in Large Language and Foundation Models*. Preprints.org. Tier: T3. DOI: [10.20944/preprints202504.1236.v2](https://doi.org/10.20944/preprints202504.1236.v2). Link: <https://doi.org/10.20944/preprints202504.1236.v2>. Evidence IDs: id-0101, id-0178.

52. Tim Lewis Wingerter; Tim Straub; Sascha Schweitzer (2025). *Mitigating Automation Bias in Generative AI Through Nudges: A Cognitive Reflection Test Study*. Procedia Computer Science. Tier: T3. DOI: [10.1016/j.procs.2025.09.331](https://doi.org/10.1016/j.procs.2025.09.331). Link: <https://doi.org/10.1016/j.procs.2025.09.331>. Evidence IDs: id-0102, id-0179.

53. Badhan Chandra Das; M. Hadi Amini; Yanzhao Wu (2025). *Security and Privacy Challenges of Large Language Models: A Survey*. ACM Computing Surveys. Tier: T3. DOI: [10.1145/3712001](https://doi.org/10.1145/3712001). Link: <https://doi.org/10.1145/3712001>. Evidence IDs: id-0105, id-0182.

54. Zhiqiu Xia; Jinxuan Xu; Yuqian Zhang; Hang Liu (2025). *A Survey of Uncertainty Estimation Methods on Large Language Models*. Findings of the Association for Computational Linguistics: ACL (Findings of ACL). Tier: T3. DOI: [10.18653/v1/2025.findings-acl.1101](https://doi.org/10.18653/v1/2025.findings-acl.1101). Link: <https://doi.org/10.18653/v1/2025.findings-acl.1101>. Evidence IDs: id-0107, id-0184.

55. S M Asif Ur Rahman; Md. Adnanul Islam; Md. Mahbub Alam; Musarrat Zeba; Md. Abdur Rahman; Sadia Sultana Chowa; Mohaimenul Azam Khan Raiaan; Sami Azam (2026). *Hallucination to truth: a review of fact-checking and factuality evaluation in large language models*. Artificial Intelligence Review. Tier: T3. DOI: [10.1007/s10462-025-11454-w](https://doi.org/10.1007/s10462-025-11454-w). Link: <https://doi.org/10.1007/s10462-025-11454-w>. Evidence IDs: id-0043, id-0121.

56. Sebastian Daniel Boie; Florian Reis; Nicolas Frey; Elias Grünewald; Felix Balzer (2026). *Calibration of Self-Reported Confidence and Accuracy of Large Language Models in Medical Question Answering*. Journal of Medical Systems. Tier: T3. DOI: [10.1007/s10916-026-02430-0](https://doi.org/10.1007/s10916-026-02430-0). Link: <https://doi.org/10.1007/s10916-026-02430-0>. Evidence IDs: id-0047, id-0125.

57. Yufei Guo; Muzhe Guo; Juntao Su; Zhou Yang; Mengqiu Zhu; Hongfei Li; Mengyang Qiu; Shuo Shuo Liu (2026). *Bias in Large Language Models: Origin, Evaluation, and Mitigation*. Electronics. Tier: T3. DOI: [10.3390/electronics15091824](https://doi.org/10.3390/electronics15091824). Link: <https://doi.org/10.3390/electronics15091824>. Evidence IDs: id-0050, id-0128.

58. SURESH REDDY KOMSANI (2026). *Proactive Trust Calibration for Large Language Models: A Systematic Framework for Hallucination Detection, Uncertainty Estimation, and Reliability Assessment*. International Journal for Research Trends and Innovation. Tier: T3. DOI: [10.56975/ijrti.v11i9.300739](https://doi.org/10.56975/ijrti.v11i9.300739). Link: <https://doi.org/10.56975/ijrti.v11i9.300739>. Evidence IDs: id-0060, id-0138.

59. Adam Tauman Kalai; Ofir Nachum; Santosh Vempala; Edwin Zhang (2026). *Evaluating large language models for accuracy incentivizes hallucinations*. Nature. Tier: T3. DOI: [10.1038/s41586-026-10549-w](https://doi.org/10.1038/s41586-026-10549-w). Link: <https://doi.org/10.1038/s41586-026-10549-w>. Evidence IDs: id-0095, id-0172.
