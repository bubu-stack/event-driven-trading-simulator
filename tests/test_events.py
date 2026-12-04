from datetime import datetime, timezone
from decimal import Decimal

from backtest.events import MarketEvent


def test_market_event_mid_price() -> None:
    event = MarketEvent(
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        symbol="AAPL",
        bid=Decimal(99),
        ask=Decimal(101),
    )

    assert event.mid_price == Decimal(100)