from decimal import Decimal

from exchange.order import Order, OrderType, Side


def main() -> None:
    limit_order = Order(
        order_id="ORD-001",
        symbol="AAPL",
        side=Side.BUY,
        order_type=OrderType.LIMIT,
        quantity=100,
        price=Decimal("225.50"),
    )

    market_order = Order(
        order_id="ORD-002",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.MARKET,
        quantity=50,
    )

    print(limit_order)
    print(market_order)


if __name__ == "__main__":
    main()