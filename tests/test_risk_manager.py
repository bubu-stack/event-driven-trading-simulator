from decimal import Decimal

from exchange.matching_engine import Trade
from exchange.order import Order, OrderType, Side
from risk.account import Account
from risk.risk_manager import RiskManager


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


def test_accept_order_reserves_account_resources() -> None:
    account = Account(cash_balance=Decimal(10000))
    manager = RiskManager()

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
    )

    manager.accept_order(order, account)

    assert account.reserved_cash == Decimal(500)
    assert account.available_cash == Decimal(9500)


def test_settle_trade_updates_both_accounts() -> None:
    buyer = Account(cash_balance=Decimal(10000))
    seller = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 5},
    )
    manager = RiskManager()

    buy_order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(105),
    )
    sell_order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=5,
        price=Decimal(100),
    )

    manager.accept_order(buy_order, buyer)
    manager.accept_order(sell_order, seller)

    trade = Trade(
        trade_id="TRADE-001",
        symbol="AAPL",
        buy_order_id="BUY-001",
        sell_order_id="SELL-001",
        price=Decimal(100),
        quantity=5,
    )

    manager.settle_trade(trade)

    assert buyer.cash_balance == Decimal(9500)
    assert buyer.position("AAPL") == 5
    assert buyer.reserved_cash == Decimal(0)

    assert seller.cash_balance == Decimal(1500)
    assert seller.position("AAPL") == 0
    assert seller.reserved_position("AAPL") == 0


def test_release_order_releases_remaining_reservation() -> None:
    account = Account(cash_balance=Decimal(10000))
    manager = RiskManager()

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
    )

    manager.accept_order(order, account)
    manager.release_order("BUY-001")

    assert account.reserved_cash == Decimal(0)
    assert account.available_cash == Decimal(10000)