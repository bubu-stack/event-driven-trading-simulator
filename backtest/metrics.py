from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal

from exchange.matching_engine import Trade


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