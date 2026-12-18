from datetime import datetime, timezone
from decimal import Decimal

import pytest

from data.market_data import MarketBar
from ml.features import market_bar_features, market_bars_to_features


def make_bar(
    close: str,
    volume: int = 1000,
    high: str = "105",
) -> MarketBar:
    return MarketBar(
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        symbol="AAPL",
        open=Decimal(100),
        high=Decimal(high),
        low=Decimal(98),
        close=Decimal(close),
        volume=volume,
    )


def test_market_bar_features_calculates_expected_values() -> None:
    features = market_bar_features(make_bar("103"))

    assert features == pytest.approx([0.03, 0.07, 1000.0])


def test_market_bars_to_features_preserves_order() -> None:
    bars = [
        make_bar("103", volume=1000),
        make_bar("106", volume=1200, high="108"),
    ]

    features = market_bars_to_features(bars)

    assert features[0] == pytest.approx([0.03, 0.07, 1000.0])
    assert features[1] == pytest.approx([0.06, 0.10, 1200.0])