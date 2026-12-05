from decimal import Decimal

from exchange.matching_engine import MatchingEngine
from exchange.order import Order, OrderType, Side
from exchange.order_book import LimitOrderBook
from risk.slippage import PercentageSlippageModel


def make_order(
    order_id: str,
    side: Side,
    price: str,
) -> Order:
    return Order(
        order_id=order_id,
        symbol="AAPL",
        side=side,
        order_type=OrderType.LIMIT,
        quantity=10,
        price=Decimal(price),
    )


def test_buy_trade_uses_slippage_adjusted_price() -> None:
    book = LimitOrderBook(symbol="AAPL")
    engine = MatchingEngine(
        book,
        slippage_model=PercentageSlippageModel(
            rate=Decimal("0.01"),
        ),
    )

    resting_sell = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        price="100",
    )
    incoming_buy = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        price="101",
    )

    book.add_order(resting_sell)
    trades = engine.process_order(incoming_buy)

    assert len(trades) == 1
    assert trades[0].price == Decimal(101)

def test_sell_trade_uses_slippage_adjusted_price() -> None:
    book = LimitOrderBook(symbol="AAPL")
    engine = MatchingEngine(
        book,
        slippage_model=PercentageSlippageModel(
            rate=Decimal("0.01"),
        ),
    )

    resting_buy = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        price="100",
    )
    incoming_sell = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        price="99",
    )

    book.add_order(resting_buy)
    trades = engine.process_order(incoming_sell)

    assert len(trades) == 1
    assert trades[0].price == Decimal(99)


def test_slippage_cannot_breach_limit_price() -> None:
    book = LimitOrderBook(symbol="AAPL")
    engine = MatchingEngine(
        book,
        slippage_model=PercentageSlippageModel(
            rate=Decimal("0.01"),
        ),
    )

    resting_sell = make_order(
        order_id="SELL-001",
        side=Side.SELL,
        price="100",
    )
    incoming_buy = make_order(
        order_id="BUY-001",
        side=Side.BUY,
        price="100",
    )

    book.add_order(resting_sell)
    trades = engine.process_order(incoming_buy)

    assert trades == ()