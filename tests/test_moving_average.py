from datetime import datetime, timezone
from decimal import Decimal

from backtest.events import MarketEvent
from exchange.order import Side
from strategies.moving_average import MovingAverageStrategy


def make_event(day: int, price: str) -> MarketEvent:
    return MarketEvent(
        timestamp=datetime(2026, 1, day, tzinfo=timezone.utc),
        symbol="AAPL",
        last_price=Decimal(price),
    )


def test_moving_average_strategy_generates_buy_then_sell() -> None:
    strategy = MovingAverageStrategy(
        symbol="AAPL",
        quantity=10,
        short_window=2,
        long_window=3,
    )

    orders = []

    for day, price in enumerate(("1", "2", "3", "1", "2"), start=1):
        orders.extend(
            strategy.on_market_event(make_event(day, price)),
        )

    assert [order.side for order in orders] == [
        Side.BUY,
        Side.SELL,
    ]
    assert [order.price for order in orders] == [
        Decimal(3),
        Decimal(2),
    ]