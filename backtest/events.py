from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class MarketEvent:
    timestamp: datetime
    symbol: str
    bid: Decimal | None = None
    ask: Decimal | None = None
    last_price: Decimal | None = None

    @property
    def mid_price(self) -> Decimal | None:
        if self.bid is None or self.ask is None:
            return None

        return (self.bid + self.ask) / Decimal(2)