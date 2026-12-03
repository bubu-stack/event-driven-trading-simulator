from decimal import Decimal

from backtest.metrics import summarise_trades
from exchange.matching_engine import Trade


def make_trade(
    trade_id: str,
    price: Decimal,
    quantity: int,
) -> Trade:
    return Trade(
        trade_id=trade_id,
        symbol="AAPL",
        buy_order_id=f"BUY-{trade_id}",
        sell_order_id=f"SELL-{trade_id}",
        price=price,
        quantity=quantity,
    )


def test_summarise_trades() -> None:
    trades = [
        make_trade("001", Decimal(100), 5),
        make_trade("002", Decimal(102), 3),
    ]

    summary = summarise_trades(trades)

    assert summary.trade_count == 2
    assert summary.total_quantity == 8
    assert summary.total_notional == Decimal(806)
    assert summary.average_price == Decimal("100.75")


def test_summarise_empty_trades() -> None:
    summary = summarise_trades([])

    assert summary.trade_count == 0
    assert summary.total_quantity == 0
    assert summary.total_notional == Decimal(0)
    assert summary.average_price is None