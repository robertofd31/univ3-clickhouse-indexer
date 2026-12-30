"""Are the UTC day just loaded and the day before it all there? The DAG's check before dbt.

    python -m univ3_indexer.day_check --date 2026-10-01

It reads, for that day and for the day before it, the swap count of each pool listed in
pools.yml and the time of the latest swap of all of them together, from the raw table, and
exits non-zero when either day looks cut short, naming it in the reason. The DAG's
`check_day` task runs it between `load_swaps` and `dbt_run`, so that a day that stopped
early is not modelled and reconciled as if it were whole — neither in its own run nor in the
next day's run, which rebuilds the marts from the whole raw table. The day before is not
judged when it is earlier than `FIRST_FULL_DAY` (2026-08-10, `START_DATE` in
`airflow/dags/univ3_daily.py`, because the data begins in the middle of 2026-08-09).

The data is historical, so each day is compared with itself and not with the clock: a
freshness check against now would fail on every run.

What it says for each judged day:

- **incomplete** when no listed pool has a swap that day;
- **incomplete** when the latest swap of the listed pools together is more than `MARGIN`
  before the day's end;
- **complete** otherwise. A listed pool with no swap that day is reported and never failed
  on: a pool-day with no row is a valid zero (DECISIONS.md 28).

`MARGIN` is one hour. On the quietest whole day of the committed marts
(evals/fixture/fct_pool_daily.tsv: 2026-08-16, 14,821 swaps in the listed pools) there is a
swap every 5.8 seconds on average, so a last hour with none would be some 600 average gaps
in a row. The longest gap between two swaps was not measured: it needs the raw table.

What it does not see: a day cut short less than `MARGIN` before its end, a hole in the
middle of a day, and a short day older than the day before. The landing zone's own check
(`landing.check_coverage`) and the loader's comparison with it are what cover block ranges;
this one only looks at the clock of the day and the day before it.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from univ3_indexer import clickhouse as ch
from univ3_indexer import config
from univ3_indexer.pools import load_pools

MARGIN = dt.timedelta(hours=1)

# The first full UTC day of the data (the data begins in the middle of 2026-08-09). Must
# match START_DATE in airflow/dags/univ3_daily.py; Airflow runs in its own Python without
# this package (airflow/Dockerfile), so each file holds the date and tests/test_day_check.py
# holds them equal.
FIRST_FULL_DAY = dt.date(2026, 8, 10)

# Neither alias is a column of the table: an alias that shadows a column is substituted
# inside the other aggregate (DECISIONS.md, "Agent corrections", 2026-09-19).
DAY_SQL = """
SELECT pool_address, count() AS swaps, toUnixTimestamp(max(block_timestamp)) AS latest_unix
FROM {table}
WHERE toDate(block_timestamp) = %(day)s
GROUP BY pool_address
"""


@dataclass(frozen=True)
class Verdict:
    complete: bool
    reason: str
    # Listed pools with no swap that day, in the order they were given. Reported, not failed on.
    without_swaps: tuple[str, ...]


def days_to_check(day: dt.date, first_full_day: dt.date = FIRST_FULL_DAY) -> tuple[dt.date, ...]:
    """The UTC days `--date day` judges, in chronological order.

    Judges the day before `day` as well, unless that day is earlier than `first_full_day`
    (the partial first day of the data, or anything before it).
    """
    previous = day - dt.timedelta(days=1)
    if previous < first_full_day:
        return (day,)
    return (previous, day)


def verdict(
    day: dt.date,
    swaps: Mapping[str, int],
    latest: dt.datetime | None,
    margin: dt.timedelta = MARGIN,
) -> Verdict:
    """Judge one UTC day from its counts. Reads nothing.

    `swaps` has one entry per listed pool, 0 for a pool with no swap that day. `latest` is
    the time of the latest swap of those pools on that day, in UTC, or None when there is
    none. A `latest` outside the day, or missing when there are swaps, is a mistake of the
    caller and raises ValueError.
    """
    end = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(), dt.UTC)
    without = tuple(pool for pool, count in swaps.items() if count == 0)
    total = sum(swaps.values())
    if total == 0:
        return Verdict(False, f"no swap of any of the {len(swaps)} listed pools on {day}", without)
    if latest is None or not end - dt.timedelta(days=1) <= latest < end:
        raise ValueError(f"{total} swaps on {day}, and a latest swap at {latest}")
    if end - latest > margin:
        return Verdict(
            False,
            f"the latest swap of {day} is at {latest:%H:%M:%S} UTC, "
            f"more than {margin} before the day's end",
            without,
        )
    with_swaps = len(swaps) - len(without)
    return Verdict(
        True,
        f"{total} swaps on {day} in {with_swaps} of {len(swaps)} listed pools, "
        f"the latest at {latest:%H:%M:%S} UTC",
        without,
    )


def read(
    client, database: str, day: dt.date, pools: Sequence[str]
) -> tuple[dict[str, int], dt.datetime | None]:
    """The day's count per listed pool and the latest swap of the listed pools, from raw_swaps.

    `pools` are addresses as the table stores them, lower-case. A pool the table has and the
    list does not is left out of both.
    """
    rows = client.query(
        DAY_SQL.format(table=ch.qualified(database)), parameters={"day": day.isoformat()}
    ).result_rows
    listed = set(pools)
    found = {pool: (int(count), int(unix)) for pool, count, unix in rows if pool in listed}
    swaps = {pool: found.get(pool, (0, 0))[0] for pool in pools}
    latest = max((unix for _count, unix in found.values()), default=None)
    return swaps, None if latest is None else dt.datetime.fromtimestamp(latest, dt.UTC)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m univ3_indexer.day_check", description=__doc__.split("\n")[0]
    )
    parser.add_argument("--date", type=dt.date.fromisoformat, required=True, help="a UTC day")
    parser.add_argument("--database", help="default: CLICKHOUSE_DB")
    args = parser.parse_args(argv)
    database = args.database or config.load_clickhouse_config().database
    labels = {pool.key: pool.label for pool in load_pools()}
    client = ch.connect(database=database)
    all_complete = True
    for day in days_to_check(args.date):
        swaps, latest = read(client, database, day, list(labels))
        result = verdict(day, swaps, latest)
        for pool, count in swaps.items():
            print(f"{day}  {pool}  {labels[pool]:20} swaps={count}")
        for pool in result.without_swaps:
            print(f"no swap on {day}: {labels[pool]} ({pool}). Reported, not a failure")
        print(("complete: " if result.complete else "INCOMPLETE: ") + result.reason)
        all_complete = all_complete and result.complete
    return 0 if all_complete else 1


if __name__ == "__main__":
    sys.exit(main())
