from datetime import datetime, timezone
from decimal import Decimal

import pytest

from data.market_data import MarketBar
from ml.dataset import build_price_direction_dataset


def make_bar(
    day: int,
    close: str,
    volume: int = 1000,
    high: str = "105",
) -> MarketBar:
    return MarketBar(
        timestamp=datetime(
            2026,
            1,
            day,
            tzinfo=timezone.utc,
        ),
        symbol="AAPL",
        open=Decimal(100),
        high=Decimal(high),
        low=Decimal(98),
        close=Decimal(close),
        volume=volume,
    )


def test_build_dataset_uses_next_bar_direction() -> None:
    bars = [
        make_bar(1, "103"),
        make_bar(2, "106", volume=1200, high="108"),
        make_bar(3, "105", volume=900),
    ]

    features, targets = build_price_direction_dataset(bars)

    assert len(features) == 2
    assert targets == [1, 0]

    assert features[0] == pytest.approx([0.03, 0.07, 1000.0])
    assert features[1] == pytest.approx([0.06, 0.10, 1200.0])


def test_build_dataset_requires_two_bars() -> None:
    with pytest.raises(ValueError, match="at least two"):
        build_price_direction_dataset([make_bar(1, "103")])