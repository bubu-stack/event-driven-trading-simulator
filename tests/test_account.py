from decimal import Decimal

import pytest

from exchange.order import Order, OrderType, Side
from risk.account import Account


def make_order(
    order_id: str,
    side: Side,
    quantity: int,
    price: Decimal,
) -> Order:
    return Order(
        order_id=order_id,
        symbol="AAPL",
        side=side,
        order_type=OrderType.LIMIT,
        quantity=quantity,
        price=price,
    )


def test_buy_order_reserves_cash() -> None:
    account = Account(cash_balance=Decimal(10000))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=10,
        price=Decimal(100),
    )

    account.reserve_order(order)

    assert account.reserved_cash == Decimal(1000)
    assert account.available_cash == Decimal(9000)


def test_buy_order_is_rejected_when_cash_is_insufficient() -> None:
    account = Account(cash_balance=Decimal(500))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=10,
        price=Decimal(100),
    )

    with pytest.raises(ValueError, match="Insufficient available cash"):
        account.reserve_order(order)


def test_sell_order_reserves_position() -> None:
    account = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 10},
    )

    order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=4,
        price=Decimal(100),
    )

    account.reserve_order(order)

    assert account.reserved_position("AAPL") == 4
    assert account.available_position("AAPL") == 6


def test_sell_order_is_rejected_when_position_is_insufficient() -> None:
    account = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 3},
    )

    order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=4,
        price=Decimal(100),
    )

    with pytest.raises(ValueError, match="Insufficient available position"):
        account.reserve_order(order)


def test_releasing_buy_reservation_restores_available_cash() -> None:
    account = Account(cash_balance=Decimal(10000))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=10,
        price=Decimal(100),
    )

    account.reserve_order(order)
    account.release_order("BUY-001")

    assert account.reserved_cash == Decimal(0)
    assert account.available_cash == Decimal(10000)


def test_releasing_sell_reservation_restores_available_position() -> None:
    account = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 10},
    )

    order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=4,
        price=Decimal(100),
    )

    account.reserve_order(order)
    account.release_order("SELL-001")

    assert account.reserved_position("AAPL") == 0
    assert account.available_position("AAPL") == 10

def test_buy_fill_uses_execution_price_and_releases_price_improvement() -> None:
    account = Account(cash_balance=Decimal(10000))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=10,
        price=Decimal(100),
    )

    account.reserve_order(order)
    account.settle_fill(
        order=order,
        execution_price=Decimal(99),
        quantity=4,
    )

    assert account.cash_balance == Decimal(9604)
    assert account.reserved_cash == Decimal(600)
    assert account.available_cash == Decimal(9004)
    assert account.position("AAPL") == 4


def test_sell_fill_reduces_position_and_credits_proceeds() -> None:
    account = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 10},
    )

    order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=10,
        price=Decimal(100),
    )

    account.reserve_order(order)
    account.settle_fill(
        order=order,
        execution_price=Decimal(100),
        quantity=4,
    )

    assert account.cash_balance == Decimal(1400)
    assert account.position("AAPL") == 6
    assert account.reserved_position("AAPL") == 6
    assert account.available_position("AAPL") == 0


def test_full_buy_fill_removes_cash_reservation() -> None:
    account = Account(cash_balance=Decimal(10000))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=10,
        price=Decimal(100),
    )

    account.reserve_order(order)
    account.settle_fill(
        order=order,
        execution_price=Decimal(100),
        quantity=10,
    )

    assert account.cash_balance == Decimal(9000)
    assert account.reserved_cash == Decimal(0)
    assert account.position("AAPL") == 10


def test_full_sell_fill_removes_position_reservation() -> None:
    account = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 10},
    )

    order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=10,
        price=Decimal(100),
    )

    account.reserve_order(order)
    account.settle_fill(
        order=order,
        execution_price=Decimal(100),
        quantity=10,
    )

    assert account.cash_balance == Decimal(2000)
    assert account.position("AAPL") == 0
    assert account.reserved_position("AAPL") == 0