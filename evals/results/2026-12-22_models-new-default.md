# Haiku 5.5 and Sonnet 5.6 under the new default prompt, golden v2, `test`

The second measurement of `docs/EVAL_MODELS.md`. The counts come from `evalkit.means`, the tables
from `evalkit.means.render`: "variant" is X and "baseline" is Y in "X not worse than Y".

| Variant | Runs | Right, of 110 | Refused with no answer, of 60 | Refused with an answer, of 110 | USD per question | USD per right answer | Seconds per question | Right by majority, of 170 |
|---|---|---|---|---|---|---|---|---|
| `cache` | 3 | 110, 107, 109 | 55, 52, 54 | 0, 0, 0 | 0.00119 | 0.00124 | 5.15 | 163 |
| `sonnet-5-6` | 3 | 109, 109, 109 | 60, 60, 60 | 1, 1, 1 | 0.01591 | 0.01600 | 5.21 | 169 |

By majority, 7 cases are right only with `sonnet-5-6` and 1 only with `cache`.

## Is `sonnet-5-6` not worse than `cache`?

| Measure | Baseline, per run | Mean | Variant, per run | Mean | Margin | Shortfall | Holds |
|---|---|---|---|---|---|---|---|
| Right, cases with an answer (of 110) | 110, 107, 109 | 108.67 | 109, 109, 109 | 109.00 | 3 | -0.33 | yes |
| Refused, cases with no answer (of 60) | 55, 52, 54 | 53.67 | 60, 60, 60 | 60.00 | 3 | -6.33 | yes |
| Refused, cases with an answer (of 110) | 0, 0, 0 | 0.00 | 1, 1, 1 | 1.00 | 1 | +1.00 | yes |

## Is `cache` not worse than `sonnet-5-6`?

| Measure | Baseline, per run | Mean | Variant, per run | Mean | Margin | Shortfall | Holds |
|---|---|---|---|---|---|---|---|
| Right, cases with an answer (of 110) | 109, 109, 109 | 109.00 | 110, 107, 109 | 108.67 | 1 | +0.33 | yes |
| Refused, cases with no answer (of 60) | 60, 60, 60 | 60.00 | 55, 52, 54 | 53.67 | 1 | +6.33 | **no** |
| Refused, cases with an answer (of 110) | 1, 1, 1 | 1.00 | 0, 0, 0 | 0.00 | 1 | -1.00 | yes |
