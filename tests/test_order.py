from decimal import Decimal

import pytest

from exchange.order import Order, OrderStatus, OrderType, Side


def test_create_valid_limit_order() -> None:
    order = Order(
        order_id="ORD-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    assert order.order_id == "ORD-001"
    assert order.symbol == "AAPL"
    assert order.quantity == 100
    assert order.price == Decimal("225.50")
    assert order.filled_quantity == 0
    assert order.status is OrderStatus.NEW


def test_symbol_is_normalised() -> None:
    order = Order(
        order_id="ORD-002",
        symbol=" aapl ",
        side=Side.SELL,
        order_type=OrderType.MARKET,
        quantity=50,
    )

    assert order.symbol == "AAPL"


@pytest.mark.parametrize("quantity", [0, -1])
def test_reject_non_positive_quantity(quantity: int) -> None:
    with pytest.raises(
        ValueError,
        match="Quantity must be greater than zero.",
    ):
        Order(
            order_id="ORD-003",
            symbol="AAPL",
            side=Side.BUY,
            order_type=OrderType.MARKET,
            quantity=quantity,
        )


def test_reject_limit_order_without_price() -> None:
    with pytest.raises(
        ValueError,
        match="A limit order requires a price.",
    ):
        Order(
            order_id="ORD-004",
            symbol="AAPL",
            side=Side.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
        )


def test_reject_non_positive_limit_price() -> None:
    with pytest.raises(
        ValueError,
        match="Limit price must be greater than zero.",
    ):
        Order(
            order_id="ORD-005",
            symbol="AAPL",
            side=Side.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=Decimal(0),
        )


def test_reject_market_order_with_price() -> None:
    with pytest.raises(
        ValueError,
        match="A market order must not specify a price.",
    ):
        Order(
            order_id="ORD-006",
            symbol="AAPL",
            side=Side.SELL,
            order_type=OrderType.MARKET,
            quantity=50,
            price=Decimal("225.50"),
        )


def test_reject_filled_quantity_above_order_quantity() -> None:
    with pytest.raises(
        ValueError,
        match="Filled quantity must be between zero and the order quantity.",
    ):
        Order(
            order_id="ORD-007",
            symbol="AAPL",
            side=Side.BUY,
            order_type=OrderType.LIMIT,
            quantity=100,
            price=Decimal("225.50"),
            filled_quantity=101,
        )

def test_record_partial_and_complete_fill() -> None:
    order = Order(
        order_id="ORD-008",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    order.record_fill(30)

    assert order.filled_quantity == 30
    assert order.remaining_quantity == 70
    assert order.status is OrderStatus.PARTIALLY_FILLED

    order.record_fill(70)

    assert order.filled_quantity == 100
    assert order.remaining_quantity == 0
    assert order.status is OrderStatus.FILLED

@pytest.mark.parametrize("fill_quantity", [0, -1])
def test_reject_non_positive_fill(fill_quantity: int) -> None:
    order = Order(
        order_id="ORD-009",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    with pytest.raises(
            ValueError,
            match="Fill quantity must be greater than zero.",
    ):
        order.record_fill(fill_quantity)

def test_reject_fill_above_remaining_quantity() -> None:
    order = Order(
        order_id="ORD-010",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    order.record_fill(80)

    with pytest.raises(
            ValueError,
            match="Fill quantity cannot exceed the remaining quantity.",
    ):
        order.record_fill(21)

def test_reject_fill_after_order_is_complete() -> None:
    order = Order(
        order_id="ORD-011",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    order.record_fill(100)

    with pytest.raises(
            ValueError,
            match="Cannot fill an order with status FILLED.",
    ):
        order.record_fill(1)

def test_cancel_new_order() -> None:
    order = Order(
        order_id="ORD-012",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    order.cancel()

    assert order.status is OrderStatus.CANCELLED
    assert order.filled_quantity == 0
    assert order.remaining_quantity == 100


def test_cancel_partially_filled_order() -> None:
    order = Order(
        order_id="ORD-013",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    order.record_fill(30)
    order.cancel()

    assert order.status is OrderStatus.CANCELLED
    assert order.filled_quantity == 30
    assert order.remaining_quantity == 70


def test_reject_cancellation_after_order_is_filled() -> None:
    order = Order(
        order_id="ORD-014",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    order.record_fill(100)

    with pytest.raises(
        ValueError,
        match="Cannot cancel an order with status FILLED.",
    ):
        order.cancel()


def test_reject_fill_after_order_is_cancelled() -> None:
    order = Order(
        order_id="ORD-015",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    order.cancel()

    with pytest.raises(
        ValueError,
        match="Cannot fill an order with status CANCELLED.",
    ):
        order.record_fill(1)