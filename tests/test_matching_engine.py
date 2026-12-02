from datetime import datetime, timezone
from decimal import Decimal

import pytest

from exchange.matching_engine import MatchingEngine, Trade
from exchange.order import Order, OrderStatus, OrderType, Side
from exchange.order_book import LimitOrderBook


def test_create_valid_trade() -> None:
    trade = Trade(
        trade_id="TRD-001",
        symbol=" aapl ",
        buy_order_id="BUY-001",
        sell_order_id="SELL-001",
        quantity=25,
        price=Decimal("225.50"),
    )

    assert trade.trade_id == "TRD-001"
    assert trade.symbol == "AAPL"
    assert trade.buy_order_id == "BUY-001"
    assert trade.sell_order_id == "SELL-001"
    assert trade.quantity == 25
    assert trade.price == Decimal("225.50")
    assert trade.timestamp.tzinfo is not None


@pytest.mark.parametrize("quantity", [0, -1])
def test_reject_non_positive_trade_quantity(quantity: int) -> None:
    with pytest.raises(
        ValueError,
        match="Trade quantity must be greater than zero.",
    ):
        Trade(
            trade_id="TRD-002",
            symbol="AAPL",
            buy_order_id="BUY-001",
            sell_order_id="SELL-001",
            quantity=quantity,
            price=Decimal("225.50"),
        )


def test_reject_non_positive_trade_price() -> None:
    with pytest.raises(
        ValueError,
        match="Trade price must be greater than zero.",
    ):
        Trade(
            trade_id="TRD-003",
            symbol="AAPL",
            buy_order_id="BUY-001",
            sell_order_id="SELL-001",
            quantity=25,
            price=Decimal(0),
        )


def test_reject_naive_trade_timestamp() -> None:
    with pytest.raises(
        ValueError,
        match="Trade timestamp must be timezone-aware.",
    ):
        Trade(
            trade_id="TRD-004",
            symbol="AAPL",
            buy_order_id="BUY-001",
            sell_order_id="SELL-001",
            quantity=25,
            price=Decimal("225.50"),
            timestamp=datetime(
                2026,
                1,
                1,
                tzinfo=timezone.utc,
            ).replace(tzinfo=None),
        )


def test_trade_is_immutable() -> None:
    trade = Trade(
        trade_id="TRD-005",
        symbol="AAPL",
        buy_order_id="BUY-001",
        sell_order_id="SELL-001",
        quantity=25,
        price=Decimal("225.50"),
    )

    with pytest.raises(AttributeError):
        trade.quantity = 30  # type: ignore[misc]

def test_buy_order_matches_resting_sell_at_ask_price() -> None:
    book = LimitOrderBook(symbol="AAPL")
    engine = MatchingEngine(book)

    resting_sell = Order(
        order_id="SELL-001",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.00"),
    )

    incoming_buy = Order(
        order_id="BUY-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=40,
        price=Decimal("226.00"),
    )

    book.add_order(resting_sell)

    trades = engine.process_order(incoming_buy)

    assert len(trades) == 1
    assert trades[0].price == Decimal("225.00")
    assert trades[0].quantity == 40
    assert trades[0].buy_order_id == "BUY-001"
    assert trades[0].sell_order_id == "SELL-001"

    assert incoming_buy.status is OrderStatus.FILLED
    assert resting_sell.status is OrderStatus.PARTIALLY_FILLED
    assert resting_sell.remaining_quantity == 60

    assert book.order_count == 1

def test_non_crossing_buy_order_rests_in_book() -> None:
    book = LimitOrderBook(symbol="AAPL")
    engine = MatchingEngine(book)

    sell_order = Order(
        order_id="SELL-001",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.00"),
    )

    buy_order = Order(
        order_id="BUY-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=40,
        price=Decimal("224.00"),
    )

    book.add_order(sell_order)

    trades = engine.process_order(buy_order)

    assert trades == ()
    assert buy_order.status is OrderStatus.NEW
    assert book.order_count == 2
    assert book.best_bid is not None
    assert book.best_bid.price == Decimal("224.00")

def test_buy_order_consumes_multiple_ask_levels() -> None:
    book = LimitOrderBook(symbol="AAPL")
    engine = MatchingEngine(book)

    first_sell = Order(
        order_id="SELL-001",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.00"),
    )

    second_sell = Order(
        order_id="SELL-002",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=50,
        price=Decimal("227.00"),
    )

    buy_order = Order(
        order_id="BUY-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=150,
        price=Decimal("230.00"),
    )

    book.add_order(first_sell)
    book.add_order(second_sell)

    trades = engine.process_order(buy_order)

    assert [trade.price for trade in trades] == [
        Decimal("225.00"),
        Decimal("227.00"),
    ]
    assert [trade.quantity for trade in trades] == [100, 50]
    assert buy_order.status is OrderStatus.FILLED
    assert book.order_count == 0

def test_same_price_orders_are_consumed_fifo() -> None:
    book = LimitOrderBook(symbol="AAPL")
    engine = MatchingEngine(book)

    first_sell = Order(
        order_id="SELL-001",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=40,
        price=Decimal("225.00"),
    )

    second_sell = Order(
        order_id="SELL-002",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=40,
        price=Decimal("225.00"),
    )

    buy_order = Order(
        order_id="BUY-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=50,
        price=Decimal("225.00"),
    )

    book.add_order(first_sell)
    book.add_order(second_sell)

    trades = engine.process_order(buy_order)

    assert len(trades) == 2
    assert trades[0].sell_order_id == "SELL-001"
    assert trades[1].sell_order_id == "SELL-002"
    assert first_sell.status is OrderStatus.FILLED
    assert second_sell.status is OrderStatus.PARTIALLY_FILLED
    assert second_sell.remaining_quantity == 30