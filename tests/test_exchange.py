from decimal import Decimal

import pytest

from exchange.exchange import Exchange
from exchange.matching_engine import MatchingEngine
from exchange.order import Order, OrderType, Side
from exchange.order_book import LimitOrderBook
from risk.account import Account
from risk.risk_manager import RiskManager


def make_order(
    order_id: str,
    side: Side,
    quantity: int,
    price: Decimal,
    symbol: str = "AAPL",
) -> Order:
    return Order(
        order_id=order_id,
        symbol=symbol,
        side=side,
        order_type=OrderType.LIMIT,
        quantity=quantity,
        price=price,
    )


def make_exchange() -> Exchange:
    order_book = LimitOrderBook(symbol="AAPL")
    matching_engine = MatchingEngine(order_book)
    risk_manager = RiskManager()

    return Exchange(
        order_book=order_book,
        matching_engine=matching_engine,
        risk_manager=risk_manager,
    )


def test_submit_order_reserves_before_matching() -> None:
    exchange = make_exchange()
    account = Account(cash_balance=Decimal(10000))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
    )

    trades = exchange.submit_order(order, account)

    assert trades == ()
    assert account.reserved_cash == Decimal(500)
    assert account.available_cash == Decimal(9500)


def test_submit_crossing_orders_settles_both_accounts() -> None:
    exchange = make_exchange()

    buyer = Account(cash_balance=Decimal(10000))
    seller = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 5},
    )

    sell_order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=5,
        price=Decimal(100),
    )

    buy_order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(105),
    )

    exchange.submit_order(sell_order, seller)
    trades = exchange.submit_order(buy_order, buyer)

    assert len(trades) == 1

    assert buyer.cash_balance == Decimal(9500)
    assert buyer.position("AAPL") == 5
    assert buyer.reserved_cash == Decimal(0)

    assert seller.cash_balance == Decimal(1500)
    assert seller.position("AAPL") == 0
    assert seller.reserved_position("AAPL") == 0


def test_cancel_order_releases_remaining_reservation() -> None:
    exchange = make_exchange()
    account = Account(cash_balance=Decimal(10000))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
    )

    exchange.submit_order(order, account)
    exchange.cancel_order("BUY-001")

    assert account.reserved_cash == Decimal(0)
    assert account.available_cash == Decimal(10000)

def test_rejected_order_releases_reservation() -> None:
    exchange = make_exchange()
    account = Account(cash_balance=Decimal(10000))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
        symbol="MSFT",
    )

    with pytest.raises(ValueError):
        exchange.submit_order(order, account)

    assert account.reserved_cash == Decimal(0)
    assert account.available_cash == Decimal(10000)


def test_insufficient_cash_is_rejected_before_matching() -> None:
    exchange = make_exchange()
    account = Account(cash_balance=Decimal(100))

    order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=5,
        price=Decimal(100),
    )

    with pytest.raises(ValueError, match="Insufficient available cash"):
        exchange.submit_order(order, account)

    assert account.reserved_cash == Decimal(0)


def test_partial_fill_preserves_remaining_sell_reservation() -> None:
    exchange = make_exchange()

    buyer = Account(cash_balance=Decimal(10000))
    seller = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 10},
    )

    sell_order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=10,
        price=Decimal(100),
    )

    buy_order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=4,
        price=Decimal(105),
    )

    exchange.submit_order(sell_order, seller)
    trades = exchange.submit_order(buy_order, buyer)

    assert len(trades) == 1
    assert seller.position("AAPL") == 6
    assert seller.reserved_position("AAPL") == 6
    assert seller.available_position("AAPL") == 0


def test_cancel_after_partial_fill_releases_remaining_reservation() -> None:
    exchange = make_exchange()

    buyer = Account(cash_balance=Decimal(10000))
    seller = Account(
        cash_balance=Decimal(1000),
        positions={"AAPL": 10},
    )

    sell_order = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        quantity=10,
        price=Decimal(100),
    )

    buy_order = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        quantity=4,
        price=Decimal(105),
    )

    exchange.submit_order(sell_order, seller)
    exchange.submit_order(buy_order, buyer)
    exchange.cancel_order("SELL-001")

    assert seller.position("AAPL") == 6
    assert seller.reserved_position("AAPL") == 0
    assert seller.available_position("AAPL") == 6