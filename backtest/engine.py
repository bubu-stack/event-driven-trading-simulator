from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal

from backtest.events import MarketEvent
from backtest.metrics import PortfolioSummary, summarise_portfolio
from exchange.exchange import Exchange
from exchange.matching_engine import Trade
from risk.account import Account
from strategies.base import Strategy


@dataclass(frozen=True, slots=True)
class BacktestResult:
    trades: tuple[Trade, ...]
    portfolio_summary: PortfolioSummary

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

    def run_with_summary(
            self,
            events: Iterable[MarketEvent],
            initial_cash: Decimal,
            marks: Mapping[str, Decimal],
    ) -> BacktestResult:
        trades = tuple(self.run(events))

        portfolio_summary = summarise_portfolio(
            account=self.account,
            initial_cash=initial_cash,
            marks=marks,
        )

        return BacktestResult(
            trades=trades,
            portfolio_summary=portfolio_summary,
        )