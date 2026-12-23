# The real server, first load and first daily run: 2026-12-23

The server was set up on 2026-12-22 on a new machine: ClickHouse with the read-only user
mounted, and Airflow. Nothing was copied from the previous one. The swaps were fetched again
from the node, from the first block of the published data to the last block of 2026-12-21.
The published figures and the evaluations still use the data up to 2026-09-25
([2026-09-25](../2026-09-25/README.md), `evals/fixture/`).

## First load

| | |
|---|---|
| Blocks | 25,719,251 to 26,682,208 (2026-08-09 18:35:11 to 2026-12-21 23:59:59 UTC) |
| Swaps in `raw_swaps` | 3,470,179, the lines of the landing zone |
| Duplicate keys | 0 |
| Swaps up to block 26,050,796, the end of the published data | 1,240,618, the published count |
| dbt | 1 seed, 6 models and 29 tests pass, after the fix of #132: before it, one model needed more memory than the server has |

## First daily run

`univ3_daily` for 2026-12-22, all seven tasks green, finished at 08:05:38 UTC on 2026-12-23. It
started when the DAG was turned on that morning, not at 00:30 UTC.

| Pool | Swaps of the day |
|---|---|
| USDC/WETH 0.01% | 13,990 |
| USDC/WETH 0.05% | 6,907 |
| wstETH/USDC 0.05% | 119 |
| wstETH/USDC 0.3% | 105 |

`make reconcile` in that run ([real_server_reconciliation.md](real_server_reconciliation.md),
[real_server_reconciliation.csv](real_server_reconciliation.csv)): the internal comparison is exact, 0 differences. Against the
external source, 535 pool-days compared and 49 beyond both thresholds: 18 already flagged on
2026-09-25 and 31 new ones.

## The 31 new flagged pool-days

| | Pool-days |
|---|---|
| Inside 1% once displaced swaps are valued at the going price ([second hold-out](h2_second_hold_out.md)) | 22 |
| 2026-10-29, the four pools: the source priced USDC as low as 0.813 USD ([open hours](open_hours.md)) | 4 |
| The size of one round trip that the source seems not to count ([open hours](open_hours.md)) | 4 |
| USDC/WETH 0.05% on 2026-12-04, explained in part | 1 |

The first row is a test whose rule was [committed beforehand](../../H2_PREREGISTRATION_2.md), and
its result is mixed: three of the four conditions hold. The others are readings made after seeing
the days. The detail is in
[RECONCILIATION_FINDINGS.md](../../RECONCILIATION_FINDINGS.md#7-round-trips-inside-one-block-valued-differently--partly-explained).

## The read-only user

`agent_reader` is mounted there. `tests/test_agent_reader.py` against that server on
2026-12-23: `28 passed`, none skipped.

## What this does not show

One day is not the seven in a row that criterion 4 of `GOAL.md` asks for. The agent has not
been run against this server.
