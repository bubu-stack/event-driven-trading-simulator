from decimal import Decimal
from time import perf_counter

from exchange.matching_engine import MatchingEngine
from exchange.order import Order, OrderType, Side
from exchange.order_book import LimitOrderBook

SYMBOL = "TEST"
RESTING_PRICE = Decimal("100.00")
INCOMING_PRICE = Decimal("101.00")


def create_order(
    order_id: str,
    side: Side,
    price: Decimal,
) -> Order:
    return Order(
        order_id=order_id,
        symbol=SYMBOL,
        side=side,
        order_type=OrderType.LIMIT,
        quantity=1,
        price=price,
    )


def run_benchmark(iterations: int) -> int:
    engine = MatchingEngine(LimitOrderBook(SYMBOL))
    trade_count = 0

    for index in range(iterations):
        resting_order = create_order(
            order_id=f"SELL-{index}",
            side=Side.SELL,
            price=RESTING_PRICE,
        )
        engine.book.add_order(resting_order)

        incoming_order = create_order(
            order_id=f"BUY-{index}",
            side=Side.BUY,
            price=INCOMING_PRICE,
        )
        trade_count += len(engine.process_order(incoming_order))

    return trade_count


if __name__ == "__main__":
    iterations = 20_000

    run_benchmark(100)

    start = perf_counter()
    trades = run_benchmark(iterations)
    elapsed = perf_counter() - start

    processed_orders = iterations * 2

    print(f"Trades created: {trades}")
    print(f"Orders processed: {processed_orders}")
    print(f"Elapsed time: {elapsed:.4f} seconds")
    print(f"Orders per second: {processed_orders / elapsed:,.0f}")