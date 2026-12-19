from decimal import Decimal
from pathlib import Path

import pytest

from data.loader import load_market_bars

FIXTURE_PATH = (
    Path(__file__).parents[1] / "data" / "fixtures" / "sample_ohlcv.csv"
)


def test_load_market_bars_from_csv() -> None:
    bars = load_market_bars(FIXTURE_PATH)

    assert len(bars) == 3
    assert bars[0].symbol == "AAPL"
    assert bars[0].open == Decimal(100)
    assert bars[0].timestamp.isoformat() == "2026-01-01T00:00:00+00:00"
    assert bars[-1].close == Decimal(105)


def test_loader_rejects_missing_required_columns(tmp_path: Path) -> None:
    csv_path = tmp_path / "missing_volume.csv"
    csv_path.write_text(
        "timestamp,symbol,open,high,low,close\n"
        "2026-01-01T00:00:00+00:00,AAPL,100,105,98,103\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="missing required columns"):
        load_market_bars(csv_path)


def test_loader_rejects_non_increasing_timestamps(tmp_path: Path) -> None:
    csv_path = tmp_path / "out_of_order.csv"
    csv_path.write_text(
        "timestamp,symbol,open,high,low,close,volume\n"
        "2026-01-02T00:00:00+00:00,AAPL,103,107,101,106,1200\n"
        "2026-01-01T00:00:00+00:00,AAPL,100,105,98,103,1000\n",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="timestamps must be strictly increasing",
    ):
        load_market_bars(csv_path)