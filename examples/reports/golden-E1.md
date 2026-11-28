# Research report

## Question

Does automation bias reduce how often people override AI recommendations?

## Approved plan

- Version: 2
- Content hash: 3c9623f28566982074062d41622afbc2eb2f42471557f1c68ad3a7a206101370
- Critic review: the researcher accepted this draft with flags. The Critic did not accept it.
- Critic reasons:
  - "Revision 0 (decline): Do not accept this draft. On claim-replan-1-0 it opens by saying people override incorrect AI advice less often, then reports refusal, overrides and mixed appreciation without a weighed conclusion, and dwells on whether records are direct or indirect. On claim-replan-1-2 it says the finding carries a domain and period qualifier, but the following clauses give neither a domain nor a period; they only add further results, some pointing in opposite directions. The last sentence then lists e-prescribing errors, a consultation rate, ECG interpretations, initial decisions and explanation effects without a shared inference."
  - "Revision 0 issue: Opening directional claim is not reconciled with later contrary findings."
  - "Revision 0 issue: Named domain and period qualifier specifies neither a domain nor a period."
  - "Revision 0 issue: Final sentence lists heterogeneous results without a shared inference."
  - "Revision 0 issue: Record-status commentary replaces a weighed conclusion."
  - "Revision 1 (decline): The draft is not accepted. Against claim-replan-1-0 and claim-replan-1-1 it still reads as an evidence map: it says the direct claim is flagged and that some records bear on it only indirectly or offer context rather than moderation estimates. Against claim-replan-1-2, a 29% rate of GPs retaining their initial estimates is grouped with substantial under-weighting, although that rate implies they revised on most occasions, and under-weighed is used where under-weighted is required. The same passage says the tension may be qualified by domain and period, yet the examples that follow do not compare domains or periods. The cited records should be rechecked before those sentences are rewritten."
  - "Revision 1 issue: Planning language remains, including a flagged direct claim and records described as only indirect or contextual."
  - "Revision 1 issue: A 29% rate of GPs retaining initial estimates is wrongly treated as substantial under-weighting."
  - "Revision 1 issue: The draft says advice was under-weighed rather than under-weighted."
  - "Revision 1 issue: Domain and period are named as qualifiers, but the following examples do not compare domains or periods."
  - "Revision 2 (decline): The draft should not be accepted. It leaves the direct answer flagged instead of stating a revised, scoped conclusion that reconciles automation bias with contrary override and aversion evidence. It also misuses a 29% initial-estimate retention figure as proof of frequent rejection, although that rate implies revision on most trials. Counter-findings are mislabelled as a domain and period qualifier without any period being identified, and lower reliance on biased algorithms is conflated with algorithm aversion."
  - "Revision 2 issue: The 29% initial-estimate retention figure is used as evidence that people often reject algorithmic advice, but that rate implies they revised on most trials."
  - "Revision 2 issue: Counter-findings are called a domain and period qualifier, yet no period is named."
  - "Revision 2 issue: Lower reliance on biased algorithms is conflated with algorithm aversion."
  - "Revision 2 issue: The direct answer is left flagged, with no revised conclusion reconciling reduced overriding and contrary evidence."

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

### Direct answer: primary empirical studies indicate that automation bias reduces how often people override AI recommendations, including when those recommendations are wrong, as shown by elevated commission-error rates and lower override or switching rates when advice comes from an automated aid.

Claim id: `claim-replan-1-0`

- Grade: Medium
- Contested: no
- Flagged: yes

Primary studies suggest that automation bias may reduce how often people override AI recommendations, including incorrect ones: clinician correctness was substantially higher with correct than incorrect automated advice, and incorrect algorithmic support given before people formed their own judgement reduced accuracy.

Citations:

