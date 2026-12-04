from decimal import Decimal

from backtest.metrics import summarise_portfolio, summarise_trades
from exchange.matching_engine import Trade
from risk.account import Account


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

def test_summarise_portfolio() -> None:
    account = Account(
        cash_balance=Decimal(9000),
        positions={"AAPL": 10},
    )

    summary = summarise_portfolio(
        account=account,
        initial_cash=Decimal(10000),
        marks={"AAPL": Decimal(110)},
    )

    assert summary.cash_balance == Decimal(9000)
    assert summary.holdings_value == Decimal(1100)
    assert summary.equity == Decimal(10100)
    assert summary.return_fraction == Decimal("0.01")
    assert summary.return_percent == Decimal(1)
    assert summary.positions == {"AAPL": 10}


def test_summarise_portfolio_requires_valuation_price() -> None:
    account = Account(
        cash_balance=Decimal(9000),
        positions={"AAPL": 10},
    )

    try:
        summarise_portfolio(
            account=account,
            initial_cash=Decimal(10000),
            marks={},
        )
    except ValueError as error:
        assert "AAPL" in str(error)
    else:
        raise AssertionError("Expected a missing-price error")