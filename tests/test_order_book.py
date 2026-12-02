from decimal import Decimal

import pytest

from exchange.order import Order, OrderStatus, OrderType, Side
from exchange.order_book import (
    DepthLevel,
    LimitOrderBook,
    PriceLevel,
)


def create_limit_order(
    order_id: str,
    quantity: int,
    price: str = "225.50",
    side: Side = Side.BUY,
    symbol: str = "AAPL",
) -> Order:
    return Order(
        order_id=order_id,
        symbol=symbol,
        side=side,
        order_type=OrderType.LIMIT,
        quantity=quantity,
        price=Decimal(price),
    )


def test_create_empty_price_level() -> None:
    level = PriceLevel(price=Decimal("225.50"))

    assert level.price == Decimal("225.50")
    assert level.order_count == 0
    assert level.total_quantity == 0
    assert level.orders == ()
    assert level.peek() is None


def test_add_order_to_price_level() -> None:
    level = PriceLevel(price=Decimal("225.50"))
    order = create_limit_order("ORD-001", 100)

    level.add_order(order)

    assert level.order_count == 1
    assert level.total_quantity == 100
    assert level.orders == (order,)
    assert level.peek() is order


def test_orders_preserve_fifo_priority() -> None:
    level = PriceLevel(price=Decimal("225.50"))
    first_order = create_limit_order("ORD-001", 100)
    second_order = create_limit_order("ORD-002", 50)

    level.add_order(first_order)
    level.add_order(second_order)

    assert level.orders == (first_order, second_order)
    assert level.peek() is first_order
    assert level.total_quantity == 150


def test_total_quantity_uses_remaining_quantity() -> None:
    level = PriceLevel(price=Decimal("225.50"))
    order = create_limit_order("ORD-001", 100)

    order.record_fill(30)
    level.add_order(order)

    assert level.total_quantity == 70


def test_reject_non_positive_price_level() -> None:
    with pytest.raises(
        ValueError,
        match="Price level must be greater than zero.",
    ):
        PriceLevel(price=Decimal(0))


def test_reject_market_order() -> None:
    level = PriceLevel(price=Decimal("225.50"))
    market_order = Order(
        order_id="ORD-003",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.MARKET,
        quantity=100,
    )

    with pytest.raises(
        ValueError,
        match="Only limit orders can rest at a price level.",
    ):
        level.add_order(market_order)


def test_reject_order_with_different_price() -> None:
    level = PriceLevel(price=Decimal("225.50"))
    order = create_limit_order(
        order_id="ORD-004",
        quantity=100,
        price="225.00",
    )

    with pytest.raises(
        ValueError,
        match="Order price does not match the price level.",
    ):
        level.add_order(order)

def test_remove_order_from_price_level() -> None:
    level = PriceLevel(price=Decimal("225.50"))
    first_order = create_limit_order("ORD-001", 100)
    second_order = create_limit_order("ORD-002", 50)

    level.add_order(first_order)
    level.add_order(second_order)

    removed_order = level.remove_order("ORD-001")

    assert removed_order is first_order
    assert level.orders == (second_order,)
    assert level.order_count == 1
    assert level.total_quantity == 50


def test_reject_removing_unknown_order_from_price_level() -> None:
    level = PriceLevel(price=Decimal("225.50"))

    with pytest.raises(
        ValueError,
        match="Order ID ORD-999 is not present at price level.",
    ):
        level.remove_order("ORD-999")

def test_cancel_order_removes_it_from_book() -> None:
    book = LimitOrderBook(symbol="AAPL")
    order = create_limit_order("BUY-001", 100)

    book.add_order(order)

    cancelled_order = book.cancel_order("BUY-001")

    assert cancelled_order is order
    assert order.status is OrderStatus.CANCELLED
    assert book.order_count == 0
    assert book.bid_levels == ()
    assert book.best_bid is None


