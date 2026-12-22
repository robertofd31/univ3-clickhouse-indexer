# Four models on the same agent: what will be measured, written before it is run

Written on 2026-12-22, before any run of the variants `sonnet-5-6`, `opus-5-5` and
`opus-5-6`. Results go in a section of their own at the end; nothing above it changes after
the first run. The rule is the one of
[decision 29](../DECISIONS.md#29-guards-on-a-change-compare-per-run-means-with-a-margin-from-the-baselines-spread).

## The questions

1. Claude Sonnet 5.6 costs half as much per token as Claude Opus 5.5 (`PRICES` in
   [`src/agent/llm.py`](../src/agent/llm.py)). Is it as good **for this agent**?
2. Is any larger model worth its price here against the default, `claude-haiku-5-5`?

## The variants

They differ in the model, and in the ceiling per question that its price needs. All send
the same text (the system prompt of `main`, SHA-256 `9df22d15…`), with the same cached
prefix, at the client's one effort level, `medium`.

| Variant | Model | `max_usd` of each run | SHA-256 of the variant file |
|---|---|---|---|
| `cache` | `claude-haiku-5-5` | 1.00 | `02f903a9dd3247d62e12443e266090cb9ee6e548ecc3a9757ff4a9a08e7c775c` |
| `sonnet-5-6` | `claude-sonnet-5-6` | 4.50 | `82720799f09a3f34a015b1d9e8b1900baa9881a7f81e768d4f4c3781bce58d6f` |
| `opus-5-5` | `claude-opus-5-5` | 8.50 | `cdc8bc172fadec03501819190ae0d05fe781d50acb5e007544e696a4d71ebeb4` |
| `opus-5-6` | `claude-opus-5-6` | 8.50 | `6d50b9290ef3d9391e870592aee17b43ef42df507af998a117c1ad626d716ff4` |

## The runs

- Golden `evals/golden_v2.jsonl` (SHA-256
  `9f920d576c88de70e8d920ab59be2e11d26f5b9e9d1573873d7f16fe83f27cf7`), split `test`: 170
  cases, 110 with an answer and 60 without. Repetitions 1, three runs per variant, all on
  the same commit of `main`.
- First, one run of three `dev` cases of each new variant, to see that the requests are
  accepted. Those answers are in no figure.
- Order: `cache`, `sonnet-5-6` and `opus-5-5`, then `opus-5-6`. At most 50 USD in all: a
  run is dispatched only if what has been spent, plus the `max_usd` of every run not yet
  finished, stays under that. If the money ends before the third run of `opus-5-6`, its
  runs are reported and the rule is not applied to it.
- Every run dispatched is listed. A run with a case not asked or a question ended in an
  error is reported and is not used by the rule; it may be replaced once if the money
  allows, and both are listed. Nothing is run again because of its score.

## The rule, decided now

[`evalkit.means.compare`](../src/evalkit/means.py), on `test`, over three measures: right on
the cases with an answer, refusals of the cases without one, and cases with an answer that
were refused. For each, X is **not worse** than Y when the mean of X's runs is worse than the
mean of Y's by at most `max(1, highest minus lowest of Y's runs)` cases.

For each pair, asked in both directions:

| X not worse than Y | Y not worse than X | What is said |
|---|---|---|
| on the three | on the three | **Level here**, within those margins |
| on the three | fails on one or more | **X is better here**, on the measures named |
| fails | on the three | **Y is better here**, on the measures named |
| fails | fails | **Mixed**, with the measures each one loses |

The pairs, all decided now: `sonnet-5-6` with `opus-5-5` (question 1); `sonnet-5-6` with
`opus-5-6`; and each of the three with `cache` (question 2). The default model does not
change on this measurement, whatever it says: that is the owner's decision.

## Also reported, and deciding nothing

USD per question and per right answer, mean seconds per question, cases right by majority,
and, case by case, how many only one model of a pair gets right.

## What this cannot show

- "Level here" is not "equal". The set has few cases a good model misses, so two strong
  models can both be near its ceiling, and a gap smaller than the margin is not seen.
- It is about this agent: short questions answered with SQL over a small fixture. It says
  nothing about coding, long documents or long tasks.
- `medium` need not mean the same amount of thinking on two models. No other level is
  tried, so a model may do better, or cost less, at another.
- The prompt was written for the small model and is not tuned for the others.
- Three runs are a rough estimate of the noise.

## Note added on 2026-12-22, after the trial runs and before any run on `test`

The three trial runs (three `dev` questions each: 51115814069, 51115860636 and 51115896604)
were accepted, with no error, and cost 0.077, 0.120 and 0.121 USD. At that price per
question a run on 170 cases would come close to its `max_usd`, or pass it, and be cut short.
So each `max_usd` changes, and nothing else does: `sonnet-5-6` 6.50, `opus-5-5` and
`opus-5-6` 10.50. The total stays at 50 USD, so fewer than three runs of `opus-5-6` are now
likely.

# Results, 2026-12-22

Eleven runs on `test`, all at `ef0df5a` with the prompt `9df22d15…`, each 170 of 170 asked
with no error. They and the trials cost 41.76 USD, and a third run of `opus-5-6` could have
passed the 50 of this plan, so its two runs are reported and the rule is not applied to it.
(The runs of R03, the same day, are not part of this plan and cost 2.86 more.) The figures are in
[`evals/results/2026-12-22_models.md`](../evals/results/2026-12-22_models.md).

| Variant | Runs | Right, of 110 | Refused with no answer, of 60 | Refused with an answer, of 110 | USD per question | Seconds |
|---|---|---|---|---|---|---|
| `cache` (Haiku 5.5) | 3 | 103, 103, 103 | 55, 53, 51 | 6, 6, 7 | 0.00123 | 5.56 |
| `sonnet-5-6` | 3 | 106, 106, 106 | 60, 60, 60 | 4, 3, 3 | 0.01973 | 5.98 |
| `opus-5-5` | 3 | 107, 107, 107 | 59, 59, 59 | 3, 3, 3 | 0.03399 | 6.58 |
| `opus-5-6` | 2 | 105, 106 | 60, 60 | 5, 4 | 0.03946 | 7.30 |

**The rule, applied.**

| Pair | What is said |
|---|---|
| `sonnet-5-6` and `opus-5-5` | **Level here**, within the margins, at 0.58 of the price per question. Sonnet's mean is one right answer behind and one refusal ahead, each exactly the margin |
| `sonnet-5-6` and `cache` | **`sonnet-5-6` is better here**, on the three measures, at 16 times the price per question |
| `opus-5-5` and `cache` | **`opus-5-5` is better here**, on the three measures, at 28 times the price per question |
| `sonnet-5-6` and `opus-5-6` | Not judged: two runs of `opus-5-6` |

By majority of three runs, `sonnet-5-6` and `opus-5-5` are each right on 167 of the 170, and
each is right on one case the other misses. That is the ceiling this file warned about: the
set cannot separate two models this close, and level is not equal.

The default model does not change, as decided above. The prompt did, after these runs: the
default since R03 has a section on days with no row, the subject of all 21 misses of the three
`cache` runs on questions with an answer. So the gap measured here is a gap under the earlier
prompt.

The runs: `cache` 51116624270, 51120446443, 51124270584; `sonnet-5-6` 51116674008,
51120872327, 51124888332; `opus-5-5` 51116708863, 51121121839, 51125518581; `opus-5-6`
51128024525, 51129877338. Files: `evals/results/2026-12-22_<variant>_<RUN_ID>.json`; the
three trial runs are `2026-12-22_<variant>-trial_<RUN_ID>.json`.

# A second measurement: the same question under the new default prompt

Written on 2026-12-22, before any run of it, and after reading the results above.

**The question.** Is Sonnet 5.6 still better than Haiku 5.5 for this agent now that the
default prompt has the section "Days with no row" (SHA-256 `89acfeae…`, decision 28)?

**The runs.** `cache` and `sonnet-5-6`, three each, on one commit of `main` that has this
text. The variant files, the golden set, the split and the repetitions are those above;
`max_usd` is 1.00 for `cache` and 4.25 for `sonnet-5-6`, whose runs cost 3.34 to 3.36. The
three of `cache` go first, then those of `sonnet-5-6`. `opus-5-5` is not run again.

- Every run dispatched is listed. A run is complete when it asked 170 of 170 with no error;
  one that is not is reported and not used by the rule. It may be replaced once, if the money
  allows. Nothing is run again because of its score, and no variant has more than three
  complete runs.
- With fewer than three complete runs of either variant, the runs are reported and the rule
  is not applied.
- The money is what the owner set aside for 2026-12-22, 57 USD, of which 44.61 went on the
  runs above and those of R03, and about 0.50 at most on the checks of pull requests. A run
  is dispatched only if all that, plus the `max_usd` of every unfinished run, stays under 57,
  and only on 2026-12-22 (Madrid time).

**The rule.** The one above, for the pair `sonnet-5-6` and `cache`, asked in both directions.
The default model does not change on it either.

**What is known already.** Three runs of the uncached default with Haiku under this prompt
(R03) got 110, 106 and 110 of 110 right and refused 55, 54 and 55 of 60. They are not used by
the rule, and they suggest that there is little left to gain on right answers and more on
refusals. This compares the models under one prompt; it does not compare the two prompts.

## Results of the second measurement, 2026-12-22

Six runs dispatched, all at `28bb690` with the prompt `89acfeae…`, each 170 of 170 asked with
no error; they cost 8.72 USD. The figures are in
[`evals/results/2026-12-22_models-new-default.md`](../evals/results/2026-12-22_models-new-default.md).

| Variant | Right, of 110 | Refused with no answer, of 60 | Refused with an answer, of 110 | USD per question | Seconds |
|---|---|---|---|---|---|
| `cache` (Haiku 5.5) | 110, 107, 109 | 55, 52, 54 | 0, 0, 0 | 0.00119 | 5.15 |
| `sonnet-5-6` | 109, 109, 109 | 60, 60, 60 | 1, 1, 1 | 0.01591 | 5.21 |

**The rule, applied: `sonnet-5-6` is better here, on refusals.** It is not worse on any of the
three measures. `cache` is not worse on the two about questions with an answer, and falls 6.33
refusals short, with a margin of 1.

So with the section on days with no row, what the larger model still buys is refusing: it
refused the 60 questions with no answer in all three runs, and Haiku missed 5 to 8 a run. It
costs 13 times as much per question. The default model does not change on this measurement.

The runs: `cache` 51138721094, 51138767848, 51138830142; `sonnet-5-6` 51138881525,
51138941439, 51142207848. Files: `evals/results/2026-12-22_<variant>-new-default_<RUN_ID>.json`.
