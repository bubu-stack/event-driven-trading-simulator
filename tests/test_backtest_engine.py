from datetime import datetime, timezone
from decimal import Decimal

from backtest.engine import BacktestEngine
from backtest.events import MarketEvent
from strategies.buy_and_hold import BuyAndHoldStrategy


class FakeExchange:
    def __init__(self) -> None:
        self.submissions = []

    def submit_order(self, order, account):
        self.submissions.append((order, account))
        return ("TRADE-001",)


def make_event(
    timestamp: datetime,
    ask: Decimal = Decimal(101),
) -> MarketEvent:
    return MarketEvent(
        timestamp=timestamp,
        symbol="AAPL",
        bid=Decimal(99),
        ask=ask,
    )


def test_engine_processes_events_in_time_order() -> None:
    exchange = FakeExchange()
    account = object()
    strategy = BuyAndHoldStrategy(symbol="AAPL", quantity=10)
    engine = BacktestEngine(exchange, account, strategy)

    later = make_event(
        datetime(2026, 1, 2, tzinfo=timezone.utc)
    )
    earlier = make_event(
        datetime(2026, 1, 1, tzinfo=timezone.utc)
    )

    trades = engine.run([later, earlier])

    assert trades == ["TRADE-001"]
    assert len(exchange.submissions) == 1
    assert exchange.submissions[0][0].price == Decimal(101)