"""Source freshness configuration in dbt/models/staging/sources.yml, without a server.

Checks that `raw_swaps` declares `loaded_at_field` and a `freshness` block with both
`warn_after` and `error_after` (under `config:`, as dbt-core 1.10+ expects), and that
the README documents how to run it by hand.
"""

from __future__ import annotations

import copy
import re

import yaml

from univ3_indexer.config import REPO_ROOT

SOURCES_YML = REPO_ROOT / "dbt" / "models" / "staging" / "sources.yml"
RAW_SWAPS_DDL = REPO_ROOT / "sql" / "001_raw_swaps.sql"
README = REPO_ROOT / "README.md"

PERIOD_HOURS = {"minute": 1 / 60, "hour": 1, "day": 24}


def _find_table(document: dict, source_name: str, table_name: str) -> dict | None:
    for source in document.get("sources") or []:
        if source.get("name") == source_name:
            for table in source.get("tables") or []:
                if table.get("name") == table_name:
                    return table
    return None


def _threshold_hours(spec: object, label: str, errors: list[str]) -> float | None:
    if not isinstance(spec, dict):
        errors.append(f"freshness.{label} is missing")
        return None
    count = spec.get("count")
    period = spec.get("period")
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        errors.append(f"freshness.{label}.count must be a positive integer")
        return None
    if period not in PERIOD_HOURS:
        errors.append(f"freshness.{label}.period must be one of {sorted(PERIOD_HOURS)}")
        return None
    return count * PERIOD_HOURS[period]


def raw_swaps_freshness_errors(document: dict) -> list[str]:
    """Return every problem with `raw_swaps`'s freshness declaration, or [] when valid."""
    table = _find_table(document, "raw", "raw_swaps")
    if table is None:
        return ["source raw.raw_swaps is missing"]

    config = table.get("config")
    if not isinstance(config, dict):
        return ["raw_swaps has no config block for loaded_at_field and freshness"]

    errors: list[str] = []
    if config.get("loaded_at_field") != "block_timestamp":
        errors.append("raw_swaps.config.loaded_at_field must be 'block_timestamp'")

    freshness = config.get("freshness")
    if not isinstance(freshness, dict):
        errors.append("raw_swaps.config.freshness is missing")
        return errors

    warn_h = _threshold_hours(freshness.get("warn_after"), "warn_after", errors)
    error_h = _threshold_hours(freshness.get("error_after"), "error_after", errors)
    if warn_h is not None and error_h is not None and error_h <= warn_h:
        errors.append("freshness.error_after must be greater than freshness.warn_after")
    return errors


def test_raw_swaps_declares_loaded_at_field_and_freshness_thresholds():
    doc = yaml.safe_load(SOURCES_YML.read_text())
    assert raw_swaps_freshness_errors(doc) == []

    table = _find_table(doc, "raw", "raw_swaps")
    assert table is not None
    config = table["config"]
    assert config["loaded_at_field"] == "block_timestamp"
    warn = config["freshness"]["warn_after"]
    error = config["freshness"]["error_after"]
    # The daily DAG runs once per UTC day at 00:30 UTC, so a healthy table is naturally
    # over 24 hours old right before the next day finishes loading.
    assert warn["period"] == "hour" and warn["count"] > 24
    assert error["period"] == "hour" and error["count"] > warn["count"]


def test_loaded_at_field_is_a_column_of_raw_swaps():
    doc = yaml.safe_load(SOURCES_YML.read_text())
    field = _find_table(doc, "raw", "raw_swaps")["config"]["loaded_at_field"]
    ddl = RAW_SWAPS_DDL.read_text()
    assert re.search(rf"^\s+{re.escape(field)}\s+DateTime\('UTC'\)", ddl, re.MULTILINE)


def test_optional_nansen_source_has_no_freshness_check():
    doc = yaml.safe_load(SOURCES_YML.read_text())
    nansen = _find_table(doc, "raw", "nansen_smart_money_daily")
    assert nansen is not None
    assert "freshness" not in nansen
    assert "freshness" not in (nansen.get("config") or {})


def test_missing_loaded_at_field_or_freshness_is_caught():
    base = yaml.safe_load(SOURCES_YML.read_text())

    no_field = copy.deepcopy(base)
    del _find_table(no_field, "raw", "raw_swaps")["config"]["loaded_at_field"]
    assert raw_swaps_freshness_errors(no_field) == [
        "raw_swaps.config.loaded_at_field must be 'block_timestamp'"
    ]

    no_freshness = copy.deepcopy(base)
    del _find_table(no_freshness, "raw", "raw_swaps")["config"]["freshness"]
    assert raw_swaps_freshness_errors(no_freshness) == ["raw_swaps.config.freshness is missing"]

    no_warn = copy.deepcopy(base)
    del _find_table(no_warn, "raw", "raw_swaps")["config"]["freshness"]["warn_after"]
    assert raw_swaps_freshness_errors(no_warn) == ["freshness.warn_after is missing"]

    no_error = copy.deepcopy(base)
    del _find_table(no_error, "raw", "raw_swaps")["config"]["freshness"]["error_after"]
    assert raw_swaps_freshness_errors(no_error) == ["freshness.error_after is missing"]

    inverted = copy.deepcopy(base)
    _find_table(inverted, "raw", "raw_swaps")["config"]["freshness"]["error_after"] = {
        "count": 26,
        "period": "hour",
    }
    assert raw_swaps_freshness_errors(inverted) == [
        "freshness.error_after must be greater than freshness.warn_after"
    ]

    no_config = copy.deepcopy(base)
    del _find_table(no_config, "raw", "raw_swaps")["config"]
    assert raw_swaps_freshness_errors(no_config) == [
        "raw_swaps has no config block for loaded_at_field and freshness"
    ]


def test_readme_how_to_run_it_gives_the_freshness_command_and_explains_the_error():
    text = README.read_text()
    how_to_run = text.split("## How to run it\n", 1)[1].split("\n## ", 1)[0]
    assert (
        "PYTHONPATH=src uv run --group dbt python scripts/run_dbt.py source freshness" in how_to_run
    )
    assert "reports an error" in how_to_run
    assert "2026-09-25" in how_to_run
