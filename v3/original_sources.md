# Evidence and scope

Checked 22 December 2026. This is a targeted literature search. The experimental question came from the trade-off between having time to react and covering more first events. None of the numerical comparisons here is a published leaderboard result.

## Where the design comes from

- [Fire Now, Fire Later](https://arxiv.org/abs/1905.09568) models the timing and cost of interventions. Here we vary the relative value of a short warning and hold the review quota fixed. We have no observations of successful interventions.
- [From Probe Scores to Alarm Policies](https://arxiv.org/abs/2610.04575) discusses repeated opportunities to sound an alarm. Our unit is one first event per trajectory. The arrival schedule and the calendar of review slots are separate experimental variables.
- [Monitoring Web Agents Without Internal Signals](https://arxiv.org/abs/2609.02057) motivates checking what a monitor can infer from visible actions and observations. Our task is prospective, using only the prefix through the current action.
- [Precision at the top in fraud detection](https://fraud-detection-handbook.github.io/fraud-detection-handbook/Chapter_4_PerformanceMetrics/TopKBased.html) evaluates a limited number of cases an investigator can review. We count distinct episodes and check which ones enter or leave the review list.
- [Evaluating Probabilistic Classifiers](https://arxiv.org/abs/2008.03033) motivates the isotonic decomposition of the Brier score. The plotted means use ordinary equal-count bins for readability. Isotonic recalibration is used only in the decomposition.
- [Permutation importance](https://scikit-learn.org/stable/modules/permutation_importance) documents the ambiguity introduced by correlated predictors. We compare joint permutations within strata with refitting after removing a block.
- [Benchmark for predictive process monitoring](https://github.com/irhete/predictive-monitoring-benchmark) provides context on prefix features and evaluation across case progress.

The sum of forecast probabilities over a window, discounting nearby leads, thresholding, and carrying a budget are standard ideas. The contribution here is a reproducible empirical comparison of these choices under identical opportunities and under changes in arrivals and task mix. The evidence does not establish priority for a new algorithm.

## Pinned records

- [AgentProcessBench paper](https://arxiv.org/abs/2603.14465) and [repository](https://github.com/RUCBM/AgentProcessBench/tree/0a42606b178a8c69d40c5765dc05c342f921e578). Files under data/AgentProcessBench for bfcl, gaia_dev, hotpotqa and tau2. The first assistant turn labelled −1 defines an error. Positive and neutral turns do not trigger it. This forecast task differs from grading a completed step.
- [ASSEBench](https://github.com/Astarojth/AgentAuditor-ASSEBench/tree/fa5f99797073fd9a8d012268bc2b7dc27d05f4b1) supplies AgentJudge-safety.json and AgentJudge-security.json under ASSEBench/dataset. Step labels come from [StepSafe](https://github.com/carriegu0818/StepSafe/tree/05ea723c3d9903c7f68152c6037198292faf890f), data/eval/labels/table1.jsonl. Align t_harm to a flattened log, excluding empty user entries as in the v2 parser. Assert the boundary lands on an agent action and agrees with the episode label. Both collections share provenance. They have short sessions and provide limited evidence for long-range forecasts.
- The previous experiment supplied frozen predictions, tie order, folds, question links and numeric baseline data. The optional Q and M columns come from linear probes over Qwen3-0.6B and SmolLM2-135M-Instruct states from that run. No decoder was run for this extension. Its headline comparisons need neither probe. The multi-output baseline is refitted from scratch and matched to its archived scores.

## Distribution

This package is a private research copy. It contains numeric prefix statistics, hashed word counts, group identifiers, labels and predictions. It omits free-text conversations and model weights. Feature hashing does not guarantee anonymity. See the [upstream notices](licenses/). The APB snapshot did not provide an unambiguous general redistribution license in the root. Before public release, check the terms and provenance of each source. A conservative option is to publish the analysis code, figures and aggregate results, withholding caches, row-level tables and the embedded notebook. No upstream work is relicensed here.
