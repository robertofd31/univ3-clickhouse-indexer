"""Inside the pool-days that the revaluation of finding 7 leaves open, hour by hour.

    PYTHONPATH=src uv run python -m univ3_indexer.open_hours   -> reports/open_hours.md

Written after seeing which days stayed open, in docs/evidence/2026-12-23/h2_second_hold_out.md
and in September, so this looks for causes and tests nothing. Two things are measured, with
the same rule for every day:

- the source's hour divided by ours, next to the source's own price of USDC in that hour (the
  candle of USDC/WETH 0.01%, whose base token is USDC);
- in the hour with the largest difference, the largest same-block round trip: two swaps of one
  sender in one block, in opposite directions, with stablecoin legs within 1%. Always the
  largest, whatever it explains. What is left of the difference without it is printed.

The candles come from the external source, one request per pool-day, to the pools of pools.yml.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from univ3_indexer import clickhouse as ch
from univ3_indexer import config, external, reconcile
from univ3_indexer.pools import load_pools

DAYS = (
    ("2026-10-29", "wstETH/USDC 0.3%"),
    ("2026-10-29", "wstETH/USDC 0.05%"),
    ("2026-10-29", "USDC/WETH 0.05%"),
    ("2026-10-29", "USDC/WETH 0.01%"),
    ("2026-12-04", "USDC/WETH 0.05%"),
    ("2026-12-04", "USDC/WETH 0.01%"),  # inside 1%: the sibling of the open one
    ("2026-11-25", "USDC/WETH 0.01%"),
    ("2026-12-10", "USDC/WETH 0.01%"),
    ("2026-12-18", "USDC/WETH 0.01%"),
    ("2026-12-19", "USDC/WETH 0.01%"),
    # Open since September: "What is still open" in docs/RECONCILIATION_FINDINGS.md.
    ("2026-08-11", "USDC/WETH 0.01%"),
    ("2026-08-17", "wstETH/USDC 0.05%"),
    ("2026-08-19", "USDC/WETH 0.05%"),
    ("2026-08-20", "USDC/WETH 0.05%"),
    ("2026-08-27", "USDC/WETH 0.05%"),
    ("2026-08-29", "USDC/WETH 0.05%"),
    ("2026-09-03", "USDC/WETH 0.01%"),
    ("2026-09-11", "USDC/WETH 0.01%"),
)
USDC_PRICE_POOL = "USDC/WETH 0.01%"
PRICE_DAYS = ("2026-10-29", "2026-12-04")
REPORT = reconcile.REPORTS / "open_hours.md"


def candles(raw: Path, gecko: external.GeckoTerminalClient, pool: str, day: str) -> dict:
    """{hour: (low, high, close, volume)} of one UTC day. A file already fetched is reused."""
    path = raw / f"{pool}.{day}.hour.json"
    start = datetime.datetime.fromisoformat(day).replace(tzinfo=datetime.UTC)
    if not path.exists():
        before = int((start + datetime.timedelta(days=1)).timestamp())
        body = gecko.ohlcv_raw(pool, "hour", 30, before_timestamp=before)
        raw.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    body = path.read_text(encoding="utf-8")
    external.parse_hourly(pool, body)  # refuses what cannot be trusted
    first = int(start.timestamp())
    return {
        (int(c[0]) - first) // 3600: (float(c[3]), float(c[2]), float(c[4]), float(c[5]))
        for c in json.loads(body)["data"]["attributes"]["ohlcv_list"]
        if first <= int(c[0]) < first + 86400
    }


def round_trips(swaps: list[dict]) -> list[tuple[dict, dict]]:
    """Pairs of one sender in one block, opposite directions, stablecoin legs within 1%,
    largest first. A swap is in one pair at most."""
    by_key: dict[tuple, list[dict]] = {}
    pairs = []
    for swap in swaps:
        open_ = by_key.setdefault((swap["block_number"], swap["sender"]), [])
        for other in open_:
            near = abs(swap["usd"] - other["usd"]) <= 0.01 * max(swap["usd"], other["usd"])
            if near and swap["token0_in"] != other["token0_in"]:
                pairs.append((other, swap))
                open_.remove(other)
                break
        else:
            open_.append(swap)
    return sorted(pairs, key=lambda p: -(p[0]["usd"] + p[1]["usd"]))


def by_hour(swaps: list[dict]) -> dict[int, tuple[float, float]]:
    out: dict[int, tuple[float, float]] = {}
    for s in swaps:
        usd, adjusted = out.get(s["hour"], (0.0, 0.0))
        out[s["hour"]] = (usd + s["usd"], adjusted + s["adjusted"])
    return out


def render(client, database: str, raw: Path, gecko: external.GeckoTerminalClient) -> str:
    pools = load_pools()
    key = {p.label: str(p.key) for p in pools}
    leg = reconcile.stable_leg_parameters(pools, reconcile.stablecoin_symbols())
    data = {}
    for day, label in DAYS:
        n = [str(p) for p in leg["stable_pools"]].index(key[label])
        parameters = {
            "pool": key[label],
            "day": day,
            "ticks": reconcile.DISPLACEMENT_TICKS,
            "stable_is_0": leg["stable_is_token0"][n],
            "stable_dec": leg["stable_decimals"][n],
        }
        swaps = reconcile._rows(client, database, "19_evidence_open_hours.sql", parameters)
        data[(day, label)] = (swaps, by_hour(swaps), candles(raw, gecko, key[label], day))
    out = [
        "# The open pool-days, hour by hour",
        "",
        "Exploratory: written after seeing which days stayed open. Ours = displaced swaps valued "
        "at the reference price, USDC at 1 USD. A whole day is the sum of the source's hourly "
        "candles, which can differ in the second decimal from its daily one.",
        "",
        "## 1. The source's hour divided by ours, and the source's price of USDC",
        "",
    ]
    for day in PRICE_DAYS:
        labels = [label for d, label in DAYS if d == day]
        out += [
            f"### {day}",
            "",
            f"| Hour UTC | USDC low | USDC high | USDC close | {' | '.join(labels)} |",
            "|---" * (4 + len(labels)) + "|",
        ]
        price = data[(day, USDC_PRICE_POOL)][2]
        for hour in range(17, 24):
            cells = []
            for label in labels:
                _, ours, theirs = data[(day, label)]
                adjusted, volume = ours.get(hour, (0, 0))[1], theirs.get(hour, (0, 0, 0, 0))[3]
                if adjusted < reconcile.DEFAULT_ABS_THRESHOLD:
                    cells.append("under 1,000 USD")
                else:
                    cells.append(f"{volume / adjusted:.3f} of {adjusted:,.0f}")
            low, high, close, _ = price[hour]
            out.append(f"| {hour} | {low:.3f} | {high:.3f} | {close:.3f} | {' | '.join(cells)} |")
        out.append("")
    out += [
        "## 2. The largest round trip of the hour that differs most",
        "",
        "| pool | date | hour | ours | source | difference "
        "| largest round trip, both legs, as ours | what is left without it "
        "| whole day, ours over the source | whole day without it |",
        "|" + "---|" * 10,
    ]
    for day, label in DAYS:
        if day in PRICE_DAYS:
            continue
        swaps, ours, theirs = data[(day, label)]
        gap = {h: ours.get(h, (0, 0))[1] - c[3] for h, c in theirs.items()}
        hour = max(gap, key=lambda h: abs(gap[h]))
        pairs = round_trips([s for s in swaps if s["hour"] == hour])
        largest = sum(s["adjusted"] for s in pairs[0]) if pairs else 0.0
        total, source = sum(a for _, a in ours.values()), sum(c[3] for c in theirs.values())
        cells = [
            label,
            day,
            str(hour),
            f"{ours[hour][1]:,.0f}",
            f"{theirs[hour][3]:,.0f}",
            f"{gap[hour]:+,.0f}",
            f"{largest:,.0f}",
            f"{gap[hour] - largest:+,.0f}",
            f"{total / source - 1:+.2%}",
            f"{(total - largest) / source - 1:+.2%}",
        ]
        out.append(f"| {' | '.join(cells)} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m univ3_indexer.open_hours")
    parser.add_argument("--out", type=Path, default=REPORT)
    parser.add_argument("--raw", type=Path, help="where the candles are kept (default: data dir)")
    args = parser.parse_args(argv)
    raw = args.raw or config.data_dir() / "external" / "open_hours"
    database = config.load_clickhouse_config().database
    gecko = external.GeckoTerminalClient()
    text = render(ch.connect(database=database), database, raw, gecko)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
