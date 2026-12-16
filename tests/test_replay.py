from datetime import datetime, timezone
from decimal import Decimal

from data.market_data import MarketBar
from data.replay import market_bar_to_event, market_bars_to_events


def make_bar(timestamp: datetime, close: str) -> MarketBar:
    return MarketBar(
        timestamp=timestamp,
        symbol="AAPL",
        open=Decimal(100),
        high=Decimal(110),
        low=Decimal(98),
        close=Decimal(close),
        volume=1000,
    )


def test_market_bar_to_event_uses_close_as_price_proxy() -> None:
    bar = make_bar(
        datetime(2026, 1, 1, tzinfo=timezone.utc),
        "103",
    )

    event = market_bar_to_event(bar)

    assert event.symbol == "AAPL"
    assert event.ask == Decimal(103)
    assert event.last_price == Decimal(103)
    assert event.bid is None


def test_market_bars_to_events_preserves_order() -> None:
    first = make_bar(
        datetime(2026, 1, 1, tzinfo=timezone.utc),
        "103",
    )
    second = make_bar(
        datetime(2026, 1, 2, tzinfo=timezone.utc),
        "110",
    )

    events = list(market_bars_to_events([first, second]))

    assert [event.timestamp for event in events] == [
        first.timestamp,
        second.timestamp,
    ]
    assert [event.ask for event in events] == [
        Decimal(103),
        Decimal(110),
    ]