from decimal import Decimal

import pytest

from exchange.order import Order, OrderType, Side
from risk.account import Account
from risk.fees import PercentageFeeModel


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


def test_buy_fee_is_reserved_and_charged() -> None:
    account = Account(
        cash_balance=Decimal(1000),
        fee_model=PercentageFeeModel(rate=Decimal("0.01")),
    )
    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
    )

    account.reserve_order(order)

    assert account.reserved_cash == Decimal(505)

    account.settle_fill(
        order=order,
        execution_price=Decimal(98),
        quantity=5,
    )

    assert account.cash_balance == Decimal("505.10")
    assert account.fees_paid == Decimal("4.90")
    assert account.position("AAPL") == 5
    assert account.reserved_cash == Decimal(0)


def test_sell_fee_is_deducted_from_proceeds() -> None:
    account = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 5},
        fee_model=PercentageFeeModel(rate=Decimal("0.01")),
    )
    order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=5,
        price=Decimal(100),
    )

    account.reserve_order(order)

    account.settle_fill(
        order=order,
        execution_price=Decimal(102),
        quantity=5,
    )

    assert account.cash_balance == Decimal("1504.90")
    assert account.fees_paid == Decimal("5.10")
    assert account.position("AAPL") == 0
    assert account.available_position("AAPL") == 0


def test_buy_reservation_includes_fee() -> None:
    account = Account(
        cash_balance=Decimal(500),
        fee_model=PercentageFeeModel(rate=Decimal("0.01")),
    )
    order = make_order(
        order_id="BUY-002",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
    )

    with pytest.raises(ValueError, match="Insufficient available cash"):
        account.reserve_order(order)