- id-0318 (T2, Abstract) — Di Zeng et al., 2026, "Human oversight of erroneous clinical AI and decision support a systematic review and meta analysis", [doi:10.1038/s41746-026-03408-5](https://doi.org/10.1038/s41746-026-03408-5): "Across three adjusted cohorts, clinician correctness was substantially higher with correct than incorrect automated advice (pooled OR 10.19, 95% CI 7.43–13.98; I² = 0%)"
- id-0196 (T2, Abstract) — Agudo et al., 2024, "The impact of AI errors in a human-in-the-loop process", [doi:10.1186/s41235-023-00529-3](https://doi.org/10.1186/s41235-023-00529-3): "Our results show that human judgment is affected when participants receive incorrect algorithmic support, particularly when they receive it before providing their own judgment, resulting in reduced accuracy."


- Grade: Medium
- Contested: no
- Flagged: yes

This direct answer is flagged, because other records suggest the opposite pattern: decision-makers often refuse to use more accurate algorithms, and inspectors often used their authority to override algorithmic recommendations.

Citations:

- id-0192 (T2, Abstract, first sentence) — Gubaydullina et al., 2022, "Comparing Different Kinds of Influence on an Algorithm in Its Forecasting Process and Their Impact on Algorithm Aversion", [doi:10.3390/businesses2040029](https://doi.org/10.3390/businesses2040029): "Although algorithms make more accurate forecasts than humans in many applications, decision-makers often refuse to resort to their use."
- id-0193 (T2, Research Summary (abstract)) — Kim et al., 2023, "Decision authority and the returns to algorithms", [doi:10.1002/smj.3569](https://doi.org/10.1002/smj.3569): "Inspectors often used their decision authority to override algorithmic recommendations, partly to consider other organizational objectives without improving outcomes."


- Grade: Medium
- Contested: no
- Flagged: yes

Further records on the direct claim may serve only as context rather than direct tests of overriding, for example explanations that affect reliance irrespective of correctness, algorithm appreciation, weaker influence of advice on tasks perceived as difficult, over-reliance bounding team performance, sensitivity to inconsistent AI performance, and overtrust rising with explanation depth.

Citations:

- id-0042 (T3, Abstract) — Schoeffer et al., 2024, "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making", [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621): "However, we see that such explanations do not enable humans to discern correct and incorrect AI recommendations. Instead, we show that they may affect reliance irrespective of the correctness of AI recommendations."
- id-0044 (T3, Abstract) — Jussupow et al., 2024, "An Integrative Perspective on Algorithm Aversion and Appreciation in Decision-Making", [doi:10.25300/misq/2024/18512](https://doi.org/10.25300/misq/2024/18512): "On the other hand, many prefer algorithmic over human advice, an effect of algorithm appreciation."
- id-0046 (T3, Abstract) — Fu et al., 2026, "Confidence and Algorithmic Advice", [doi:10.2139/ssrn.7145640](https://doi.org/10.2139/ssrn.7145640): "While we find that participants generally put more weight on high quality advice, we observe, contrary to the extant literature on advice-seeking, that participants are less influenced by advice when they perceive the task as difficult."
- id-0048 (T2, Abstract) — Lehmann et al., 2022, "The risk of algorithm transparency", [doi:10.1111/poms.13770](https://doi.org/10.1111/poms.13770): "We conduct a set of laboratory experiments in which participants receive identical advice from algorithms with different levels of transparency and complexity."
- id-0049 (T3, Abstract) — Cao et al., 2024, "Designing for Appropriate Reliance", [doi:10.1145/3637318](https://doi.org/10.1145/3637318): "when users over-rely on AI assistance, their human-AI team performance is bounded by the model's capability."
- id-0199 (T3, Abstract) — Cao et al., 2026, "Algorithm aversion in academic libraries", [doi:10.1016/j.acalib.2026.103320](https://doi.org/10.1016/j.acalib.2026.103320): "This study investigates the factors associated with algorithm aversion in academic digital libraries and examines how these factors relate to one another."
- id-0316 (T3, Abstract) — Jones-Jang et al., 2022, "How do people react to AI failure? Automation bias, algorithmic aversion, and perceived controllability", [doi:10.1093/jcmc/zmac029](https://doi.org/10.1093/jcmc/zmac029): "First, participants tend to display more sensitive responses to AI’s inconsistent performance and thus make more punitive assessments of AI’s decision fairness, when compared to responses to human experts."
- id-0317 (T3, Abstract) — Kashyap et al., 2026, "Explanation Depth and Trust Calibration in AI-Driven Financial Advice", [doi:10.21203/rs.3.rs-9888939/v1](https://doi.org/10.21203/rs.3.rs-9888939/v1): "One way repeated measures ANOVA showed a significant main effect of explanation depth on overtrust, with overtrust increasing steeply between Low and Moderate depth, but leveling off at Moderate depth."

### Secondary claim: the size of the reduction in overriding is moderated by factors such as accountability, time pressure, workload, domain expertise, and how the system presents explanations or confidence.

Claim id: `claim-replan-1-1`

- Grade: Medium
- Contested: no
- Flagged: yes

The evidence suggests that the size of any reduction in overriding may depend on moderators such as time pressure, prior use of and familiarity with the system, domain expertise, explanation design, calibrated uncertainty and expressed confidence.

Citations:

- id-0207 (T3, Abstract) — Rosbach et al., 2026, "Stuck on Suggestions", [doi:10.59275/j.melba.2026-87b1](https://doi.org/10.59275/j.melba.2026-87b1): "While time pressure did not increase the frequency of automation bias occurrence, it appeared to intensify its severity, as evidenced by a performance decline linked to increased automation reliance under cognitive load."
- id-0224 (T2, Abstract) — Zhang, 2023, "Taking Advice from ChatGPT", [doi:10.31234/osf.io/b53vn](https://doi.org/10.31234/osf.io/b53vn): "participants weigh advice more heavily if they (1) are unfamiliar with the topic, (2) used ChatGPT in the past, or (3) received more accurate advice previously."
- id-0323 (T3, Abstract) — Kashyap et al., 2026, "Explanation Depth and Trust Calibration in AI-Driven Financial Advice", [doi:10.21203/rs.3.rs-9888939/v1](https://doi.org/10.21203/rs.3.rs-9888939/v1): "A theoretically novel and significant interaction between explanation depth and finance background was found, with the finance-educated group being more susceptible to overtrust at higher explanation depths"
- id-0093 (T3, Abstract) — Gill et al., 2024, "Dynamics of Reliance on Algorithmic Advice", [doi:10.1002/bdm.2414](https://doi.org/10.1002/bdm.2414): "We also investigate how personal characteristics, such as algorithm familiarity and domain experience, influence reliance on algorithmic advice. Both factors positively correlate with increased reliance, and algorithm familiarity significantly moderates the relationship between outcome feedback and reliance."
- id-0091 (T3, Abstract) — Cao et al., 2024, "Designing for Appropriate Reliance", [doi:10.1145/3637318](https://doi.org/10.1145/3637318): "calibrating model uncertainty and presenting it in a frequency format allow users to adjust their reliance accordingly and help reduce the effect of confirmation bias on their decisions."
- id-0063 (T3, Abstract) — Schoeffer et al., 2024, "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making", [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621): "Depending on which features an explanation highlights, this can foster or hinder distributive fairness: when explanations highlight features that are task-irrelevant and evidently associated with the sensitive attribute, this prompts overrides that counter AI recommendations that align with gender stereotypes."
- id-0083 (T2, Abstract) — Romeo et al., 2025, "Exploring automation bias in human–AI collaboration", [doi:10.1007/s00146-025-02422-7](https://doi.org/10.1007/s00146-025-02422-7): "While confirming some prior findings, it also sheds light on additional interacting factors such as, AI literacy, level of professional expertise, cognitive profile, developmental trust dynamics, task verification demands, and explanation complexity."
- id-0082 (T2, Abstract) — Fregosi et al., 2026, "Too Sure for Our Own Good", [doi:10.1609/aaai.v40i21.38798](https://doi.org/10.1609/aaai.v40i21.38798): "Participants were more likely to accept AI recommendations when high confidence was expressed, even when those recommendations were incorrect, resulting in errors."


- Grade: Medium
- Contested: no
- Flagged: yes

Some records may cut against particular moderators: in one study task complexity and interruptions had no impact on automation bias, and in another GPs' updating did not depend on whether they were informed about the algorithm.

Citations:

- id-0060 (T3, Abstract, Results) — Lyell et al., 2017, "Automation bias in electronic prescribing", [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5): "Task complexity and interruptions had no impact on AB."
- id-0062 (T2, Abstract) — Pálfi et al., 2022, "Algorithm-based advice taking and clinical judgement", [doi:10.1186/s41235-022-00421-6](https://doi.org/10.1186/s41235-022-00421-6): "Updating did not depend on whether GPs were informed about the algorithm."


- Grade: Medium
- Contested: no
- Flagged: yes

Other moderator records are flagged as context that may help explain variation, covering information about system errors and responsibility, perceived algorithm complexity, post-scandal awareness of bias, reliance on biased algorithms, confidence-aligned explanations, the ability to influence algorithmic output, the source of advice, engagement with explainability tools, and user expertise.

Citations:

- id-0065 (T2, Abstract) — Kupfer et al., 2023, "Check the box! How to deal with automation bias in AI-based personnel selection", [doi:10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723): "Decision makers who received information about system errors scored higher on verification intensity indicators and rated subjective decision quality higher, but decision makers who were informed about their responsibility, unexpectedly, did not."
- id-0067 (T2, Abstract) — Germann et al., 2022, "Algorithm aversion in delegated investing", [doi:10.1007/s11573-022-01121-9](https://doi.org/10.1007/s11573-022-01121-9): "participants care about returns, but do not have strong preferences which financial intermediary obtains these returns."
- id-0068 (T3, Abstract, final sentence) — Jussupow et al., 2024, "An Integrative Perspective on Algorithm Aversion and Appreciation in Decision-Making", [doi:10.25300/misq/2024/18512](https://doi.org/10.25300/misq/2024/18512): "we develop a classification scheme that provides guidance for future research to develop more specific hypotheses on the direction of preferences (aversion vs. appreciation) and the effect of moderators."
- id-0070 (T2, Abstract) — Alon‐Barkat et al., 2020, "Human–AI Interactions in Public Sector Decision Making", [doi:10.1093/jopart/muac007](https://doi.org/10.1093/jopart/muac007): "We suggest this is driven by bureaucrats’ enhanced awareness of discrimination and algorithmic biases in the aftermath of the scandal."
- id-0072 (T2, Abstract, Results) — Der Pütten et al., 2024, "Michael is better than Mehmet", [doi:10.3389/fpsyg.2024.1416504](https://doi.org/10.3389/fpsyg.2024.1416504): "However, overall individuals relied less on biased algorithms making more changes to the algorithmic scores."
- id-0074 (T3, Abstract) — Güneysu, 2024, "Lethal Autonomous Weapon Systems and Automation Bias", [doi:10.20473/ydk.v39i3.55188](https://doi.org/10.20473/ydk.v39i3.55188): "humans tend rather to be too willing to follow the solutions generated by autonomous systems."
- id-0075 (T3, Abstract) — Fu et al., 2026, "Confidence and Algorithmic Advice", [doi:10.2139/ssrn.7145640](https://doi.org/10.2139/ssrn.7145640): "participants are less influenced by advice when they perceive the task as difficult"
- id-0080 (T2, Abstract) — Lehmann et al., 2022, "The risk of algorithm transparency", [doi:10.1111/poms.13770](https://doi.org/10.1111/poms.13770): "Our results indicate that not the algorithm itself, but the individually perceived appropriateness of algorithmic complexity moderates the effects of transparency on the use of advice."
- id-0088 (T2, Abstract, Design/Intervention) — Qazi et al., 2025, "Automation Bias in Large Language Model Assisted Diagnostic Reasoning Among AI-Trained Physicians", [doi:10.1101/2025.08.23.25334280](https://doi.org/10.1101/2025.08.23.25334280): "Physicians could voluntarily consult offered ChatGPT-4o recommendations alongside conventional diagnostic resources based on their clinical judgment."
- id-0090 (T3, Abstract) — Steyvers et al., 2025, "What large language models know and what people think they know", [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "By adjusting LLM explanations to better reflect the models’ internal confidence, both the calibration gap and the discrimination gap narrowed, significantly improving user perception of LLM accuracy."
- id-0094 (T3, Abstract) — Kagawa et al., 2025, "Examining Factors in Medical Experts’ Advice Taking", [doi:10.31234/osf.io/n8t94_v1](https://doi.org/10.31234/osf.io/n8t94_v1): "among the factors affecting advice use, the distance between the initial judgment and provided advice consistently demonstrated the strongest influence on both medical experts’ and laypeople’s advice use"
- id-0214 (T2, Abstract, final sentence) — Mok et al., 2023, "People Perceive Algorithmic Assessments as Less Fair and Trustworthy Than Identical Human Assessments", [doi:10.1145/3610100](https://doi.org/10.1145/3610100): "Additional work is needed to determine whether and how decision aids should be presented to stakeholders so that the inherent fairness and interpretability of their recommendations, rather than their framing, determines how they are perceived."
- id-0216 (T2, Abstract) — Laupichler et al., 2025, "Algorithm aversion revisited", [doi:10.1111/bjet.70035](https://doi.org/10.1111/bjet.70035): "Incorporating potential moderator variables such as attitudes towards AI may help contextualize the sometimes contradictory findings on algorithm aversion and algorithm appreciation."
- id-0218 (T2, Abstract) — Gubaydullina et al., 2022, "Comparing Different Kinds of Influence on an Algorithm in Its Forecasting Process and Their Impact on Algorithm Aversion", [doi:10.3390/businesses2040029](https://doi.org/10.3390/businesses2040029): "The present study confirms that algorithm aversion is reduced significantly when there is such a possibility to influence the algorithmic output."
- id-0222 (T2, Research Summary) — Kim et al., 2023, "Decision authority and the returns to algorithms", [doi:10.1002/smj.3569](https://doi.org/10.1002/smj.3569): "Inspectors often used their decision authority to override algorithmic recommendations, partly to consider other organizational objectives without improving outcomes."
- id-0227 (T2, Abstract, sentence 3) — Agudo et al., 2024, "The impact of AI errors in a human-in-the-loop process", [doi:10.1186/s41235-023-00529-3](https://doi.org/10.1186/s41235-023-00529-3): "the scientific literature on human-in-the-loop performance is not conclusive about the benefits and risks of such human presence, nor does it clarify which aspects of this human-computer interaction may influence the final decision."
- id-0230 (T2, Abstract) — Önkal et al., 2009, "The relative influence of advice from human experts and statistical methods on forecast adjustments", [doi:10.1002/bdm.637](https://doi.org/10.1002/bdm.637): "When the participants were told that both sources were either human experts or both were statistical methods, the apparent statistical‐based advice had the same influence on the adjusted estimates as the advice that appeared to come from a human expert. However when the apparent sources of advice were different, much greater attention was paid to the advice that apparently came from a human expert."
- id-0231 (T3, Abstract) — Miller, 2023, "Explainable AI is Dead, Long Live Explainable AI! Hypothesis-driven Decision Support using Evaluative AI", [doi:10.1145/3593013.3594001](https://doi.org/10.1145/3593013.3594001): "However, recent research shows that people do not always engage with explainability tools enough to help improve decision making."
- id-0233 (T3, Abstract) — Cao et al., 2026, "Algorithm aversion in academic libraries", [doi:10.1016/j.acalib.2026.103320](https://doi.org/10.1016/j.acalib.2026.103320): "This stage produced 58 initial concepts, which were grouped into 25 categories across seven dimensions: algorithmic, platform, individual, task, resource, algorithmic risk and bias, and social influence."
- id-0321 (T3, Abstract) — Jones-Jang et al., 2022, "How do people react to AI failure? Automation bias, algorithmic aversion, and perceived controllability", [doi:10.1093/jcmc/zmac029](https://doi.org/10.1093/jcmc/zmac029): "participants tend to display more sensitive responses to AI’s inconsistent performance and thus make more punitive assessments of AI’s decision fairness, when compared to responses to human experts."
- id-0325 (T2, Abstract) — Di Zeng et al., 2026, "Human oversight of erroneous clinical AI and decision support a systematic review and meta analysis", [doi:10.1038/s41746-026-03408-5](https://doi.org/10.1038/s41746-026-03408-5): "Contemporary AI and large language model studies also documented harmful reliance but were too heterogeneous for pooling."
- id-0326 (T2, Abstract) — Inkpen et al., 2023, "Advancing Human-AI Complementarity", [doi:10.1145/3534561](https://doi.org/10.1145/3534561): "Our results demonstrated that while recommendations from an AI-Assistant can aid in users’ decision making, several underlying factors, including user base expertise and complementary human-AI tuning, significantly impact the overall team performance."

### Secondary claim: contrary evidence from algorithm aversion and advice-taking studies shows that, after observing algorithmic errors or in some task domains, people may override or discount AI advice more often, so automation bias is not universal.

Claim id: `claim-replan-1-2`

- Grade: High
- Contested: no
- Flagged: yes

Algorithm aversion and advice-taking studies show that automation bias is not universal: people often reject or discount algorithmic advice, retained their initial estimates 29% of the time, discounted apparently statistical advice more severely than human advice, under-weighted ChatGPT advice by over 50%, and relied less on biased algorithms.

Citations:

- id-0109 (T2, Abstract) — Pálfi et al., 2022, "Algorithm-based advice taking and clinical judgement", [doi:10.1186/s41235-022-00421-6](https://doi.org/10.1186/s41235-022-00421-6): "they retained their initial estimates 29% of the time, and fully updated them 27% of the time."
- id-0115 (T3, Abstract, sentences 2 to 3) — Jussupow et al., 2024, "An Integrative Perspective on Algorithm Aversion and Appreciation in Decision-Making", [doi:10.25300/misq/2024/18512](https://doi.org/10.25300/misq/2024/18512): "On the one hand, they fail to benefit from algorithms due to algorithm aversion, as they reject decisions provided by algorithms more frequently than those made by humans."
- id-0140 (T3, Abstract, sentence 1) — Kagawa et al., 2025, "Examining Factors in Medical Experts’ Advice Taking", [doi:10.31234/osf.io/n8t94_v1](https://doi.org/10.31234/osf.io/n8t94_v1): "Despite computational algorithms outperforming humans in many tasks, algorithmic advice is adopted less than human advice (algorithm aversion)."
- id-0249 (T2, Abstract, sentence 2) — Mok et al., 2023, "People Perceive Algorithmic Assessments as Less Fair and Trustworthy Than Identical Human Assessments", [doi:10.1145/3610100](https://doi.org/10.1145/3610100): "people are also known to display algorithm aversion, preferring human assessments even when they are quantitatively worse."
- id-0253 (T2, Abstract, first sentence) — Gubaydullina et al., 2022, "Comparing Different Kinds of Influence on an Algorithm in Its Forecasting Process and Their Impact on Algorithm Aversion", [doi:10.3390/businesses2040029](https://doi.org/10.3390/businesses2040029): "Although algorithms make more accurate forecasts than humans in many applications, decision-makers often refuse to resort to their use."
- id-0257 (T2, Research Summary) — Kim et al., 2023, "Decision authority and the returns to algorithms", [doi:10.1002/smj.3569](https://doi.org/10.1002/smj.3569): "Inspectors often used their decision authority to override algorithmic recommendations, partly to consider other organizational objectives without improving outcomes."
- id-0259 (T2, Abstract, final sentence) — Zhang, 2023, "Taking Advice from ChatGPT", [doi:10.31234/osf.io/b53vn](https://doi.org/10.31234/osf.io/b53vn): "Students under-weigh advice by over 50% and would have scored better if they trusted ChatGPT more."
- id-0265 (T2, Abstract, Study 1) — Önkal et al., 2009, "The relative influence of advice from human experts and statistical methods on forecast adjustments", [doi:10.1002/bdm.637](https://doi.org/10.1002/bdm.637): "While in both cases the advice led to improved point forecast accuracy and better calibration of the prediction intervals, the advice which apparently emanated from a statistical method was discounted much more severely."
- id-0117 (T2, Abstract, study 1 description) — Alon‐Barkat et al., 2020, "Human–AI Interactions in Public Sector Decision Making", [doi:10.1093/jopart/muac007](https://doi.org/10.1093/jopart/muac007): "In study 1 (N = 605), we test automation bias by exploring participants’ adherence to an algorithmic prediction compared to an equivalent human-expert prediction. We do not find evidence for automation bias."
- id-0110 (T3, Abstract) — Schoeffer et al., 2024, "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making", [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621): "when explanations highlight features that are task-irrelevant and evidently associated with the sensitive attribute, this prompts overrides that counter AI recommendations that align with gender stereotypes."
- id-0112 (T2, Abstract) — Kupfer et al., 2023, "Check the box! How to deal with automation bias in AI-based personnel selection", [doi:10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723): "Decision makers who received information about system errors scored higher on verification intensity indicators and rated subjective decision quality higher, but decision makers who were informed about their responsibility, unexpectedly, did not."
- id-0122 (T3, Abstract) — Fu et al., 2026, "Confidence and Algorithmic Advice", [doi:10.2139/ssrn.7145640](https://doi.org/10.2139/ssrn.7145640): "we observe, contrary to the extant literature on advice-seeking, that participants are less influenced by advice when they perceive the task as difficult."
- id-0127 (T2, Abstract) — Lehmann et al., 2022, "The risk of algorithm transparency", [doi:10.1111/poms.13770](https://doi.org/10.1111/poms.13770): "While perceiving an algorithm as too simple severely harms the use of its advice, the perception of an algorithm as being too complex has no significant effect."
- id-0129 (T2, Abstract) — Fregosi et al., 2026, "Too Sure for Our Own Good", [doi:10.1609/aaai.v40i21.38798](https://doi.org/10.1609/aaai.v40i21.38798): "Conversely, miscalibrated and low-confidence recommendations increased conservatism bias, leading users to reject even accurate AI suggestions."
- id-0119 (T2, Abstract, Results) — Der Pütten et al., 2024, "Michael is better than Mehmet", [doi:10.3389/fpsyg.2024.1416504](https://doi.org/10.3389/fpsyg.2024.1416504): "However, overall individuals relied less on biased algorithms making more changes to the algorithmic scores. Reduced reliance on the algorithms led to the increased noticing of the bias."
- id-0251 (T2, Abstract) — Laupichler et al., 2025, "Algorithm aversion revisited", [doi:10.1111/bjet.70035](https://doi.org/10.1111/bjet.70035): "Participants rated the credibility and usefulness of AI‐generated text excerpts that were explicitly labelled as AI‐generated significantly lower than AI‐generated texts that were labelled as human‐written or as the result of human–AI collaboration. However, this effect was relatively small, as all texts received highly positive evaluations."
- id-0266 (T3, Abstract, sentence 3) — Miller, 2023, "Explainable AI is Dead, Long Live Explainable AI! Hypothesis-driven Decision Support using Evaluative AI", [doi:10.1145/3593013.3594001](https://doi.org/10.1145/3593013.3594001): "research found that people often ignore recommendations because they do not trust them; or perhaps even worse, people follow them blindly, even when the recommendations are wrong."
- id-0268 (T3, Abstract, opening sentences) — Cao et al., 2026, "Algorithm aversion in academic libraries", [doi:10.1016/j.acalib.2026.103320](https://doi.org/10.1016/j.acalib.2026.103320): "Academic libraries increasingly deploy AI-enabled services such as intelligent search, recommendation systems, and chat-based assistance to support scholarly resource discovery. However, some users remain reluctant to rely on these tools."
- id-0329 (T3, Abstract) — Jones-Jang et al., 2022, "How do people react to AI failure? Automation bias, algorithmic aversion, and perceived controllability", [doi:10.1093/jcmc/zmac029](https://doi.org/10.1093/jcmc/zmac029): "participants tend to display more sensitive responses to AI’s inconsistent performance and thus make more punitive assessments of AI’s decision fairness, when compared to responses to human experts."
- id-0334 (T2, Abstract) — Inkpen et al., 2023, "Advancing Human-AI Complementarity", [doi:10.1145/3534561](https://doi.org/10.1145/3534561): "Highly proficient users were generally able to discern when they should follow the AI recommendation and typically maintained or improved their performance."


- Grade: High
- Contested: no
- Flagged: yes

This finding carries a domain and period qualifier: erroneous LLM recommendations induced automation bias in physicians, users overestimated LLM accuracy with default explanations, e-prescribing showed omission and commission errors, and other studies found no algorithm aversion or found people too willing to follow autonomous systems.

Citations:

- id-0135 (T2, Abstract, Conclusions and Relevance) — Qazi et al., 2025, "Automation Bias in Large Language Model Assisted Diagnostic Reasoning Among AI-Trained Physicians", [doi:10.1101/2025.08.23.25334280](https://doi.org/10.1101/2025.08.23.25334280): "This trial demonstrates that erroneous LLM recommendations significantly degrade physicians’ diagnostic performance by inducing automation bias, even in AI-trained physicians."
- id-0137 (T3, Abstract) — Steyvers et al., 2025, "What large language models know and what people think they know", [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "users tend to overestimate the accuracy of LLM responses when provided with default explanations"
- id-0107 (T3, Abstract, CONCLUSIONS) — Lyell et al., 2017, "Automation bias in electronic prescribing", [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5): "This study found evidence of AB omission and commission errors in e-prescribing."
- id-0114 (T2, Abstract) — Germann et al., 2022, "Algorithm aversion in delegated investing", [doi:10.1007/s11573-022-01121-9](https://doi.org/10.1007/s11573-022-01121-9): "We find no sign of algorithm aversion: participants care about returns, but do not have strong preferences which financial intermediary obtains these returns. Contrary to what has been suggested, participants are neither quicker to lose confidence in the algorithm after seeing it err."
- id-0121 (T3, Abstract, sentence 6) — Güneysu, 2024, "Lethal Autonomous Weapon Systems and Automation Bias", [doi:10.20473/ydk.v39i3.55188](https://doi.org/10.20473/ydk.v39i3.55188): "humans tend rather to be too willing to follow the solutions generated by autonomous systems"
- id-0262 (T2, Abstract) — Agudo et al., 2024, "The impact of AI errors in a human-in-the-loop process", [doi:10.1186/s41235-023-00529-3](https://doi.org/10.1186/s41235-023-00529-3): "Our results show that human judgment is affected when participants receive incorrect algorithmic support, particularly when they receive it before providing their own judgment, resulting in reduced accuracy."
- id-0130 (T2, Abstract) — Romeo et al., 2025, "Exploring automation bias in human–AI collaboration", [doi:10.1007/s00146-025-02422-7](https://doi.org/10.1007/s00146-025-02422-7): "However, our review presents a more nuanced view. While confirming some prior findings, it also sheds light on additional interacting factors such as, AI literacy, level of professional expertise, cognitive profile, developmental trust dynamics, task verification demands, and explanation complexity."
- id-0138 (T3, Abstract) — Cao et al., 2024, "Designing for Appropriate Reliance", [doi:10.1145/3637318](https://doi.org/10.1145/3637318): "the critical nature of our skin cancer screening task skews participants' judgment, causing their reliance to vary depending on their initial decision."
- id-0242 (T3, Abstract) — Rosbach et al., 2026, "Stuck on Suggestions", [doi:10.59275/j.melba.2026-87b1](https://doi.org/10.59275/j.melba.2026-87b1): "it also introduced a 7% automation bias rate, quantified as the number of accepted negative consultations, where a previously correct independent assessment gets overturned by inaccurate AI guidance."
- id-0331 (T3, Abstract, final sentence) — Kashyap et al., 2026, "Explanation Depth and Trust Calibration in AI-Driven Financial Advice", [doi:10.21203/rs.3.rs-9888939/v1](https://doi.org/10.21203/rs.3.rs-9888939/v1): "explanatory elaboration does not necessarily lead to the building of calibrated AI trust, and can work in unexpected ways when it comes to leveraging domain familiarity."
- id-0333 (T2, Abstract) — Di Zeng et al., 2026, "Human oversight of erroneous clinical AI and decision support a systematic review and meta analysis", [doi:10.1038/s41746-026-03408-5](https://doi.org/10.1038/s41746-026-03408-5): "In four heterogeneous real-world computerized ECG studies, 26.6% of erroneous interpretations were not corrected or recognized (95% CI 6.4–65.6%; I² = 95.8%)."

## Flagged claims

None. The released claims are listed under Findings and labelled as flagged.

## Contested claims and decisions

### Direct answer: primary empirical studies indicate that automation bias reduces how often people override AI recommendations, including when those recommendations are wrong, as shown by elevated commission-error rates and lower override or switching rates when advice comes from an automated aid.

Claim id: `claim-replan-1-0`

Position for: Incorrect automated or algorithmic advice lowers human accuracy, with clinician correctness substantially higher under correct than incorrect automated advice, consistent with reduced overriding of wrong recommendations.

Position against: Decision-makers often refuse to use more accurate algorithms, and inspectors often overrode algorithmic recommendations, which points to frequent overriding rather than deference.

Evidence: id-0196, id-0318, id-0192, id-0193

- id-0196 (T2, Abstract) — Agudo et al., 2024, "The impact of AI errors in a human-in-the-loop process", [doi:10.1186/s41235-023-00529-3](https://doi.org/10.1186/s41235-023-00529-3): "Our results show that human judgment is affected when participants receive incorrect algorithmic support, particularly when they receive it before providing their own judgment, resulting in reduced accuracy."
- id-0318 (T2, Abstract) — Di Zeng et al., 2026, "Human oversight of erroneous clinical AI and decision support a systematic review and meta analysis", [doi:10.1038/s41746-026-03408-5](https://doi.org/10.1038/s41746-026-03408-5): "Across three adjusted cohorts, clinician correctness was substantially higher with correct than incorrect automated advice (pooled OR 10.19, 95% CI 7.43–13.98; I² = 0%)"
- id-0192 (T2, Abstract, first sentence) — Gubaydullina et al., 2022, "Comparing Different Kinds of Influence on an Algorithm in Its Forecasting Process and Their Impact on Algorithm Aversion", [doi:10.3390/businesses2040029](https://doi.org/10.3390/businesses2040029): "Although algorithms make more accurate forecasts than humans in many applications, decision-makers often refuse to resort to their use."
- id-0193 (T2, Research Summary (abstract)) — Kim et al., 2023, "Decision authority and the returns to algorithms", [doi:10.1002/smj.3569](https://doi.org/10.1002/smj.3569): "Inspectors often used their decision authority to override algorithmic recommendations, partly to consider other organizational objectives without improving outcomes."

Researcher decision: Decided by the researcher (Nov 28 2026, 12:59 AM CT): 'Accept both flagged and write the E1 and CAL reports.' Accepting the direct claim flagged after the follow-up cap. Widening cannot search further without a new envelope; dropping would end with no write-up.

### Secondary claim: the size of the reduction in overriding is moderated by factors such as accountability, time pressure, workload, domain expertise, and how the system presents explanations or confidence.

Claim id: `claim-replan-1-1`

Position for: Explanation design, AI literacy, expertise, familiarity, prior accuracy, time pressure and calibrated uncertainty moderate how far people rely on or override AI advice.

Position against: In some studies task complexity and interruptions had no impact on automation bias, and GPs' updating did not depend on whether they were informed about the algorithm.

Evidence: id-0063, id-0083, id-0091, id-0093, id-0207, id-0224, id-0323, id-0060, id-0062

- id-0063 (T3, Abstract) — Schoeffer et al., 2024, "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making", [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621): "Depending on which features an explanation highlights, this can foster or hinder distributive fairness: when explanations highlight features that are task-irrelevant and evidently associated with the sensitive attribute, this prompts overrides that counter AI recommendations that align with gender stereotypes."
- id-0083 (T2, Abstract) — Romeo et al., 2025, "Exploring automation bias in human–AI collaboration", [doi:10.1007/s00146-025-02422-7](https://doi.org/10.1007/s00146-025-02422-7): "While confirming some prior findings, it also sheds light on additional interacting factors such as, AI literacy, level of professional expertise, cognitive profile, developmental trust dynamics, task verification demands, and explanation complexity."
- id-0091 (T3, Abstract) — Cao et al., 2024, "Designing for Appropriate Reliance", [doi:10.1145/3637318](https://doi.org/10.1145/3637318): "calibrating model uncertainty and presenting it in a frequency format allow users to adjust their reliance accordingly and help reduce the effect of confirmation bias on their decisions."
- id-0093 (T3, Abstract) — Gill et al., 2024, "Dynamics of Reliance on Algorithmic Advice", [doi:10.1002/bdm.2414](https://doi.org/10.1002/bdm.2414): "We also investigate how personal characteristics, such as algorithm familiarity and domain experience, influence reliance on algorithmic advice. Both factors positively correlate with increased reliance, and algorithm familiarity significantly moderates the relationship between outcome feedback and reliance."
- id-0207 (T3, Abstract) — Rosbach et al., 2026, "Stuck on Suggestions", [doi:10.59275/j.melba.2026-87b1](https://doi.org/10.59275/j.melba.2026-87b1): "While time pressure did not increase the frequency of automation bias occurrence, it appeared to intensify its severity, as evidenced by a performance decline linked to increased automation reliance under cognitive load."
- id-0224 (T2, Abstract) — Zhang, 2023, "Taking Advice from ChatGPT", [doi:10.31234/osf.io/b53vn](https://doi.org/10.31234/osf.io/b53vn): "participants weigh advice more heavily if they (1) are unfamiliar with the topic, (2) used ChatGPT in the past, or (3) received more accurate advice previously."
- id-0323 (T3, Abstract) — Kashyap et al., 2026, "Explanation Depth and Trust Calibration in AI-Driven Financial Advice", [doi:10.21203/rs.3.rs-9888939/v1](https://doi.org/10.21203/rs.3.rs-9888939/v1): "A theoretically novel and significant interaction between explanation depth and finance background was found, with the finance-educated group being more susceptible to overtrust at higher explanation depths"
- id-0060 (T3, Abstract, Results) — Lyell et al., 2017, "Automation bias in electronic prescribing", [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5): "Task complexity and interruptions had no impact on AB."
- id-0062 (T2, Abstract) — Pálfi et al., 2022, "Algorithm-based advice taking and clinical judgement", [doi:10.1186/s41235-022-00421-6](https://doi.org/10.1186/s41235-022-00421-6): "Updating did not depend on whether GPs were informed about the algorithm."

Researcher decision: Decided by the researcher (Nov 28 2026, 12:34 AM CT): 'Record the four new contradiction cards as you recommend and finish E1 and CAL.' Recording another scope/outcome-definition difference, consistent with the earlier decision. The studies measured different outcomes and populations.

### Secondary claim: contrary evidence from algorithm aversion and advice-taking studies shows that, after observing algorithmic errors or in some task domains, people may override or discount AI advice more often, so automation bias is not universal.

Claim id: `claim-replan-1-2`

Position for: Algorithm aversion and advice-taking studies show people reject, discount or under-weight algorithmic advice, especially after seeing errors or in some domains, so automation bias is not universal.

Position against: Other studies find no algorithm aversion, find people too willing to follow autonomous systems, and show erroneous LLM recommendations inducing automation bias even in AI-trained physicians.

Evidence: id-0109, id-0110, id-0112, id-0115, id-0117, id-0119, id-0122, id-0127, id-0129, id-0140, id-0249, id-0251, id-0253, id-0257, id-0259, id-0265, id-0266, id-0268, id-0329, id-0334, id-0114, id-0121, id-0135, id-0137, id-0262

- id-0109 (T2, Abstract) — Pálfi et al., 2022, "Algorithm-based advice taking and clinical judgement", [doi:10.1186/s41235-022-00421-6](https://doi.org/10.1186/s41235-022-00421-6): "they retained their initial estimates 29% of the time, and fully updated them 27% of the time."
- id-0110 (T3, Abstract) — Schoeffer et al., 2024, "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making", [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621): "when explanations highlight features that are task-irrelevant and evidently associated with the sensitive attribute, this prompts overrides that counter AI recommendations that align with gender stereotypes."
- id-0112 (T2, Abstract) — Kupfer et al., 2023, "Check the box! How to deal with automation bias in AI-based personnel selection", [doi:10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723): "Decision makers who received information about system errors scored higher on verification intensity indicators and rated subjective decision quality higher, but decision makers who were informed about their responsibility, unexpectedly, did not."
- id-0115 (T3, Abstract, sentences 2 to 3) — Jussupow et al., 2024, "An Integrative Perspective on Algorithm Aversion and Appreciation in Decision-Making", [doi:10.25300/misq/2024/18512](https://doi.org/10.25300/misq/2024/18512): "On the one hand, they fail to benefit from algorithms due to algorithm aversion, as they reject decisions provided by algorithms more frequently than those made by humans."
- id-0117 (T2, Abstract, study 1 description) — Alon‐Barkat et al., 2020, "Human–AI Interactions in Public Sector Decision Making", [doi:10.1093/jopart/muac007](https://doi.org/10.1093/jopart/muac007): "In study 1 (N = 605), we test automation bias by exploring participants’ adherence to an algorithmic prediction compared to an equivalent human-expert prediction. We do not find evidence for automation bias."
- id-0119 (T2, Abstract, Results) — Der Pütten et al., 2024, "Michael is better than Mehmet", [doi:10.3389/fpsyg.2024.1416504](https://doi.org/10.3389/fpsyg.2024.1416504): "However, overall individuals relied less on biased algorithms making more changes to the algorithmic scores. Reduced reliance on the algorithms led to the increased noticing of the bias."
- id-0122 (T3, Abstract) — Fu et al., 2026, "Confidence and Algorithmic Advice", [doi:10.2139/ssrn.7145640](https://doi.org/10.2139/ssrn.7145640): "we observe, contrary to the extant literature on advice-seeking, that participants are less influenced by advice when they perceive the task as difficult."
- id-0127 (T2, Abstract) — Lehmann et al., 2022, "The risk of algorithm transparency", [doi:10.1111/poms.13770](https://doi.org/10.1111/poms.13770): "While perceiving an algorithm as too simple severely harms the use of its advice, the perception of an algorithm as being too complex has no significant effect."
- id-0129 (T2, Abstract) — Fregosi et al., 2026, "Too Sure for Our Own Good", [doi:10.1609/aaai.v40i21.38798](https://doi.org/10.1609/aaai.v40i21.38798): "Conversely, miscalibrated and low-confidence recommendations increased conservatism bias, leading users to reject even accurate AI suggestions."
- id-0140 (T3, Abstract, sentence 1) — Kagawa et al., 2025, "Examining Factors in Medical Experts’ Advice Taking", [doi:10.31234/osf.io/n8t94_v1](https://doi.org/10.31234/osf.io/n8t94_v1): "Despite computational algorithms outperforming humans in many tasks, algorithmic advice is adopted less than human advice (algorithm aversion)."
- id-0249 (T2, Abstract, sentence 2) — Mok et al., 2023, "People Perceive Algorithmic Assessments as Less Fair and Trustworthy Than Identical Human Assessments", [doi:10.1145/3610100](https://doi.org/10.1145/3610100): "people are also known to display algorithm aversion, preferring human assessments even when they are quantitatively worse."
- id-0251 (T2, Abstract) — Laupichler et al., 2025, "Algorithm aversion revisited", [doi:10.1111/bjet.70035](https://doi.org/10.1111/bjet.70035): "Participants rated the credibility and usefulness of AI‐generated text excerpts that were explicitly labelled as AI‐generated significantly lower than AI‐generated texts that were labelled as human‐written or as the result of human–AI collaboration. However, this effect was relatively small, as all texts received highly positive evaluations."
- id-0253 (T2, Abstract, first sentence) — Gubaydullina et al., 2022, "Comparing Different Kinds of Influence on an Algorithm in Its Forecasting Process and Their Impact on Algorithm Aversion", [doi:10.3390/businesses2040029](https://doi.org/10.3390/businesses2040029): "Although algorithms make more accurate forecasts than humans in many applications, decision-makers often refuse to resort to their use."
- id-0257 (T2, Research Summary) — Kim et al., 2023, "Decision authority and the returns to algorithms", [doi:10.1002/smj.3569](https://doi.org/10.1002/smj.3569): "Inspectors often used their decision authority to override algorithmic recommendations, partly to consider other organizational objectives without improving outcomes."
- id-0259 (T2, Abstract, final sentence) — Zhang, 2023, "Taking Advice from ChatGPT", [doi:10.31234/osf.io/b53vn](https://doi.org/10.31234/osf.io/b53vn): "Students under-weigh advice by over 50% and would have scored better if they trusted ChatGPT more."
- id-0265 (T2, Abstract, Study 1) — Önkal et al., 2009, "The relative influence of advice from human experts and statistical methods on forecast adjustments", [doi:10.1002/bdm.637](https://doi.org/10.1002/bdm.637): "While in both cases the advice led to improved point forecast accuracy and better calibration of the prediction intervals, the advice which apparently emanated from a statistical method was discounted much more severely."
- id-0266 (T3, Abstract, sentence 3) — Miller, 2023, "Explainable AI is Dead, Long Live Explainable AI! Hypothesis-driven Decision Support using Evaluative AI", [doi:10.1145/3593013.3594001](https://doi.org/10.1145/3593013.3594001): "research found that people often ignore recommendations because they do not trust them; or perhaps even worse, people follow them blindly, even when the recommendations are wrong."
- id-0268 (T3, Abstract, opening sentences) — Cao et al., 2026, "Algorithm aversion in academic libraries", [doi:10.1016/j.acalib.2026.103320](https://doi.org/10.1016/j.acalib.2026.103320): "Academic libraries increasingly deploy AI-enabled services such as intelligent search, recommendation systems, and chat-based assistance to support scholarly resource discovery. However, some users remain reluctant to rely on these tools."
- id-0329 (T3, Abstract) — Jones-Jang et al., 2022, "How do people react to AI failure? Automation bias, algorithmic aversion, and perceived controllability", [doi:10.1093/jcmc/zmac029](https://doi.org/10.1093/jcmc/zmac029): "participants tend to display more sensitive responses to AI’s inconsistent performance and thus make more punitive assessments of AI’s decision fairness, when compared to responses to human experts."
- id-0334 (T2, Abstract) — Inkpen et al., 2023, "Advancing Human-AI Complementarity", [doi:10.1145/3534561](https://doi.org/10.1145/3534561): "Highly proficient users were generally able to discern when they should follow the AI recommendation and typically maintained or improved their performance."
- id-0114 (T2, Abstract) — Germann et al., 2022, "Algorithm aversion in delegated investing", [doi:10.1007/s11573-022-01121-9](https://doi.org/10.1007/s11573-022-01121-9): "We find no sign of algorithm aversion: participants care about returns, but do not have strong preferences which financial intermediary obtains these returns. Contrary to what has been suggested, participants are neither quicker to lose confidence in the algorithm after seeing it err."
- id-0121 (T3, Abstract, sentence 6) — Güneysu, 2024, "Lethal Autonomous Weapon Systems and Automation Bias", [doi:10.20473/ydk.v39i3.55188](https://doi.org/10.20473/ydk.v39i3.55188): "humans tend rather to be too willing to follow the solutions generated by autonomous systems"
- id-0135 (T2, Abstract, Conclusions and Relevance) — Qazi et al., 2025, "Automation Bias in Large Language Model Assisted Diagnostic Reasoning Among AI-Trained Physicians", [doi:10.1101/2025.08.23.25334280](https://doi.org/10.1101/2025.08.23.25334280): "This trial demonstrates that erroneous LLM recommendations significantly degrade physicians’ diagnostic performance by inducing automation bias, even in AI-trained physicians."
- id-0137 (T3, Abstract) — Steyvers et al., 2025, "What large language models know and what people think they know", [doi:10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7): "users tend to overestimate the accuracy of LLM responses when provided with default explanations"
- id-0262 (T2, Abstract) — Agudo et al., 2024, "The impact of AI errors in a human-in-the-loop process", [doi:10.1186/s41235-023-00529-3](https://doi.org/10.1186/s41235-023-00529-3): "Our results show that human judgment is affected when participants receive incorrect algorithmic support, particularly when they receive it before providing their own judgment, resulting in reduced accuracy."

Researcher decision: Decided by the researcher (Nov 28 2026, 12:50 AM CT): 'Record the three new cards as you recommend and finish E1 and CAL.' Recording a genuine empirical tension, with a domain and period qualifier. People can sometimes discount advice, and erroneous LLM advice can still induce automation bias in physicians. The claim stays contested with that qualifier.

## Decisions

- The researcher (Nov 27 2026): Edit all four golden plans to answer the question directly and replan. Scope: Answer the question directly from public scholarly sources, using primary empirical studies of automation bias and of override or advice-taking behaviour. The plan must include at least one key claim that states whether automation bias reduces how often people override AI recommendations. Treat conditions, moderators, and contrary evidence such as algorithm aversion as secondary claims, not as a substitute for the direct answer.
- Approved by the researcher (Nov 27 2026): Approve all four golden plans with a follow-up envelope of 2 rounds and $1.50 each
- Decided by the researcher (Nov 28 2026, 12:10 AM CT): 'Decide the six cards as you recommend and hold the bug fix.' Recording a scope/outcome-definition difference. The two findings measure different things, so the claim stays contested with a qualifier. (claim claim-replan-1-1)
- Decided by the researcher (Nov 28 2026, 12:10 AM CT): 'Decide the six cards as you recommend and hold the bug fix.' Recording a genuine conflict in the evidence: over-reliance versus algorithm aversion. (claim claim-replan-1-2)
- Decided by the researcher (Nov 28 2026, 12:34 AM CT): 'Record the four new contradiction cards as you recommend and finish E1 and CAL.' Recording a definitional and task-domain difference, and a qualifier on the direct claim. Automation bias and algorithm aversion are not the same construct, and both can be true in different settings. (claim claim-replan-1-0)
- Decided by the researcher (Nov 28 2026, 12:34 AM CT): 'Record the four new contradiction cards as you recommend and finish E1 and CAL.' Recording another scope/outcome-definition difference, consistent with the earlier decision. The studies measured different outcomes and populations. (claim claim-replan-1-1)
- Decided by the researcher (Nov 28 2026, 12:34 AM CT): 'Record the four new contradiction cards as you recommend and finish E1 and CAL.' Recording a method and domain mismatch, not a like-for-like empirical conflict. An experimental advice-taking result set against a legal opinion piece is not a matched empirical conflict. The earlier genuine-conflict note on the empirical aversion evidence still stands. (claim claim-replan-1-2)
- Decided by the researcher (Nov 28 2026, 12:50 AM CT): 'Record the three new cards as you recommend and finish E1 and CAL.' Recording a setting and outcome-definition difference, consistent with the earlier qualifier. Lab participants failing to reject wrong advice is not the same as inspectors using formal authority for other organisational goals. The direct claim stays qualified. (claim claim-replan-1-0)
- Decided by the researcher (Nov 28 2026, 12:50 AM CT): 'Record the three new cards as you recommend and finish E1 and CAL.' Recording a genuine empirical tension, with a domain and period qualifier. People can sometimes discount advice, and erroneous LLM advice can still induce automation bias in physicians. The claim stays contested with that qualifier. (claim claim-replan-1-2)
- Decided by the researcher (Nov 28 2026, 12:59 AM CT): 'Accept both flagged and write the E1 and CAL reports.' Accepting the direct claim flagged after the follow-up cap. Widening cannot search further without a new envelope; dropping would end with no write-up. (claim claim-replan-1-0)
- Decided by the researcher (Nov 28 2026, 1:10 AM CT): 'Resume E1.' Granting another 1800 seconds of active work so the run can fix the unaccounted-sources draft rejection and write the report.
- Decided by the researcher (Nov 28 2026, 1:31 AM CT): 'merge all and show final report. Also make dark background (instead of light) so I can see that'. Rerunning synthesis on the merged governance fixes.
- Decided by the researcher (Nov 28 2026, 2:02 AM CT): 'Accept the E1 draft flagged and write the report'.

## Limitations

- Most evidence comes from abstracts rather than full texts, so effect sizes, study designs and outcome definitions could not be checked in detail.
- The direct answer and the moderator claim are graded Medium and were accepted flagged after the follow-up cap, so they do not carry a finding in this draft.
- Many records are T3 or neutral context, and studies differ in domain, population and how overriding or reliance was measured, which limits comparison across them.
- Contested positions are recorded as decided by the researcher; further searching would require a new envelope.

## Sources excluded or de-prioritised

- 01467b333d7a4bc6a8a1b7ac3ea1d300 | "Algorithms and Decision-Making in the Public Sector" | excluded | OFF_TOPIC | [doi:10.1146/annurev-lawsocsci-041221-023808](https://doi.org/10.1146/annurev-lawsocsci-041221-023808)
- 018fbc99d552430f90a7ce72431324ce | "People defer to AI moral advice, but not blindly" | excluded | OFF_TOPIC | [doi:10.1016/j.cognition.2026.106504](https://doi.org/10.1016/j.cognition.2026.106504)
- 020d87f5bf9b48cc9d3e133735261dfc | "Effects of automation transparency on trust and diagnostic decision making with an automated decision aid during medical emergencies" | corroborative | BELOW_CUTOFF | [doi:10.32657/10356/62933](https://doi.org/10.32657/10356/62933)
- 0264e6c85d3b46749b5131ee9e79d0b0 | "The accountability paradox: How holding marketers accountable hinders alignment with short-term marketing goals" | excluded | OFF_TOPIC (relevance_below_cutoff) | [doi:10.1016/j.jbusres.2020.02.047](https://doi.org/10.1016/j.jbusres.2020.02.047)
- 03aba271267d465f8f6752fff11adf5d | "Interaction between pedestrians and automated vehicles: A Wizard of Oz experiment" | excluded | OFF_TOPIC (relevance_below_cutoff) | [doi:10.1016/j.trf.2018.07.020](https://doi.org/10.1016/j.trf.2018.07.020)
- 03d05cd4d58549dea12aa77a5b1685ad | "Exploring automation bias in human–AI collaboration: a review and implications for explainable AI" | excluded | DUPLICATE (same_doi:a30120f1388841309f92bc9165cb2766) | [doi:10.1007/s00146-025-02422-7](https://doi.org/10.1007/s00146-025-02422-7)
- 06cc1fc3e9494bc28822aba0f03398f5 | "Explanations Can Reduce Overreliance on AI Systems During Decision-Making" | excluded | DUPLICATE (same_doi:f2d5760041e14058b98006d68d846b7e) | [doi:10.1145/3579605](https://doi.org/10.1145/3579605)
- 06db949d40a24a61a477d3168b31e5c3 | "Automation Bias in AI-assisted Medical Decision-making under Time Pressure in Computational Pathology" | excluded | DUPLICATE (same_doi:7e23220bd47340e38923dbd4fe7354ad) | [doi:10.1007/978-3-658-47422-5_27](https://doi.org/10.1007/978-3-658-47422-5_27)
- 09523e264053419eaaa67fb64124bb0e | "AI and employee wellbeing in the workplace: An empirical study" | excluded | OFF_TOPIC | [doi:10.1016/j.jbusres.2025.115584](https://doi.org/10.1016/j.jbusres.2025.115584)
- 0b7f428656b94c719233a85d7e8a5069 | "Ethics of Connected and Automated Vehicles: Recommendations on road safety, privacy, fairness, explainability and responsibility" | corroborative | BELOW_CUTOFF | [doi:10.2777/035239](https://doi.org/10.2777/035239), [link](https://research.aalto.fi/en/publications/eb1dc077-36a7-41a2-9f95-1f7dd1a89c22)
- 0d2fe8f4715441279c8a86f9e2ffdc68 | "A study of calibration as a measurement of trustworthiness of large language models in biomedical natural language processing" | excluded | OFF_TOPIC | [doi:10.1093/jamiaopen/ooaf058](https://doi.org/10.1093/jamiaopen/ooaf058)
- 12b9c824732b4047a72e0c94b3373670 | "Exploring the Impact of Automation Bias and Complacency on Individual Criminal Responsibility for War Crimes" | excluded | OFF_TOPIC | [doi:10.1093/jicj/mqad034](https://doi.org/10.1093/jicj/mqad034)
- 17195436ffeb4ef5954e92f3bbf07680 | "Rethinking AI in clinical decision support: a framework for reciprocal human-AI interaction" | excluded | OFF_TOPIC | [doi:10.3389/fdgth.2026.1887161](https://doi.org/10.3389/fdgth.2026.1887161)
- 172e1c3369364fdba95a7aba9337dffd | "Accountability in Code Review: The Role of Intrinsic Drivers and the Impact of LLMs" | excluded | OFF_TOPIC | [doi:10.1145/3721127](https://doi.org/10.1145/3721127)
- 17339558ac8e4c168dc0156bf045ed6e | "AI-enabled investment advice: Will users buy it?" | pending | NO_TEXT (no_extractable_text) | [doi:10.1016/j.chb.2022.107481](https://doi.org/10.1016/j.chb.2022.107481)
- 1808a9e54223446288feda5387e9be97 | "User Reliance on AI Support for Collaborative Partner Selection" | excluded | OFF_TOPIC | [doi:10.1145/3742413.3789082](https://doi.org/10.1145/3742413.3789082)
- 18fbfba8f0e74db5a1ded905f148de1c | "Towards Effective Human-AI Decision-Making: The Role of Human Learning in Appropriate Reliance on AI Advice" | corroborative | BELOW_CUTOFF | [doi:10.48550/arxiv.2310.02108](https://doi.org/10.48550/arxiv.2310.02108), [link](https://publikationen.bibliothek.kit.edu/1000169664)
- 198fa23576b64e04bc533912df2410d7 | "To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making" | excluded | DUPLICATE (same_doi:e5fc18ebdd194bb9aba4d822856acf36) | [doi:10.1145/3449287](https://doi.org/10.1145/3449287)
- 1a3a6b4d27c84db8927608c47098992f | "On the Influence of Explainable AI on Automation Bias" | excluded | DUPLICATE (same_doi:55d5649ea5f64e81af87d905cb30f8fc) | [doi:10.48550/arxiv.2204.08859](https://doi.org/10.48550/arxiv.2204.08859), [link](http://arxiv.org/abs/2204.08859)
- 1b32398c813f45aa854d96f6a94df18f | "Artificial intelligence in medical devices and clinical decision support systems" | excluded | OFF_TOPIC (relevance_below_cutoff) | [doi:10.1016/b978-0-12-813467-2.00084-5](https://doi.org/10.1016/b978-0-12-813467-2.00084-5)
- 1c0bfb7002b04a81ad0f83f09f4f4536 | "Clinical Decision Support with Large Language Models: A Theoretical Framework for Safe Integration into Resource-Constrained Health Systems" | excluded | OFF_TOPIC | [doi:10.68854/kg8sas24](https://doi.org/10.68854/kg8sas24)
- 1cc619c124b54284b84bf00b24b63b22 | "Automation bias in electronic prescribing" | excluded | DUPLICATE (same_doi:2f79502ae80340118507677fd48c65e9) | [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5)
- 20064a7150924640be1fe6f2e88865ac | "Three Challenges for AI-Assisted Decision-Making" | excluded | OFF_TOPIC | [doi:10.1177/17456916231181102](https://doi.org/10.1177/17456916231181102)
- 2023a49d6aa248859fce1103f5235326 | "Beyond Automation: The Ethical, Doctrinal, and Operational Challenges of Human-AI Collaboration in Military Decision-Making" | excluded | OFF_TOPIC | [doi:10.34739/dsd.2025.02.09](https://doi.org/10.34739/dsd.2025.02.09)
- 22c1fb317fe340b1880ca3976878329a | "Towards Human-AI Deliberation: Design and Evaluation of LLM-Empowered Deliberative AI for AI-Assisted Decision-Making" | excluded | OFF_TOPIC | [doi:10.1145/3706598.3713423](https://doi.org/10.1145/3706598.3713423)
- 240cac600735463b95fc62a88fa032e7 | "Learning When to Advise Human Decision Makers" | excluded | OFF_TOPIC | [doi:10.24963/ijcai.2023/339](https://doi.org/10.24963/ijcai.2023/339)
- 2663b9373e3146818e1679e6ee967452 | "Confidence and Algorithmic Advice" | excluded | DUPLICATE (same_doi:7de0e06eef1f48b29daba68a0691949a) | [doi:10.2139/ssrn.7145640](https://doi.org/10.2139/ssrn.7145640)
- 297a3feb225448dba14467a74950a0bf | "The Effect of past Algorithmic Performance and Decision Significance on Algorithmic Advice Acceptance" | excluded | OFF_TOPIC | [doi:10.1080/10447318.2021.1990518](https://doi.org/10.1080/10447318.2021.1990518)
- 29d56ff1f9ed43faa1153ac818f1c1d3 | "Consistent Learning-to-Defer with Expert-Conditional Advice" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2603.14324](https://doi.org/10.48550/arxiv.2603.14324), [link](https://arxiv.org/abs/2603.14324)
- 2b3386c0292f4b9cab5f2c5a895e7290 | "Section 1: Health and Clinical Mangement: The Safety and Quality of Decision Support Systems" | excluded | OFF_TOPIC | [doi:10.1055/s-0038-1638469](https://doi.org/10.1055/s-0038-1638469)
- 2d99069e81fd49adbacec89e9e0d3931 | "Cognitive Forcing for Better Decision-Making: Reducing Overreliance on AI Systems Through Partial Explanations" | excluded | OFF_TOPIC | [doi:10.1145/3710946](https://doi.org/10.1145/3710946)
- 33ad1cea8f9a45b3a8dd108f92b7b0be | "APPROPRIATE REJECTION OF INCORRECT AI ADVICE IN CLINICAL DECISION SUPPORT: A REVIEW AND SAFETY FRAMEWORK" | excluded | OFF_TOPIC | [doi:10.21474/ijar01/23524](https://doi.org/10.21474/ijar01/23524)
- 33e12246572842239ebbc69df034fb7e | "Automation bias in electronic prescribing" | excluded | DUPLICATE (same_doi:2f79502ae80340118507677fd48c65e9) | [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5)
- 3421ccdba7d5474592683544d52d57cd | "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making" | excluded | DUPLICATE (same_doi:3e42c790f53440c28ff0e223cc28b09e) | [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621)
- 36618aa07ce04878a1e3a49fdf0e1dd2 | "Automation bias and prescribing decision support – rates, mediators and mitigators" | excluded | DUPLICATE (same_work_id:9d7dcbbb948347e094696dd68138a519) | [link](https://openaccess.city.ac.uk/id/eprint/3005/1/Goddard%2C_Kate.pdf)
- 388dbcb77d824c62aaca48435082b148 | "Artificial intelligence and clinical decision support: clinicians’ perspectives on trust, trustworthiness, and liability" | excluded | DUPLICATE (same_doi:79fb88c304724974a84a7a758ee80489) | [doi:10.1093/medlaw/fwad013](https://doi.org/10.1093/medlaw/fwad013)
- 3ae4cc622ebc4401997dee6009e264a2 | "From automation to augmentation: a human-centered framework for generative AI in adaptive educational content creation" | excluded | OFF_TOPIC | [doi:10.55056/ceur-ws.org/vol-4060/paper05.pdf](https://doi.org/10.55056/ceur-ws.org/vol-4060/paper05.pdf)
- 4062760568084484ae03477a845dd779 | "Algorithmic content moderation: Technical and political challenges in the automation of platform governance" | excluded | OFF_TOPIC | [doi:10.1177/2053951719897945](https://doi.org/10.1177/2053951719897945)
- 43edc71be5f6495a973d360d2243655d | "From Trust in Automation to Trust in AI in Healthcare: A 30-Year Longitudinal Review and an Interdisciplinary Framework" | excluded | OFF_TOPIC | [doi:10.3390/bioengineering12101070](https://doi.org/10.3390/bioengineering12101070)
- 445bec72a03c492db28c6cc0e4389a1a | "Human-Centered Moderation: Expertise, Context, and Evaluation" | corroborative | BELOW_CUTOFF | [doi:10.18420/muc2026-mci-ws-102](https://doi.org/10.18420/muc2026-mci-ws-102)
- 4e9500a0ccae4a39a3fb9e0844c7cc83 | "Driving into the Loop: Mapping Automation Bias and Liability Issues for Advanced Driver Assistance Systems" | pending | NO_TEXT (no_extractable_text) | [doi:10.1007/s44206-023-00066-y](https://doi.org/10.1007/s44206-023-00066-y)
- 532b38f90bfe4b449b4aff3e9a20b782 | "How to Evaluate Trust in AI-Assisted Decision Making? A Survey of Empirical Methodologies" | excluded | DUPLICATE (same_doi:e782b64ebf684bbdab686ad9e6a178fe) | [doi:10.1145/3476068](https://doi.org/10.1145/3476068)
- 541306cc2cd24da08664fc7a269e0136 | "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making" | excluded | DUPLICATE (same_doi:3e42c790f53440c28ff0e223cc28b09e) | [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621)
- 54659379360a48e7a27d189cf7d81001 | "Large language model uncertainty proxies: discrimination and calibration for medical diagnosis and treatment" | excluded | OFF_TOPIC | [doi:10.1093/jamia/ocae254](https://doi.org/10.1093/jamia/ocae254)
- 54b6f7ab155646db876a88c882bd6baa | "Check the box! How to deal with automation bias in AI-based personnel selection" | excluded | DUPLICATE (same_doi:520082fad88045d9af50d96bb5380648) | [doi:10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723)
- 55d5649ea5f64e81af87d905cb30f8fc | "On the Influence of Explainable AI on Automation Bias" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2204.08859](https://doi.org/10.48550/arxiv.2204.08859), [link](http://arxiv.org/abs/2204.08859)
- 56191bc418714009bf090ce54f350d25 | "Automation Bias in AI-assisted Medical Decision-making under Time Pressure in Computational Pathology" | excluded | DUPLICATE (same_doi:7e23220bd47340e38923dbd4fe7354ad) | [doi:10.1007/978-3-658-47422-5_27](https://doi.org/10.1007/978-3-658-47422-5_27)
- 582cdcbb7183419db5c5dde4712accea | "Co-Rationality Mechanisms in AI Decision Support" | excluded | OFF_TOPIC | [doi:10.1080/08874417.2026.2694374](https://doi.org/10.1080/08874417.2026.2694374)
- 5892b48ad5ca4b3a905a86c8e8877652 | "Cognitive Forcing for Better Decision-Making: Reducing Overreliance on AI Systems Through Partial Explanations" | excluded | DUPLICATE (same_doi:2d99069e81fd49adbacec89e9e0d3931) | [doi:10.1145/3710946](https://doi.org/10.1145/3710946)
- 5bbcdb90d3754649a22a3b3e5cdb2430 | "Predictive uncertainty representations in clinical AI shape physicians’ advice uptake, accuracy, and trust" | excluded | OFF_TOPIC | [doi:10.1038/s43856-026-02008-4](https://doi.org/10.1038/s43856-026-02008-4)
- 5e5cc56987484a96ac8062b7944f5545 | "Rolling Out the Red (and Green) Carpet: Supporting Driver Decision Making in Automation-to-Manual Transitions" | excluded | OFF_TOPIC | [doi:10.1109/thms.2018.2883862](https://doi.org/10.1109/thms.2018.2883862)
- 658163dd4f824c1b9ed10bd6a7345238 | "Stuck on Suggestions: Automation Bias, the Anchoring Effect, and the Factors That Shape Them in Computational Pathology" | excluded | DUPLICATE (same_doi:32e122f7615f45e99eb1d53713fd1cb3) | [doi:10.59275/j.melba.2026-87b1](https://doi.org/10.59275/j.melba.2026-87b1)
- 65f5d361c7964d8c8117129447d9c88b | "Automation bias in electronic prescribing" | excluded | DUPLICATE (same_doi:2f79502ae80340118507677fd48c65e9) | [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5)
- 68c6e282d28645d6ab4507e487e29ca8 | "Investigating the Transparency and Accountability in YouTube’s Content Moderation : A study of Nigerian Creators and Local Language Content" | corroborative | BELOW_CUTOFF | [link](http://urn.kb.se/resolve?urn=urn:nbn:se:mau:diva-79884)
- 69f022d1f1e64b6487900d783523b14e | "Cognitive Forcing for Better Decision-Making: Reducing Overreliance on AI Systems Through Partial Explanations" | excluded | DUPLICATE (same_doi:2d99069e81fd49adbacec89e9e0d3931) | [doi:10.1145/3710946](https://doi.org/10.1145/3710946)
- 6c4933ae7eac4514a50ef9b234f73d6e | "Designing for Appropriate Reliance: The Role of Cognitive Bias and Trust in AI-Assisted Decision-Making" | excluded | DUPLICATE (same_work_id:eba636e80ad441daadf7c0f3e6d4093c) | [link](https://www.utupub.fi/handle/11111/15164)
- 6c4cb20fe6bf4be9aa307e83779a4389 | "Explaining AI Decisions to Mitigate Cognitive Biases in Human-AI Collaboration" | excluded | DUPLICATE (same_doi:cdd967998e25466b8981d20e8fbfd8c1) | [doi:10.54216/jchci.110205](https://doi.org/10.54216/jchci.110205)
- 6ec038158c8a4365bcb29c28205b2f0f | "Designing for Appropriate Reliance: The Roles of AI Uncertainty Presentation, Initial User Decision, and User Demographics in AI-Assisted Decision-Making" | excluded | DUPLICATE (same_doi:e514144ee6f24355b81d508382147446) | [doi:10.1145/3637318](https://doi.org/10.1145/3637318)
- 6fb1fb405778485284243250941f7075 | "Artificial Intelligence in Clinical Decision Support: Challenges for Evaluating AI and Practical Implications" | excluded | OFF_TOPIC | [doi:10.1055/s-0039-1677903](https://doi.org/10.1055/s-0039-1677903)
- 701b612017dc45248a2c80efcf3f31fc | "Algorithmic Advice as a Strategic Signal on Competitive Markets" | corroborative | BELOW_CUTOFF | [doi:10.5465/amproc.2026.19595abstract](https://doi.org/10.5465/amproc.2026.19595abstract)
- 70a25952f7d0429b9ac4bb0158e464ff | "Formal Neutrality and Unequal Liability: How Algorithmic Aversion Distorts Liability for Algorithmic Torts" | excluded | OFF_TOPIC | [doi:10.2139/ssrn.6577479](https://doi.org/10.2139/ssrn.6577479)
- 72e29722862b483da2a530f8ad1f5c81 | "The Social Dynamics of Advice Taking - Advice Utilization in a Digital Age" | corroborative | BELOW_CUTOFF | [link](https://hdl.handle.net/11250/5327189)
- 741a61f144e846249a006115f7d85d85 | "Appropriate Reliance on AI Advice: Conceptualization and the Effect of Explanations" | excluded | DUPLICATE (same_doi:c554b220228f458895875fb16a0c14a4) | [doi:10.1145/3581641.3584066](https://doi.org/10.1145/3581641.3584066)
- 75857b485d6a45159f2d6e3bf8b315d8 | "How to Evaluate Trust in AI-Assisted Decision Making? A Survey of Empirical Methodologies" | excluded | DUPLICATE (same_doi:e782b64ebf684bbdab686ad9e6a178fe) | [doi:10.1145/3476068](https://doi.org/10.1145/3476068)
- 764be4eaa93843728a6308b9bee3f79f | "Algorithm aversion? On the influence of advice accuracy on trust in algorithmic advice" | pending | UNVERIFIABLE (no_committed_excerpt) | [doi:10.1080/12460125.2022.2070951](https://doi.org/10.1080/12460125.2022.2070951)
- 776818a7528940bb95f7f5a819f9dd4c | "Designing for Appropriate Reliance: The Roles of AI Uncertainty Presentation, Initial User Decision, and User Demographics in AI-Assisted Decision-Making" | excluded | DUPLICATE (same_doi:e514144ee6f24355b81d508382147446) | [doi:10.1145/3637318](https://doi.org/10.1145/3637318)
- 78e8d3d4ec054de59ff5ff9c659d5786 | "Embedding governance in AI security culture: from trust calibration to accountable decisions" | excluded | OFF_TOPIC | [doi:10.1007/s10207-026-01265-7](https://doi.org/10.1007/s10207-026-01265-7)
- 79fb88c304724974a84a7a758ee80489 | "Artificial intelligence and clinical decision support: clinicians’ perspectives on trust, trustworthiness, and liability" | excluded | OFF_TOPIC | [doi:10.1093/medlaw/fwad013](https://doi.org/10.1093/medlaw/fwad013)
- 7c08ffc182724907a3b050d19c8e46e4 | "Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making" | excluded | DUPLICATE (same_doi:3e42c790f53440c28ff0e223cc28b09e) | [doi:10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621)
- 7df6be0a1eb24876a946602c14915a59 | "Who Should I Trust: AI or Myself? Leveraging Human and AI Correctness Likelihood to Promote Appropriate Trust in AI-Assisted Decision-Making" | excluded | OFF_TOPIC | [doi:10.1145/3544548.3581058](https://doi.org/10.1145/3544548.3581058)
- 7e23220bd47340e38923dbd4fe7354ad | "Automation Bias in AI-assisted Medical Decision-making under Time Pressure in Computational Pathology" | corroborative | BELOW_CUTOFF | [doi:10.1007/978-3-658-47422-5_27](https://doi.org/10.1007/978-3-658-47422-5_27)
- 82de7078a2554ad6b55068bc8dd8f132 | "Section 1: Health and Clinical Mangement: The Safety and Quality of Decision Support Systems" | excluded | DUPLICATE (same_doi:2b3386c0292f4b9cab5f2c5a895e7290) | [doi:10.1055/s-0038-1638469](https://doi.org/10.1055/s-0038-1638469)
- 8434339b558c4f0e867e3f481cf5cc86 | "On the Influence of Explainable AI on Automation Bias" | excluded | DUPLICATE (same_doi:55d5649ea5f64e81af87d905cb30f8fc) | [doi:10.48550/arxiv.2204.08859](https://doi.org/10.48550/arxiv.2204.08859), [link](http://arxiv.org/abs/2204.08859)
- 885149ae12a1441bb7006856b66dff22 | "Sincere or Motivated? Partisan Bias in Advice-taking" | excluded | OFF_TOPIC | [doi:10.1017/jdm.2023.28](https://doi.org/10.1017/jdm.2023.28)
- 8dd0c9dc94aa44a3aafd0a86596a3962 | "Automation bias and prescribing decision support – rates, mediators and mitigators" | excluded | DUPLICATE (same_work_id:9d7dcbbb948347e094696dd68138a519) | [link](https://openaccess.city.ac.uk/id/eprint/3005/1/Goddard%2C_Kate.pdf)
- 905f56b0141a4bfba69508d3537bc4bb | "Check the box! How to deal with automation bias in AI-based personnel selection" | excluded | DUPLICATE (same_doi:520082fad88045d9af50d96bb5380648) | [doi:10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723)
- 9150fa478eff46f990cb6559af0b2aa2 | "Human–AI Interaction in Cybersecurity: A Theoretical Study on Cognitive Bias and Decision Reliability" | excluded | OFF_TOPIC | [doi:10.15157/ijitis.2026.9.3.2064-2089](https://doi.org/10.15157/ijitis.2026.9.3.2064-2089), [link](http://journals.tultech.eu/index.php/ijitis/article/view/497)
- 921c7d6bfb08496cbeab2a3602a362f6 | "AI for Decision Support: Balancing Accuracy, Transparency, and Trust Across Sectors" | excluded | OFF_TOPIC | [doi:10.3390/info15110725](https://doi.org/10.3390/info15110725)
- 92edb28974324561aacea05ae98675a1 | "What is Human in Judgment? Comparing Automation Bias and Algorithm Aversion Between the United States Military Academy and the General Public" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2604.04333](https://doi.org/10.48550/arxiv.2604.04333), [link](https://arxiv.org/abs/2604.04333)
- 956515a85f044f57961c47fba69518eb | "The flaws of policies requiring human oversight of government algorithms" | excluded | OFF_TOPIC | [doi:10.1016/j.clsr.2022.105681](https://doi.org/10.1016/j.clsr.2022.105681)
- 957371a453d944cab513d20270967ba5 | "Automation bias and prescribing decision support – rates, mediators and mitigators" | excluded | DUPLICATE (same_work_id:9d7dcbbb948347e094696dd68138a519) | [link](https://openaccess.city.ac.uk/id/eprint/3005/1/Goddard%2C_Kate.pdf)
- 9646c4aaedd5442eb9289188a17d3c21 | "ToxiSight: Leveraging Moderator Expertise Through Behavioral Measurement in Gaming Toxicity Annotation" | excluded | OFF_TOPIC | [link](https://proceedings.mlr.press/v318/yang26a.html)
- 97ce2f5aa5654601862aabd68bffb85d | "MIT Report Finds That AI Is Leading to "Cognitive Surrender" Among Students" | corroborative | BELOW_CUTOFF | [link](https://futurism.com/future-society/mit-report-ai-cognitive-surrender-students)
- 9878c594a0424f8fbab482df71fe4e99 | "Automation: Decision Aid or Decision Maker?" | corroborative | BELOW_CUTOFF | [link](http://hdl.handle.net/2060/19980048379)
- 99cbe9269f884897b11b719fbae72b9f | "Explanations Can Reduce Overreliance on AI Systems During Decision-Making" | excluded | DUPLICATE (same_doi:f2d5760041e14058b98006d68d846b7e) | [doi:10.1145/3579605](https://doi.org/10.1145/3579605)
- 9d6250f92e0b4c1fa06fdd5801848e04 | "Algorithmic Aversion? Experimental Evidence on the Elasticity of Public Attitudes to “Killer Robots”" | excluded | OFF_TOPIC | [doi:10.1080/09636412.2023.2250259](https://doi.org/10.1080/09636412.2023.2250259)
- 9d7dcbbb948347e094696dd68138a519 | "Automation bias and prescribing decision support – rates, mediators and mitigators" | corroborative | BELOW_CUTOFF | [link](https://openaccess.city.ac.uk/id/eprint/3005/1/Goddard%2C_Kate.pdf)
- 9f4d3fff8d2f454f98488556c9296523 | "The potential of social routing advice" | corroborative | BELOW_CUTOFF | [doi:10.3990/1.9789055842377](https://doi.org/10.3990/1.9789055842377)
- a0ab0b1d3c9c4b45967f1238b2cc1d6d | "INTEGRATING ERP, IOT, AND AI FOR SMART WAREHOUSE AUTOMATION AND LOGISTICS" | corroborative | BELOW_CUTOFF | [doi:10.63125/13zhmy64](https://doi.org/10.63125/13zhmy64)
- a126a0e977714d7fb221c577bcdd2101 | "Understanding the Effect of Counterfactual Explanations on Trust and Reliance on AI for Human-AI Collaborative Clinical Decision Making" | excluded | OFF_TOPIC | [doi:10.1145/3610218](https://doi.org/10.1145/3610218)
- a2166b780d6547f8b6d1d11ad2ded4bc | "Automation bias in AI-Assisted antibiotic prescribing decisions among final-year dental students: a scenario-based experimental study" | excluded | OFF_TOPIC | [doi:10.1186/s12909-026-10227-5](https://doi.org/10.1186/s12909-026-10227-5)
- a7c0dc1e28d04a9cbbd504fffd237ec0 | "How Explainable Artificial Intelligence Can Increase or Decrease Clinicians’ Trust in AI Applications in Health Care: Systematic Review" | excluded | OFF_TOPIC | [doi:10.2196/53207](https://doi.org/10.2196/53207)
- aa833b85d4344a89ad667aa46ff35418 | "Expert Financial Advice Neurobiologically “Offloads” Financial Decision-Making under Risk" | excluded | OFF_TOPIC | [doi:10.1371/journal.pone.0004957](https://doi.org/10.1371/journal.pone.0004957)
- ab692677f25648d6856e15184c9c217e | "Automation, Algorithms, and Beyond: Why Work Design Matters More Than Ever in a Digital World" | excluded | OFF_TOPIC | [doi:10.1111/apps.12241](https://doi.org/10.1111/apps.12241)
- add076a53856427fb35c47fb31d932f7 | "Check the box! How to deal with automation bias in AI-based personnel selection" | excluded | DUPLICATE (same_doi:520082fad88045d9af50d96bb5380648) | [doi:10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723)
- ae9e3491f4cc483cbee749b50c9dc7b6 | "Algorithmic Accountability and Audit Quality in AI-Assisted Auditing: The Mediating Role of Professional Judgment Quality and the Moderating Role of AI Competence" | excluded | OFF_TOPIC | [doi:10.21203/rs.3.rs-11397635/v1](https://doi.org/10.21203/rs.3.rs-11397635/v1)
- b107adfd669d43599e35d82a8e71db45 | "To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making" | excluded | DUPLICATE (same_doi:e5fc18ebdd194bb9aba4d822856acf36) | [doi:10.1145/3449287](https://doi.org/10.1145/3449287)
- b3ed14bed68c437a883466e39a69eed1 | "Dynamics of Reliance on Algorithmic Advice" | excluded | DUPLICATE (same_doi:ea7858879b854308bfe4e3fb1c0842e2) | [doi:10.1002/bdm.2414](https://doi.org/10.1002/bdm.2414)
- b69bc69b8fb145878fb76ca2802b8d91 | "Automation bias and prescribing decision support – rates, mediators and mitigators" | excluded | DUPLICATE (same_work_id:9d7dcbbb948347e094696dd68138a519) | [link](https://openaccess.city.ac.uk/id/eprint/3005/1/Goddard%2C_Kate.pdf)
- b7ed013d337b4d3982aad8c5ea49f966 | "Automation bias in electronic prescribing" | excluded | DUPLICATE (same_doi:2f79502ae80340118507677fd48c65e9) | [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5)
- b890a02a0f4a4aa398c24a9fd205e04f | "Check the box! How to deal with automation bias in AI-based personnel selection" | excluded | DUPLICATE (same_doi:520082fad88045d9af50d96bb5380648) | [doi:10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723)
- b8a7f35f90b8449885d8b562b1bf684e | "Decision-making for automation : Hebrew and Arabic script materials in the automated library" | corroborative | BELOW_CUTOFF | [link](https://hdl.handle.net/2142/3879)
- bfe0c254bc454c1a892a180bd07e7015 | "Frictional AI. Countering Over-Reliance on Clinical Decision Support Systems via Desirable Inefficiencies" | pending | UNVERIFIABLE (missing date) | [link](https://hdl.handle.net/10281/610645)
- c554b220228f458895875fb16a0c14a4 | "Appropriate Reliance on AI Advice: Conceptualization and the Effect of Explanations" | excluded | OFF_TOPIC | [doi:10.1145/3581641.3584066](https://doi.org/10.1145/3581641.3584066)
- c59a3c4cf56d4f219a585d514cc69f33 | "Understanding the impact of explanations on advice-taking: a user study for AI-based clinical Decision Support Systems" | excluded | OFF_TOPIC | [doi:10.1145/3491102.3502104](https://doi.org/10.1145/3491102.3502104)
- c686242083fd4269b7c173db6b4430d9 | "Mitigating Automation Bias in Generative AI Through Nudges: A Cognitive Reflection Test Study" | excluded | OFF_TOPIC | [doi:10.1016/j.procs.2025.09.331](https://doi.org/10.1016/j.procs.2025.09.331)
- ca4bc5225ee24d6fa61bd063e2becf1f | "Automation bias in electronic prescribing" | excluded | DUPLICATE (same_doi:2f79502ae80340118507677fd48c65e9) | [doi:10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5)
- cafd941ee84b4cd4bf3d3fe515074ca8 | "Automation bias: exploring causal mechanisms and potential mitigation strategies" | corroborative | BELOW_CUTOFF | [link](https://openaccess.city.ac.uk/id/eprint/17889/1/Gadala%2C%20Marwa_Redacted.pdf)
- cdd967998e25466b8981d20e8fbfd8c1 | "Explaining AI Decisions to Mitigate Cognitive Biases in Human-AI Collaboration" | excluded | OFF_TOPIC | [doi:10.54216/jchci.110205](https://doi.org/10.54216/jchci.110205)
- cf830ad091af400e9ab37169ceaf2721 | "Driving into the Loop: Mapping Automation Bias and Liability Issues for Advanced Driver Assistance Systems" | excluded | DUPLICATE (same_doi:4e9500a0ccae4a39a3fb9e0844c7cc83) | [doi:10.1007/s44206-023-00066-y](https://doi.org/10.1007/s44206-023-00066-y)
- d339d290ef664cb2ae1ae287cce5cbf4 | "Development of a Holistic Assessment Framework for the Design of AI-Based Automation" | excluded | OFF_TOPIC | [doi:10.3390/safety12040091](https://doi.org/10.3390/safety12040091)
- d8745e2336474f29857e37a3fcfcb748 | "Predictive Modelling in Tobacco Cessation: Behavioural Analytics, Machine Learning, and Clinical Decision Support" | corroborative | BELOW_CUTOFF | [doi:10.70593/978-93-7185-651-5](https://doi.org/10.70593/978-93-7185-651-5)
- d89a2f8e6fc840798758ef295069e23b | "Automation bias: exploring causal mechanisms and potential mitigation strategies" | excluded | DUPLICATE (same_work_id:cafd941ee84b4cd4bf3d3fe515074ca8) | [link](https://openaccess.city.ac.uk/id/eprint/17889/1/Gadala%2C%20Marwa_Redacted.pdf)
- da90d68d0f214856a7600073f6bef9cc | "To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making" | excluded | DUPLICATE (same_doi:e5fc18ebdd194bb9aba4d822856acf36) | [doi:10.1145/3449287](https://doi.org/10.1145/3449287)
- daf9ebb422224bea8db1660b234e059d | "AUTOMATION AND RISK MITIGATION IN HEALTHCARE CLAIMS: POLICY AND COMPLIANCE IMPLICATIONS" | corroborative | BELOW_CUTOFF | [doi:10.63125/v73gyg14](https://doi.org/10.63125/v73gyg14)
- ddae0f36db70410bbe738f5d11f6a536 | "Towards a Science of Human-AI Decision Making: A Survey of Empirical Studies" | excluded | OFF_TOPIC | [doi:10.48550/arxiv.2112.11471](https://doi.org/10.48550/arxiv.2112.11471), [link](http://arxiv.org/abs/2112.11471)
- e322876231a04a068c26ee1d9fa52420 | "Aversion to Hiring Algorithms: Transparency, Gender Profiling, and Self-Confidence" | excluded | OFF_TOPIC | [doi:10.1287/mnsc.2022.02774](https://doi.org/10.1287/mnsc.2022.02774)
- e5fc18ebdd194bb9aba4d822856acf36 | "To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making" | excluded | OFF_TOPIC | [doi:10.1145/3449287](https://doi.org/10.1145/3449287)
- e782b64ebf684bbdab686ad9e6a178fe | "How to Evaluate Trust in AI-Assisted Decision Making? A Survey of Empirical Methodologies" | excluded | OFF_TOPIC | [doi:10.1145/3476068](https://doi.org/10.1145/3476068)
- e7e46d8f5ad845299a2dc009ff27cd6c | "Human performance consequences of automated decision aids" | corroborative | BELOW_CUTOFF | [doi:10.14279/depositonce-4924](https://doi.org/10.14279/depositonce-4924), [link](https://depositonce.tu-berlin.de/handle/11303/5227)
- e8d9c786798e48e89f72d7030d0271ef | "SOCIALLY EMBEDDED HUMAN-CENTERED AI: THE HUMAN FILTER AS ETHICAL INFRASTRUCTURE FOR AI-MEDIATED DECISIONS UNDER PRESSURE, HIERARCHY AND INSTITUTIONAL CONSTRAINT" | excluded | OFF_TOPIC | [doi:10.5121/ijci.2026.150404](https://doi.org/10.5121/ijci.2026.150404)
- e936b7c13312469fa6a5da5798a90014 | "HYBRID STRATEGIC DECISION-MAKING: THE SYNERGY BETWEEN EXPERT JUDGMENT AND AI SYSTEM RECOMMENDATIONS" | pending | UNVERIFIABLE (missing author) | [doi:10.37075/jomsa.2025.2.01](https://doi.org/10.37075/jomsa.2025.2.01)
- eba636e80ad441daadf7c0f3e6d4093c | "Designing for Appropriate Reliance: The Role of Cognitive Bias and Trust in AI-Assisted Decision-Making" | corroborative | BELOW_CUTOFF | [link](https://www.utupub.fi/handle/11111/15164)
- eeabfcb3df5d4f8fad37edeef02aee79 | "A Survey of AI Reliance" | excluded | OFF_TOPIC | [doi:10.1145/3776528](https://doi.org/10.1145/3776528)
- f1fe50c63c8641659dded420127fa27c | "AI-Assisted Clinical Decision Support Versus Standard Teleconsultation in Adult Medicine: A Systematic Review of Diagnostic Accuracy, Referral and Testing Decisions, and Clinician Confidence" | excluded | OFF_TOPIC | [doi:10.3390/clinpract16100181](https://doi.org/10.3390/clinpract16100181)
- f2d5760041e14058b98006d68d846b7e | "Explanations Can Reduce Overreliance on AI Systems During Decision-Making" | excluded | OFF_TOPIC | [doi:10.1145/3579605](https://doi.org/10.1145/3579605)
- f2f0e0595f21453a88660ff73726541b | "The impact of AI errors in a human-in-the-loop process" | excluded | DUPLICATE (same_doi:b138f10780c04a01a7699aac792b8f0a) | [doi:10.1186/s41235-023-00529-3](https://doi.org/10.1186/s41235-023-00529-3)
- f8105e6971cf4c86aafbab8425b95c00 | "Cognitive Forcing for Better Decision-Making: Reducing Overreliance on AI Systems Through Partial Explanations" | excluded | DUPLICATE (same_doi:2d99069e81fd49adbacec89e9e0d3931) | [doi:10.1145/3710946](https://doi.org/10.1145/3710946)
- f8383805e4d941e1a7e1509cbfb3aef6 | "A SYSTEMATIC REVIEW OF HUMAN-AI COLLABORATION IN IT SUPPORT SERVICES: ENHANCING USER EXPERIENCE AND WORKFLOW AUTOMATION" | excluded | OFF_TOPIC | [doi:10.63125/0fd1yb74](https://doi.org/10.63125/0fd1yb74)
- fadaf0a26280486fb0f069f3f73f0745 | "Enhancing Intuitive Decision-Making and Reliance Through Human–AI Collaboration: A Review" | excluded | OFF_TOPIC | [doi:10.3390/informatics12040135](https://doi.org/10.3390/informatics12040135)
- fb51d3ca789d47f6806bbf88cbfa4283 | "AI-Assisted Clinical Decision Support Versus Standard Teleconsultation in Adult Medicine: A Systematic Review of Diagnostic Accuracy, Referral and Testing Decisions, and Clinician Confidence" | excluded | DUPLICATE (same_doi:f1fe50c63c8641659dded420127fa27c) | [doi:10.3390/clinpract16100181](https://doi.org/10.3390/clinpract16100181)

Retrieved: 163. Cited: 32. Excluded or de-prioritised: 131. Unaccounted: 0.

## Reproducibility

- Run id: 702caf79eae16850
- Policy schema version: 1
- LLM mode: live
- Researcher model: claude-opus-5-5 (anthropic)
- Extractor-Evaluator model: claude-sonnet-5-5 (anthropic)
- Critic model: grok-4.7 (xai)
- Synthesizer model: claude-opus-5-5 (anthropic)

## References

Unique cited sources (32), corresponding to 75 evidence records. Each entry lists authors, year, title, venue, tier, DOI, link, and the evidence IDs that cite it. Each source is listed once.

1. Dilek Önkal; Paul B. Goodwin; Mary E. Thomson; Mustafa  Sinan Gonul; Andrew C. Pollock (2009). *The relative influence of advice from human experts and statistical methods on forecast adjustments*. Journal of Behavioral Decision Making. Tier: T2. DOI: [10.1002/bdm.637](https://doi.org/10.1002/bdm.637). Link: <https://doi.org/10.1002/bdm.637>. Evidence IDs: id-0230, id-0265.

2. David Lyell; Farah Magrabi; Magdalena Z. Raban; Lisa Pont; Melissa Therese Baysari; Richard Osborne Day; Enrico W Coiera (2017). *Automation bias in electronic prescribing*. BMC Medical Informatics and Decision Making. Tier: T3. DOI: [10.1186/s12911-017-0425-5](https://doi.org/10.1186/s12911-017-0425-5). Link: <https://doi.org/10.1186/s12911-017-0425-5>. Evidence IDs: id-0060, id-0107.

3. Saar Alon‐Barkat; Madalina Busuioc (2020). *Human–AI Interactions in Public Sector Decision Making: “Automation Bias” and “Selective Adherence” to Algorithmic Advice*. Journal of Public Administration Research and Theory. Tier: T2. DOI: [10.1093/jopart/muac007](https://doi.org/10.1093/jopart/muac007). Link: <https://doi.org/10.1093/jopart/muac007>. Evidence IDs: id-0070, id-0117.

4. Cedric Alexander Lehmann; Christiane B. Haubitz; Andreas Fügener; Ulrich W. Thonemann (2022). *The risk of algorithm transparency: How algorithm complexity drives the effects on the use of advice*. Production and Operations Management. Tier: T2. DOI: [10.1111/poms.13770](https://doi.org/10.1111/poms.13770). Link: <https://doi.org/10.1111/poms.13770>. Evidence IDs: id-0048, id-0080, id-0127.

5. Bence Pálfi; Kavleen Arora; Olga Kostopoulou (2022). *Algorithm-based advice taking and clinical judgement: impact of advice distance and algorithm information*. Cognitive Research Principles and Implications. Tier: T2. DOI: [10.1186/s41235-022-00421-6](https://doi.org/10.1186/s41235-022-00421-6). Link: <https://doi.org/10.1186/s41235-022-00421-6>. Evidence IDs: id-0062, id-0109.

6. Maximilian Germann; Christoph Merkle (2022). *Algorithm aversion in delegated investing*. Journal of Business Economics. Tier: T2. DOI: [10.1007/s11573-022-01121-9](https://doi.org/10.1007/s11573-022-01121-9). Link: <https://doi.org/10.1007/s11573-022-01121-9>. Evidence IDs: id-0067, id-0114.

7. Zulia Gubaydullina; Jan René Judek; Marco Lorenz; Markus Spiwoks (2022). *Comparing Different Kinds of Influence on an Algorithm in Its Forecasting Process and Their Impact on Algorithm Aversion*. Businesses. Tier: T2. DOI: [10.3390/businesses2040029](https://doi.org/10.3390/businesses2040029). Link: <https://doi.org/10.3390/businesses2040029>. Evidence IDs: id-0192, id-0218, id-0253.

8. S. Mo Jones-Jang; Yong Jin Park (2022). *How do people react to AI failure? Automation bias, algorithmic aversion, and perceived controllability*. Journal of Computer-Mediated Communication. Tier: T3. DOI: [10.1093/jcmc/zmac029](https://doi.org/10.1093/jcmc/zmac029). Link: <https://doi.org/10.1093/jcmc/zmac029>. Evidence IDs: id-0316, id-0321, id-0329.

9. Cordula Kupfer; Rita Prassl; Jürgen Fleiß; Christine Dagmar Malin; Stefan Thalmann; Bettina Kubicek (2023). *Check the box! How to deal with automation bias in AI-based personnel selection*. Frontiers in Psychology. Tier: T2. DOI: [10.3389/fpsyg.2023.1118723](https://doi.org/10.3389/fpsyg.2023.1118723). Link: <https://doi.org/10.3389/fpsyg.2023.1118723>. Evidence IDs: id-0065, id-0112.

10. Hyunjin Kim; Edward L. Glaeser; Andrew Hillis; Scott Duke Kominers; Michael Luca (2023). *Decision authority and the returns to algorithms*. Strategic Management Journal. Tier: T2. DOI: [10.1002/smj.3569](https://doi.org/10.1002/smj.3569). Link: <https://doi.org/10.1002/smj.3569>. Evidence IDs: id-0193, id-0222, id-0257.

11. Lillio Mok; Sasha Nanda; Ashton Anderson (2023). *People Perceive Algorithmic Assessments as Less Fair and Trustworthy Than Identical Human Assessments*. Proceedings of the ACM on Human-Computer Interaction. Tier: T2. DOI: [10.1145/3610100](https://doi.org/10.1145/3610100). Link: <https://doi.org/10.1145/3610100>. Evidence IDs: id-0214, id-0249.

12. Peter Zhang (2023). *Taking Advice from ChatGPT*. PsyArXiv (OSF Preprints). Tier: T2. DOI: [10.31234/osf.io/b53vn](https://doi.org/10.31234/osf.io/b53vn). Link: <https://doi.org/10.31234/osf.io/b53vn>. Evidence IDs: id-0224, id-0259.

13. Tim Miller (2023). *Explainable AI is Dead, Long Live Explainable AI! Hypothesis-driven Decision Support using Evaluative AI*. ACM Conference on Fairness, Accountability, and Transparency (FAccT). Tier: T3. DOI: [10.1145/3593013.3594001](https://doi.org/10.1145/3593013.3594001). Link: <https://doi.org/10.1145/3593013.3594001>. Evidence IDs: id-0231, id-0266.

14. Kori M. Inkpen; Shreya Chappidi; Keri Mallari; Besmira Nushi; Divya Ramesh; Pietro E. Michelucci; Vani Mandava; Libuše Hannah Vepřek; Gabrielle Quinn (2023). *Advancing Human-AI Complementarity: The Impact of User Expertise and Algorithmic Tuning on Joint Decision Making*. ACM Transactions on Computer-Human Interaction. Tier: T2. DOI: [10.1145/3534561](https://doi.org/10.1145/3534561). Link: <https://doi.org/10.1145/3534561>. Evidence IDs: id-0326, id-0334.

15. Jakob Schoeffer; Maria De‐Arteaga; Niklas Kühl (2024). *Explanations, Fairness, and Appropriate Reliance in Human-AI Decision-Making*. CHI Conference on Human Factors in Computing Systems. Tier: T3. DOI: [10.1145/3613904.3642621](https://doi.org/10.1145/3613904.3642621). Link: <https://doi.org/10.1145/3613904.3642621>. Evidence IDs: id-0042, id-0063, id-0110.

16. Ekaterina Jussupow; Izak Benbasat; Armin Heinzl (2024). *An Integrative Perspective on Algorithm Aversion and Appreciation in Decision-Making*. MIS Quarterly. Tier: T3. DOI: [10.25300/misq/2024/18512](https://doi.org/10.25300/misq/2024/18512). Link: <https://doi.org/10.25300/misq/2024/18512>. Evidence IDs: id-0044, id-0068, id-0115.

17. Shiye Cao; Anqi Liu; Chien-Ming Huang (2024). *Designing for Appropriate Reliance: The Roles of AI Uncertainty Presentation, Initial User Decision, and User Demographics in AI-Assisted Decision-Making*. Proceedings of the ACM on Human-Computer Interaction. Tier: T3. DOI: [10.1145/3637318](https://doi.org/10.1145/3637318). Link: <https://doi.org/10.1145/3637318>. Evidence IDs: id-0049, id-0091, id-0138.

18. Astrid Marieke Rosenthal-Von Der Pütten; Alexandra Sach (2024). *Michael is better than Mehmet: exploring the perils of algorithmic biases and selective adherence to advice from automated decision support systems in hiring*. Frontiers in Psychology. Tier: T2. DOI: [10.3389/fpsyg.2024.1416504](https://doi.org/10.3389/fpsyg.2024.1416504). Link: <https://doi.org/10.3389/fpsyg.2024.1416504>. Evidence IDs: id-0072, id-0119.

19. Gökhan Güneysu (2024). *Lethal Autonomous Weapon Systems and Automation Bias*. Yuridika. Tier: T3. DOI: [10.20473/ydk.v39i3.55188](https://doi.org/10.20473/ydk.v39i3.55188). Link: <https://doi.org/10.20473/ydk.v39i3.55188>. Evidence IDs: id-0074, id-0121.

20. Andrej Gill; Robert M. Gillenkirch; Julia Ortner; Louis John Velthuis (2024). *Dynamics of Reliance on Algorithmic Advice*. Journal of Behavioral Decision Making. Tier: T3. DOI: [10.1002/bdm.2414](https://doi.org/10.1002/bdm.2414). Link: <https://doi.org/10.1002/bdm.2414>. Evidence IDs: id-0093.

21. Ujué Agudo; Karlos G. Liberal; Miren Arrese; Helena Matute (2024). *The impact of AI errors in a human-in-the-loop process*. Cognitive Research Principles and Implications. Tier: T2. DOI: [10.1186/s41235-023-00529-3](https://doi.org/10.1186/s41235-023-00529-3). Link: <https://doi.org/10.1186/s41235-023-00529-3>. Evidence IDs: id-0196, id-0227, id-0262.

22. Giuseppe Romeo; Daniela Conti (2025). *Exploring automation bias in human–AI collaboration: a review and implications for explainable AI*. AI & Society. Tier: T2. DOI: [10.1007/s00146-025-02422-7](https://doi.org/10.1007/s00146-025-02422-7). Link: <https://doi.org/10.1007/s00146-025-02422-7>. Evidence IDs: id-0083, id-0130.

23. Ihsan Ayyub Qazi; Ayesha Ali; Asad Ullah Khawaja; Muhammad Junaid Akhtar; Ali Zafar Sheikh; Muhammad Hamad Alizai (2025). *Automation Bias in Large Language Model Assisted Diagnostic Reasoning Among AI-Trained Physicians*. medRxiv. Tier: T2. DOI: [10.1101/2025.08.23.25334280](https://doi.org/10.1101/2025.08.23.25334280). Link: <https://doi.org/10.1101/2025.08.23.25334280>. Evidence IDs: id-0088, id-0135.

24. Mark Steyvers; Heliodoro Tejeda; Aakriti Kumar; Catarina Belem; Sheer Karny; Xinyue Hu; Lukas W. Mayer; Padhraic Smyth (2025). *What large language models know and what people think they know*. Nature Machine Intelligence. Tier: T3. DOI: [10.1038/s42256-024-00976-7](https://doi.org/10.1038/s42256-024-00976-7). Link: <https://doi.org/10.1038/s42256-024-00976-7>. Evidence IDs: id-0090, id-0137.

25. Rina Kagawa; Hidehito Honda; Masaru Sanuki; Hirokazu Nosato (2025). *Examining Factors in Medical Experts’ Advice Taking: Designing Advice that Overcome Algorithm Aversion*. PsyArXiv (OSF Preprints). Tier: T3. DOI: [10.31234/osf.io/n8t94_v1](https://doi.org/10.31234/osf.io/n8t94_v1). Link: <https://doi.org/10.31234/osf.io/n8t94_v1>. Evidence IDs: id-0094, id-0140.

26. Matthias Carl Laupichler; Nils Knoth; Johannes Schleiß; Tobias Raupach (2025). *Algorithm aversion revisited: The role of AI literacy and attitudes towards AI in shaping perceptions of AI ‐generated texts*. British Journal of Educational Technology. Tier: T2. DOI: [10.1111/bjet.70035](https://doi.org/10.1111/bjet.70035). Link: <https://doi.org/10.1111/bjet.70035>. Evidence IDs: id-0216, id-0251.

27. Rongrong Fu; Fabian Gerstmeier; Michel Tolksdorf (2026). *Confidence and Algorithmic Advice*. SSRN Electronic Journal. Tier: T3. DOI: [10.2139/ssrn.7145640](https://doi.org/10.2139/ssrn.7145640). Link: <https://doi.org/10.2139/ssrn.7145640>. Evidence IDs: id-0046, id-0075, id-0122.

28. Caterina Fregosi; Lucia Vicente; Andrea Campagner; Federico Cabitza (2026). *Too Sure for Our Own Good: A User Study on AI Confidence and Human Reliance*. Proceedings of the AAAI Conference on Artificial Intelligence. Tier: T2. DOI: [10.1609/aaai.v40i21.38798](https://doi.org/10.1609/aaai.v40i21.38798). Link: <https://doi.org/10.1609/aaai.v40i21.38798>. Evidence IDs: id-0082, id-0129.

29. Fenfang Cao; Lvting Bu; Yi Huang; Yu Chi; Hengyi Fu (2026). *Algorithm aversion in academic libraries: User resistance to AI-enabled discovery and search services*. The Journal of Academic Librarianship. Tier: T3. DOI: [10.1016/j.acalib.2026.103320](https://doi.org/10.1016/j.acalib.2026.103320). Link: <https://doi.org/10.1016/j.acalib.2026.103320>. Evidence IDs: id-0199, id-0233, id-0268.

30. Emely Rosbach; Jonas Ammeling; Jonathan Ganz; Christof Bertram; Thomas Conrad; Andreas Riener; Marc Aubreville (2026). *Stuck on Suggestions: Automation Bias, the Anchoring Effect, and the Factors That Shape Them in Computational Pathology*. The Journal of Machine Learning for Biomedical Imaging. Tier: T3. DOI: [10.59275/j.melba.2026-87b1](https://doi.org/10.59275/j.melba.2026-87b1). Link: <https://doi.org/10.59275/j.melba.2026-87b1>. Evidence IDs: id-0207, id-0242.

31. Shivanshu Kashyap; Nikita Srivastava (2026). *Explanation Depth and Trust Calibration in AI-Driven Financial Advice: A Behavioural Experiment*. Research Square. Tier: T3. DOI: [10.21203/rs.3.rs-9888939/v1](https://doi.org/10.21203/rs.3.rs-9888939/v1). Link: <https://doi.org/10.21203/rs.3.rs-9888939/v1>. Evidence IDs: id-0317, id-0323, id-0331.

32. Di Zeng; Jianyong Lei; Zhihui Li (2026). *Human oversight of erroneous clinical AI and decision support a systematic review and meta analysis*. npj Digital Medicine. Tier: T2. DOI: [10.1038/s41746-026-03408-5](https://doi.org/10.1038/s41746-026-03408-5). Link: <https://doi.org/10.1038/s41746-026-03408-5>. Evidence IDs: id-0318, id-0325, id-0333.
