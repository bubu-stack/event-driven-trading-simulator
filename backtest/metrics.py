from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal

from exchange.matching_engine import Trade
from risk.account import Account


@dataclass(frozen=True, slots=True)
class TradeSummary:
    trade_count: int
    total_quantity: int
    total_notional: Decimal

    @property
    def average_price(self) -> Decimal | None:
        if self.total_quantity == 0:
            return None

        return self.total_notional / Decimal(self.total_quantity)


def summarise_trades(trades: Iterable[Trade]) -> TradeSummary:
    trade_list = list(trades)

    total_quantity = sum(trade.quantity for trade in trade_list)
    total_notional = sum(
        (trade.price * trade.quantity for trade in trade_list),
        Decimal(0),
    )

    return TradeSummary(
        trade_count=len(trade_list),
        total_quantity=total_quantity,
        total_notional=total_notional,
    )

@dataclass(frozen=True, slots=True)
class PortfolioSummary:
    initial_cash: Decimal
    cash_balance: Decimal
    reserved_cash: Decimal
    available_cash: Decimal
    holdings_value: Decimal
    equity: Decimal
    positions: dict[str, int]
    return_fraction: Decimal

    @property
    def return_percent(self) -> Decimal:
        return self.return_fraction * Decimal(100)


def summarise_portfolio(
    account: Account,
    initial_cash: Decimal,
    marks: Mapping[str, Decimal],
) -> PortfolioSummary:
    holdings_value = Decimal(0)

    for symbol, quantity in account.positions.items():
        if symbol not in marks:
            raise ValueError(f"Missing valuation price for {symbol}.")

        holdings_value += marks[symbol] * quantity

    equity = account.cash_balance + holdings_value

    if initial_cash == Decimal(0):
        return_fraction = Decimal(0)
    else:
        return_fraction = (equity - initial_cash) / initial_cash

    return PortfolioSummary(
        initial_cash=initial_cash,
        cash_balance=account.cash_balance,
        reserved_cash=account.reserved_cash,
        available_cash=account.available_cash,
        holdings_value=holdings_value,
        equity=equity,
        positions=dict(account.positions),
        return_fraction=return_fraction,
    )