from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class Trade:
    trade_id: str
    symbol: str
    buy_order_id: str
    sell_order_id: str
    quantity: int
    price: Decimal
    timestamp: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        if not self.trade_id.strip():
            raise ValueError("Trade ID must not be empty.")

        if not self.symbol.strip():
            raise ValueError("Trade symbol must not be empty.")

        if not self.buy_order_id.strip():
            raise ValueError("Buy order ID must not be empty.")

        if not self.sell_order_id.strip():
            raise ValueError("Sell order ID must not be empty.")

        if self.quantity <= 0:
            raise ValueError("Trade quantity must be greater than zero.")

        if self.price <= 0:
            raise ValueError("Trade price must be greater than zero.")

        if self.timestamp.tzinfo is None:
            raise ValueError("Trade timestamp must be timezone-aware.")

        object.__setattr__(self, "trade_id", self.trade_id.strip())
        object.__setattr__(self, "symbol", self.symbol.strip().upper())
        object.__setattr__(self, "buy_order_id", self.buy_order_id.strip())
        object.__setattr__(self, "sell_order_id", self.sell_order_id.strip())