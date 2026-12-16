from decimal import Decimal
from pathlib import Path

from backtest.historical import replay_strategy
from data.loader import load_market_bars
from strategies.buy_and_hold import BuyAndHoldStrategy


def test_replay_strategy_generates_orders_from_csv() -> None:
    fixture_path = Path("data/fixtures/sample_ohlcv.csv")
    bars = load_market_bars(fixture_path)

    strategy = BuyAndHoldStrategy(symbol="AAPL", quantity=10)
    orders = replay_strategy(bars, strategy)

    assert len(orders) == 1
    assert orders[0].symbol == "AAPL"
    assert orders[0].quantity == 10
    assert orders[0].price == Decimal(103)