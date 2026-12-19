from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class MarketBar:
    timestamp: datetime
    symbol: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")

        if not self.symbol.strip():
            raise ValueError("symbol must not be empty")

        prices = (self.open, self.high, self.low, self.close)

        if any(price <= Decimal(0) for price in prices):
            raise ValueError("prices must be positive")

        if self.low > self.high:
            raise ValueError("low must not exceed high")

        if not self.low <= self.open <= self.high:
            raise ValueError("open must be between low and high")

        if not self.low <= self.close <= self.high:
            raise ValueError("close must be between low and high")

        if self.volume < 0:
            raise ValueError("volume must not be negative")