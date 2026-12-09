from datetime import datetime, timedelta, timezone
from decimal import Decimal

from exchange.matching_engine import MatchingEngine
from exchange.order import Order, OrderType, Side
from exchange.order_book import LimitOrderBook
from risk.latency import FixedLatencyModel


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


def test_matching_engine_applies_latency_to_trade_timestamp() -> None:
    book = LimitOrderBook(symbol="AAPL")
    delay = timedelta(milliseconds=25)

    engine = MatchingEngine(
        book,
        latency_model=FixedLatencyModel(latency=delay),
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

    before = datetime.now(timezone.utc)
    trades = engine.process_order(incoming_buy)
    after = datetime.now(timezone.utc)

    assert len(trades) == 1
    assert before + delay <= trades[0].timestamp
    assert trades[0].timestamp <= after + delay