def test_cancel_middle_order_preserves_fifo_order() -> None:
    book = LimitOrderBook(symbol="AAPL")
    first_order = create_limit_order("BUY-001", 100)
    middle_order = create_limit_order("BUY-002", 50)
    last_order = create_limit_order("BUY-003", 75)

    book.add_order(first_order)
    book.add_order(middle_order)
    book.add_order(last_order)

    book.cancel_order("BUY-002")

    assert book.best_bid is not None
    assert book.best_bid.orders == (first_order, last_order)
    assert book.best_bid.total_quantity == 175


def test_cancel_last_order_removes_empty_price_level() -> None:
    book = LimitOrderBook(symbol="AAPL")
    order = create_limit_order("BUY-001", 100, "225.00")

    book.add_order(order)
    book.cancel_order("BUY-001")

    assert book.bid_levels == ()
    assert book.order_count == 0


def test_reject_cancel_unknown_order() -> None:
    book = LimitOrderBook(symbol="AAPL")

    with pytest.raises(
        ValueError,
        match="Order ID BUY-999 is not active in the order book.",
    ):
        book.cancel_order("BUY-999")

def test_create_empty_limit_order_book() -> None:
    book = LimitOrderBook(symbol=" aapl ")

    assert book.symbol == "AAPL"
    assert book.bid_levels == ()
    assert book.ask_levels == ()
    assert book.best_bid is None
    assert book.best_ask is None
    assert book.spread is None
    assert book.order_count == 0


def test_add_buy_and_sell_orders() -> None:
    book = LimitOrderBook(symbol="AAPL")

    buy_order = create_limit_order(
        "BUY-001",
        100,
        "225.50",
        Side.BUY,
    )
    sell_order = create_limit_order(
        "SELL-001",
        50,
        "226.00",
        Side.SELL,
    )

    book.add_order(buy_order)
    book.add_order(sell_order)

    assert book.bid_levels[0].orders == (buy_order,)
    assert book.ask_levels[0].orders == (sell_order,)
    assert book.order_count == 2


def test_bid_levels_are_sorted_highest_first() -> None:
    book = LimitOrderBook(symbol="AAPL")

    book.add_order(create_limit_order("BUY-001", 100, "225.00"))
    book.add_order(create_limit_order("BUY-002", 100, "226.00"))
    book.add_order(create_limit_order("BUY-003", 100, "225.50"))

    assert tuple(level.price for level in book.bid_levels) == (
        Decimal("226.00"),
        Decimal("225.50"),
        Decimal("225.00"),
    )


def test_ask_levels_are_sorted_lowest_first() -> None:
    book = LimitOrderBook(symbol="AAPL")

    book.add_order(
        create_limit_order("SELL-001", 100, "227.00", Side.SELL)
    )
    book.add_order(
        create_limit_order("SELL-002", 100, "226.00", Side.SELL)
    )
    book.add_order(
        create_limit_order("SELL-003", 100, "226.50", Side.SELL)
    )

    assert tuple(level.price for level in book.ask_levels) == (
        Decimal("226.00"),
        Decimal("226.50"),
        Decimal("227.00"),
    )


def test_best_prices_and_spread() -> None:
    book = LimitOrderBook(symbol="AAPL")

    book.add_order(create_limit_order("BUY-001", 100, "225.00"))
    book.add_order(create_limit_order("BUY-002", 100, "225.50"))
    book.add_order(
        create_limit_order("SELL-001", 100, "226.50", Side.SELL)
    )
    book.add_order(
        create_limit_order("SELL-002", 100, "226.00", Side.SELL)
    )

    assert book.best_bid is not None
    assert book.best_ask is not None
    assert book.best_bid.price == Decimal("225.50")
    assert book.best_ask.price == Decimal("226.00")
    assert book.spread == Decimal("0.50")


