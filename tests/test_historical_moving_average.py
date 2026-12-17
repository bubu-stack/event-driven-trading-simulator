from decimal import Decimal
from pathlib import Path

from backtest.historical import replay_strategy
from data.loader import load_market_bars
from exchange.order import Side
from strategies.moving_average import MovingAverageStrategy


def test_csv_replay_generates_moving_average_buy_signal() -> None:
    bars = load_market_bars(
        Path("data/fixtures/sample_ohlcv.csv"),
    )
    strategy = MovingAverageStrategy(
        symbol="AAPL",
        quantity=10,
        short_window=2,
        long_window=3,
    )

    orders = replay_strategy(bars, strategy)

    assert len(orders) == 1
    assert orders[0].side is Side.BUY
    assert orders[0].symbol == "AAPL"
    assert orders[0].quantity == 10
    assert orders[0].price == Decimal(105)