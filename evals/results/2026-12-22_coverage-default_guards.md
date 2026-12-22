# The sixth entry's guards: zero-day against the coverage default, `test`

Written by `evalkit.means.compare` and `render`. "Baseline" is `zero-day`; "variant" is the
default with the section "Days with no row". The rule is in `docs/EVAL_PREREGISTRATION.md`.

- Baseline: `2026-10-20_zero-day_39407607316.json`, `2026-10-20_zero-day_39407618600.json`, `2026-10-20_zero-day_39407628909.json`
- Variant: `2026-12-22_coverage-default_51124729867.json`, `2026-12-22_coverage-default_51124764890.json`, `2026-12-22_coverage-default_51124803544.json`

| Measure | Baseline, per run | Mean | Variant, per run | Mean | Margin | Shortfall | Holds |
|---|---|---|---|---|---|---|---|
| Right, cases with an answer (of 110) | 109, 109, 108 | 108.67 | 110, 106, 110 | 108.67 | 1 | +0.00 | yes |
| Refused, cases with no answer (of 60) | 55, 54, 55 | 54.67 | 55, 54, 55 | 54.67 | 1 | +0.00 | yes |
| Refused, cases with an answer (of 110) | 0, 1, 0 | 0.33 | 0, 0, 0 | 0.00 | 1 | -0.33 | yes |