def test_same_price_preserves_time_priority() -> None:
    book = LimitOrderBook(symbol="AAPL")
    first_order = create_limit_order("BUY-001", 100)
    second_order = create_limit_order("BUY-002", 50)

    book.add_order(first_order)
    book.add_order(second_order)

    assert len(book.bid_levels) == 1
    assert book.best_bid is not None
    assert book.best_bid.orders == (first_order, second_order)


def test_reject_order_for_different_symbol() -> None:
    book = LimitOrderBook(symbol="AAPL")
    order = create_limit_order(
        "BUY-001",
        100,
        symbol="MSFT",
    )

    with pytest.raises(
        ValueError,
        match="Order symbol MSFT does not match order-book symbol AAPL.",
    ):
        book.add_order(order)


def test_reject_duplicate_order_id() -> None:
    book = LimitOrderBook(symbol="AAPL")
    first_order = create_limit_order("BUY-001", 100, "225.50")
    duplicate_order = create_limit_order("BUY-001", 50, "225.00")

    book.add_order(first_order)

    with pytest.raises(
        ValueError,
        match="Order ID BUY-001 already exists in the order book.",
    ):
        book.add_order(duplicate_order)

def test_depth_snapshot_is_sorted_and_aggregated() -> None:
    book = LimitOrderBook(symbol="AAPL")

    book.add_order(create_limit_order("BUY-001", 100, "225.00"))
    book.add_order(create_limit_order("BUY-002", 60, "225.50"))
    book.add_order(create_limit_order("BUY-003", 40, "225.50"))
    book.add_order(
        create_limit_order("SELL-001", 30, "226.50", Side.SELL)
    )
    book.add_order(
        create_limit_order("SELL-002", 75, "226.00", Side.SELL)
    )

    assert book.depth_snapshot == {
        "bids": (
            DepthLevel(
                price=Decimal("225.50"),
                quantity=100,
                order_count=2,
            ),
            DepthLevel(
                price=Decimal("225.00"),
                quantity=100,
                order_count=1,
            ),
        ),
        "asks": (
            DepthLevel(
                price=Decimal("226.00"),
                quantity=75,
                order_count=1,
            ),
            DepthLevel(
                price=Decimal("226.50"),
                quantity=30,
                order_count=1,
            ),
        ),
    }


def test_depth_snapshot_uses_remaining_quantity() -> None:
    book = LimitOrderBook(symbol="AAPL")
    order = create_limit_order("BUY-001", 100, "225.50")

    order.record_fill(35)
    book.add_order(order)

    assert book.depth_snapshot["bids"] == (
        DepthLevel(
            price=Decimal("225.50"),
            quantity=65,
            order_count=1,
        ),
    )


def test_depth_snapshot_updates_after_cancellation() -> None:
    book = LimitOrderBook(symbol="AAPL")
    first_order = create_limit_order("BUY-001", 100, "225.50")
    second_order = create_limit_order("BUY-002", 50, "225.50")

    book.add_order(first_order)
    book.add_order(second_order)
    book.cancel_order("BUY-001")

    assert book.depth_snapshot["bids"] == (
        DepthLevel(
            price=Decimal("225.50"),
            quantity=50,
            order_count=1,
        ),
    )

def test_remove_filled_order_from_book() -> None:
    book = LimitOrderBook(symbol="AAPL")

    order = Order(
        order_id="ORD-FILLED-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.00"),
    )

    book.add_order(order)
    order.record_fill(100)

    removed_order = book.remove_filled_order("ORD-FILLED-001")

    assert removed_order is order
    assert removed_order.status is OrderStatus.FILLED
    assert book.order_count == 0
    assert book.best_bid is None


def test_reject_removing_unfilled_order() -> None:
    book = LimitOrderBook(symbol="AAPL")

    order = Order(
        order_id="ORD-OPEN-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.00"),
    )

    book.add_order(order)

    with pytest.raises(
        ValueError,
        match="Only filled orders can be removed this way.",
    ):
        book.remove_filled_order("ORD-OPEN-001")