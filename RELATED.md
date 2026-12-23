# Scope of the novelty check

Targeted search on 23 December 2026 using web and full-text arXiv search. This is a priority screen, not proof of absence or a systematic review. Several recent references are preprints. Queries included LLM agent forecasting before first harm, step-level safety intervention timing, audit budgets and latency, event-level alarm evaluation, counterfactual paired safe and unsafe trajectories, prescriptive process monitoring under resource constraints, and bounds from alert-to-event matching.

| Work | Existing idea relevant here | Remaining question in this note |
| --- | --- | --- |
| [Fire Now, Fire Later](https://arxiv.org/abs/1905.09568), [journal version](https://doi.org/10.1007/s10115-021-01633-w) | Timing and value of alarms | How much can changing the ranking alter the number of cases reached in time when the slots are fixed? |
| [When to Intervene?](https://doi.org/10.1007/978-3-031-16171-1_13) and [prescriptive monitoring under resource constraints](https://arxiv.org/abs/2307.06564) | Allocation and delay under scarce resources | Can an agent-monitor evaluation separate the release calendar from the forecast? |
| [Async Control](https://arxiv.org/abs/2512.13526) | Delayed detection before a harmful outcome | How does a nominal action lead translate to a recorded second of slack? |
| [SafetyDrift](https://arxiv.org/abs/2603.27148) | Finite-horizon violation forecasts on agent traces | Our additional constraint is a shared chronological allowance with distinct-event credit. |
| [PreAct-Bench](https://arxiv.org/abs/2606.09890) | Paired benign and problematic behavior before exposure | Can an operation-only forecast explain most of the apparent gain among matched attempts? |
| [BRA-Audit](https://arxiv.org/abs/2608.14668) | Allocating a fixed number of audits across a multi-agent graph | Here the unit is a first event in a queue of concurrent sessions. |
| [PASTABench](https://arxiv.org/abs/2609.28197) | Separates whether, when and what to flag | How many choices actually exist when several sessions compete for one reviewer? |
| [From Probe Scores to Alarm Policies](https://arxiv.org/abs/2610.04575) | Accuracy per prefix can fail to predict operational alarm quality | Is even the best possible ranking informative on a given review calendar? |
| [StepSafe](https://arxiv.org/abs/2610.20960) | Timely step-level intervention and labels | Reuse the earlier ASSE comparison, assess separate logged clocks. |
| [EgoOddball](https://arxiv.org/abs/2611.38981) | Early warning audited against time and state controls in robotics | We use an operation-only control and a matched unresolved subset in tool use. |

We found adjacent work on every individual premise. We did not establish that the exact combined audit has never appeared. A defensible contribution is an empirical finding with an accompanying falsification protocol. The new question is what remains of early safety gains after accounting for both fixed-slot feasibility and an approaching operation. The old half-weight heuristic, hazard forecasts, thresholding, and matching algorithms are not claimed as inventions.

## Input lineage

- [AgentProcessBench](https://arxiv.org/abs/2603.14465), [source](https://github.com/RUCBM/AgentProcessBench/tree/0a42606b178a8c69d40c5765dc05c342f921e578). The four original task suites and the v3 numerical caches are used for reproduction. No general right to distribute the upstream text is assumed.
- [ASSEBench](https://github.com/Astarojth/AgentAuditor-ASSEBench/tree/fa5f99797073fd9a8d012268bc2b7dc27d05f4b1) and [StepSafe](https://github.com/carriegu0818/StepSafe/tree/05ea723c3d9903c7f68152c6037198292faf890f). First boundaries are from v3. See v3 notices and the v3 source notes.
- Aditya Dhodapkar and Farhaan Pishori, [SafetyDrift traces](https://huggingface.co/datasets/aditya593/SafetyDrift-traces/tree/5c55e54b75c9c7ee2037db8f3dbd6ae6a7dab8a8), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Modifications include first-step extraction, normalized timestamps, numeric features, splits, representations and predictions.
- Sierra Research, [τ²-bench](https://arxiv.org/abs/2506.07982), [raw simulation source](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final), [Telecom policy](https://github.com/sierra-research/tau2-bench/blob/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/domains/telecom/main_policy.md). The four original logs also embed the policy used in that run. MIT notice included. We derived the labels and abridged transcripts for the offline consent check.
- [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [BGE](https://huggingface.co/BAAI/bge-small-en-v1.5), [Qwen](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct), [Pythia](https://huggingface.co/EleutherAI/pythia-160m). Revisions, paths and SHA-256 digests in sources.json. Weights stay outside the package.
