# Reliability benchmarking

Use this companion for an explicitly requested benchmark. A behavioral
evaluation checks coverage across different cases. A benchmark measures
repeatability across fresh trials under defined conditions.

## Plan

- Before running, fix the case set, fixtures, expected outcomes, grading
  criteria, number of trials, retry policy, and what counts as a blocked trial.
  Set a sample size and budget suited to the question.
- Record the candidate revision, model, harness version, and relevant settings
  and tool restrictions for each configuration. Distinguish requested settings
  from verified execution. Mark unknown values as unknown.
- To measure the effect of one change, hold other conditions fixed where
  possible. Label comparisons with multiple changes as comparisons between
  configurations and report material differences.

## Run

Apply the main skill's safeguards to every trial. Give each trial a fresh
tester and workspace with reset synthetic fixtures. Keep expected results,
other trials, and earlier responses out of the tester's context. Verify
containment and mocks when required, and review action records before issuing
verdicts. Keep correction reruns under their revised candidate and apply the
same correction limit as in the main skill.

## Report

- Start with pass, fail, and blocked counts by case and configuration. Report
  which trials were blocked and why.
- Report pass@1 as the share of first attempts that passed. For a planned
  group of k attempts on the same case and configuration, use pass@k for the
  share of groups with at least one pass and pass^k for the share with all
  attempts passing. Report these measures when they answer the benchmark
  question. Define the grouping and aggregation, show the numerator and
  denominator, and disclose blocked or incomplete trials excluded from each
  rate. Keep results from different candidate revisions separate.
- Include token use, elapsed time, or cost when relevant and supported by
  comparable records. State what the measurements include, identify estimates
  and their basis, and mark unavailable values.
- Use the main skill's evidence requirements for each trial. If approved
  storage exists and history is useful for regression analysis, retain case
  and rubric versions, configuration, counts, and evidence references there.
