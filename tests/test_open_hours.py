"""univ3_indexer.open_hours: which swaps are paired as a round trip. No server, no network."""

import json

from univ3_indexer import open_hours


def swap(block, usd, token0_in, sender="a", hour=0, adjusted=None):
    return {"block_number": block, "sender": sender, "usd": usd, "token0_in": token0_in,
            "hour": hour, "adjusted": usd if adjusted is None else adjusted}  # fmt: skip


def test_a_round_trip_is_one_sender_one_block_opposite_directions_and_near_amounts():
    first, back = swap(1, 1000.0, True), swap(1, 995.0, False)
    assert open_hours.round_trips([first, back]) == [(first, back)]
    for other in (swap(2, 995.0, False), swap(1, 995.0, False, sender="b"),
                  swap(1, 995.0, True), swap(1, 980.0, False)):  # fmt: skip
        assert open_hours.round_trips([first, other]) == []


def test_the_largest_comes_first_and_a_swap_is_in_one_pair_at_most():
    small, large = [swap(1, 10.0, True), swap(1, 10.0, False)], [
        swap(2, 500.0, True), swap(2, 500.0, False), swap(2, 500.0, False)]  # fmt: skip
    pairs = open_hours.round_trips(small + large)
    assert pairs == [(large[0], large[1]), (small[0], small[1])]


def test_an_hour_adds_both_valuations():
    swaps = [swap(1, 10.0, True, hour=3, adjusted=9.0), swap(2, 5.0, True, hour=3)]
    assert open_hours.by_hour(swaps) == {3: (15.0, 14.0)}


def test_candles_keep_only_the_hours_of_the_day_asked_for(tmp_path):
    day = 1793232000  # 2026-10-29 00:00 UTC
    rows = [[day + h * 3600, 1, 2, 0.5, 1.5, 100 + h] for h in (24, 20, 0, -1)]
    body = {"data": {"attributes": {"ohlcv_list": rows}}}
    pool = "0x" + "ab" * 20
    (tmp_path / f"{pool}.2026-10-29.hour.json").write_text(json.dumps(body))
    found = open_hours.candles(tmp_path, None, pool, "2026-10-29")
    assert found == {20: (0.5, 2.0, 1.5, 120.0), 0: (0.5, 2.0, 1.5, 100.0)}
