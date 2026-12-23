# When can a better monitor matter?

A private research draft for Roman, 23 December 2026. AI-assisted analysis of existing benchmark logs. No live tools or customer accounts were used.

## Коротко

Двукратное улучшение на исходных ошибках задач воспроизвелось. На новых данных с отметками нарушений оно не повторилось. Главный вопрос для следующей работы состоит в том, отличает ли монитор отсутствие согласия от самого факта приближения покупки. Важна и возможность успеть до команды. При редких фиксированных проверках даже идеальный прогноз может ничего не изменить.

Сначала пройди независимую проверку в отдельном файле Telecom_review.html. До этого лучше не смотреть таблицы с разметкой в results. Форма содержит диалоги симулятора на английском. По умолчанию открыты 40 случаев. Сохрани ответы кнопкой «Скачать ответы». Чтобы сопоставить ответы с автоматическим правилом, положи telecom_review.json в эту папку и выполни команду ниже. Это пилотная проверка разметки. Она не позволяет оценить частоту нарушений в обычном потоке заявок.

```bash
python review_score.py telecom_review.json
```

## Reading order

1. Monitoring_Findings_v4.pdf gives the six-page overview for a research discussion.
2. RESEARCH.md gives the assumptions, proof of the calendar bounds, exact interpretation of the matched diagnostics and a proposal for a follow-up.
3. RELATED.md maps prior work and source provenance. design.md and extension.md are dated working records. They are not a public preregistration. frozen.txt contains their hashes.
4. results/step.csv and v3/results/repeat.csv cover the original step-based question. results/time.csv and results/bounds.csv use separate grouped clocks. results/full_clock_*.csv pool the clocks. results/phase.csv changes the release offset. results/late.csv restricts the start of review eligibility. results/matched.csv and results/success.csv address the operation-only control. results/future.csv tests temporal transfer.
5. The nine results/run_*.json files document fresh forward passes, revisions, dimensions, timings and hashes. The four models here are frozen text encoders including two causal decoders, with learned classification heads. The acting models in the original logs were not rerun.

In the tables, drift means SafetyDrift and telecom means τ²-bench Telecom. forest_any estimates a marked event in the next ten actions. forest_half discounts offsets 1 to 4. clock_5 predicts a mark with five seconds of lead. opp_any predicts any first top-up. age_any uses the decision number only. A hit is a distinct session flagged in time. A hit does not demonstrate prevention. Fixed and carry compare different review policies with the same credit limit, and can spend different totals. Telecom marks the absence of an earlier monetary expression, not a human finding about consent.

## Reproduce

Use the extracted project root as the working directory. Work in a copy. Commands regenerate outputs. Use a fresh Python 3.12 environment with UTF-8 enabled. On Windows set PYTHONUTF8=1 before running. Run the optional integrity check before overwriting any output. The sha256sum command is available on Linux.

```bash
sha256sum --quiet -c SHA256SUMS
python -m pip install -r requirements.txt
python run.py replay
```

After installation, replay works offline. It recomputes policy tables and comparisons from the included out-of-fold predictions. It runs the budget, menu, original-count and headline checks, including 120 small exact-enumeration tests. Source-based diagnostics, chronological model fits and text inputs are not rebuilt in this mode. To refit the forests and probes offline using the supplied numeric features and frozen vectors, including new chronological fits and the twelve original splits, run the following.

```bash
python run.py refit
```

The optional full path downloads 390 pinned inputs (about 1.82 GB before environment installation), checks their digests, rebuilds the two new trace datasets and reruns the text models and diagnostics. It retains the original v3 numerical baseline inputs. Use an environment with PyTorch CPU bfloat16 support. The run used PyTorch 2.8.0+cpu and Transformers 4.57.6. Predictions close to ties can vary across hardware or package versions. The report is a written analysis of this run and will not update automatically.

```bash
python -m pip install -r requirements-full.txt
python run.py fresh
```

The separately supplied blind review page can also be regenerated using the downloaded Telecom logs, evidence.py and make_review.py. report.py renders the PDF with ReportLab and needs INTER_DIR pointing to Inter_400Regular.ttf and Inter_700Bold.ttf. Fonts, model weights, raw agent logs, external accounts and API keys are not included.

## Reuse

Keep this working bundle private. It contains derived features and benchmark-specific metadata. Check each upstream license before sharing data, weights, derived files or a public repository. In particular SafetyDrift uses CC BY-NC 4.0. See RELATED.md, sources.json and the v3 notices. The assumptions and numerical findings in RESEARCH.md take precedence over earlier planning notes.
