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
