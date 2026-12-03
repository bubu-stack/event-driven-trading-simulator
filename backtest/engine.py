from collections.abc import Iterable

from backtest.events import MarketEvent
from exchange.exchange import Exchange
from exchange.matching_engine import Trade
from risk.account import Account
from strategies.base import Strategy


class BacktestEngine:
    def __init__(
        self,
        exchange: Exchange,
        account: Account,
        strategy: Strategy,
    ) -> None:
        self.exchange = exchange
        self.account = account
        self.strategy = strategy

    def run(self, events: Iterable[MarketEvent]) -> list[Trade]:
        trades: list[Trade] = []

        for event in sorted(events, key=lambda item: item.timestamp):
            orders = self.strategy.on_market_event(event)

            for order in orders:
                trades.extend(
                    self.exchange.submit_order(order, self.account)
                )

        return trades