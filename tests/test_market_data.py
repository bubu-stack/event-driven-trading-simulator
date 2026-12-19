from datetime import datetime, timezone
from decimal import Decimal

import pytest

from data.market_data import MarketBar


def test_market_bar_accepts_valid_values() -> None:
    bar = MarketBar(
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        symbol="AAPL",
        open=Decimal(100),
        high=Decimal(105),
        low=Decimal(98),
        close=Decimal(103),
        volume=1000,
    )

    assert bar.symbol == "AAPL"
    assert bar.close == Decimal(103)


def test_market_bar_rejects_naive_timestamp() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        MarketBar(
            timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc).replace(
                tzinfo=None
            ),
            symbol="AAPL",
            open=Decimal(100),
            high=Decimal(105),
            low=Decimal(98),
            close=Decimal(103),
            volume=1000,
        )


def test_market_bar_rejects_invalid_price_range() -> None:
    with pytest.raises(ValueError, match="low must not exceed high"):
        MarketBar(
            timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
            symbol="AAPL",
            open=Decimal(100),
            high=Decimal(95),
            low=Decimal(98),
            close=Decimal(100),
            volume=1000,
        )


def test_market_bar_rejects_negative_volume() -> None:
    with pytest.raises(ValueError, match="volume"):
        MarketBar(
            timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
            symbol="AAPL",
            open=Decimal(100),
            high=Decimal(105),
            low=Decimal(98),
            close=Decimal(103),
            volume=-1,
        )