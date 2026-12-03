from datetime import datetime, timezone
from decimal import Decimal

from backtest.events import MarketEvent
from exchange.order import OrderType, Side
from strategies.buy_and_hold import BuyAndHoldStrategy


def make_event(
    symbol: str = "AAPL",
    ask: Decimal | None = Decimal(101),
) -> MarketEvent:
    return MarketEvent(
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        symbol=symbol,
        bid=Decimal(99),
        ask=ask,
    )


def test_buy_and_hold_submits_one_order() -> None:
    strategy = BuyAndHoldStrategy(symbol="AAPL", quantity=10)

    orders = strategy.on_market_event(make_event())

    assert len(orders) == 1
    assert orders[0].symbol == "AAPL"
    assert orders[0].side == Side.BUY
    assert orders[0].order_type == OrderType.LIMIT
    assert orders[0].quantity == 10
    assert orders[0].price == Decimal(101)


def test_buy_and_hold_only_submits_once() -> None:
    strategy = BuyAndHoldStrategy(symbol="AAPL", quantity=10)

    first_orders = strategy.on_market_event(make_event())
    second_orders = strategy.on_market_event(make_event())

    assert len(first_orders) == 1
    assert second_orders == []


def test_buy_and_hold_waits_for_matching_symbol_and_ask() -> None:
    strategy = BuyAndHoldStrategy(symbol="AAPL", quantity=10)

    assert strategy.on_market_event(make_event(symbol="MSFT")) == []
    assert strategy.on_market_event(make_event(ask=None)) == []
    assert len(strategy.on_market_event(make_event())) == 1