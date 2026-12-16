from decimal import Decimal
from pathlib import Path

from data.loader import load_market_bars
from data.replay import market_bars_to_events
from strategies.buy_and_hold import BuyAndHoldStrategy


def test_csv_data_reaches_buy_and_hold_strategy() -> None:
    fixture_path = Path("data/fixtures/sample_ohlcv.csv")

    bars = load_market_bars(fixture_path)
    events = market_bars_to_events(bars)

    strategy = BuyAndHoldStrategy(symbol="AAPL", quantity=10)

    orders = [
        order
        for event in events
        for order in strategy.on_market_event(event)
    ]

    assert len(orders) == 1
    assert orders[0].symbol == "AAPL"
    assert orders[0].quantity == 10
    assert orders[0].price == bars[0].close
    assert orders[0].price == Decimal(103)