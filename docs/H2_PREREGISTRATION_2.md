# H2, a second hold-out: what will be tested, written before it is computed

Written on 2026-12-23 and committed before any adjusted figure for these days was computed. The
first protocol is [H2_PREREGISTRATION.md](H2_PREREGISTRATION.md), and its hold-out had only ten
beyond-1% pool-days. The real server now has three more months, from another part of the market.

The hypothesis is that of
[finding 7](RECONCILIATION_FINDINGS.md#7-round-trips-inside-one-block-valued-differently--partly-explained):
the external source values swaps executed away from the going price at a going price.

## What had been seen before writing this

The unadjusted comparison: which of these pool-days differ from the source, by how much and in
which direction (`docs/evidence/2026-12-23/real_server_reconciliation.md`). Not seen: how many
of their swaps are displaced, or any difference after an adjustment. The evidence report of
that run holds such figures; it was on the server and had not been opened.

## What is frozen

Everything the first protocol froze: the 21-swap reference, the 100 ticks, 1% and 1,000 USD,
the compared days, the SQL and the seeds 1 to 20. New:

| Thing | Value | Where |
|---|---|---|
| Second hold-out | 2026-09-25 to 2026-12-22, 4 pools, the days `make reconcile` compares | `h2_check.SECOND_HOLD_OUT` |
| Primary adjustment | displaced swaps only | the SQL |
| Placebo | on the second hold-out itself, not in sample | `h2_check.render_second` |

2026-09-24 and earlier are left out: their adjusted figures were already published.

## The rule, decided now

Of the pool-days beyond 1%, with the primary adjustment:

| | Holds when |
|---|---|
| A. Share fixed (in sample 16 of 24, first hold-out 6 of 10) | at least 1 in 2 |
| B. Share of the days inside 1% that it breaks (6 of 96, 2 of 29) | at most 1 in 10 |
| C. Pearson's r, daily difference against adjustment (+0.73, +0.06) | at least +0.40 |
| D. Placebo: median number of days fixed over 20 seeds | at most a quarter of what the primary fixes |

- **Supported** if the four hold.
- **Weakened** if A is below 1 in 3, or D fails.
- **Mixed** otherwise, and the report says which failed.

Two more things are reported without a rule: the same figures per pool, and the days beyond
both thresholds that the adjustment does not fix. USDC/WETH 0.05% is expected to stay unfixed,
because its open days in the first runs had almost no displaced swaps.

## What cannot be fixed by this

The source still publishes no methodology, so finding 7 stays at PARTLY EXPLAINED at best.
