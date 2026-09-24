from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum


class Side(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    LIMIT = "LIMIT"
    MARKET = "MARKET"


class OrderStatus(Enum):
    NEW = "NEW"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


@dataclass
class Order:
    order_id: str
    symbol: str
    side: Side
    order_type: OrderType
    quantity: int
    price: Decimal | None = None
    filled_quantity: int = 0
    status: OrderStatus = OrderStatus.NEW
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self) -> None:
        self.symbol = self.symbol.strip().upper()

        if not self.order_id.strip():
            raise ValueError("Order ID cannot be empty.")

        if not self.symbol:
            raise ValueError("Symbol cannot be empty.")

        if self.quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        if not 0 <= self.filled_quantity <= self.quantity:
            raise ValueError(
                "Filled quantity must be between zero and the order quantity."
            )

        if self.order_type is OrderType.LIMIT:
            if self.price is None:
                raise ValueError("A limit order requires a price.")

            if self.price <= 0:
                raise ValueError("Limit price must be greater than zero.")

        if self.order_type is OrderType.MARKET and self.price is not None:
            raise ValueError("A market order must not specify a price.")

    @property
    def remaining_quantity(self) -> int:
        return self.quantity - self.filled_quantity

    def record_fill(self, fill_quantity: int) -> None:
        if self.status in {
            OrderStatus.FILLED,
            OrderStatus.CANCELLED,
            OrderStatus.REJECTED,
        }:
            raise ValueError(
                f"Cannot fill an order with status {self.status.value}."
            )

        if fill_quantity <= 0:
            raise ValueError("Fill quantity must be greater than zero.")

        if fill_quantity > self.remaining_quantity:
            raise ValueError(
                "Fill quantity cannot exceed the remaining quantity."
            )

        self.filled_quantity += fill_quantity

        if self.filled_quantity == self.quantity:
            self.status = OrderStatus.FILLED
        else:
            self.status = OrderStatus.PARTIALLY_FILLED

    def cancel(self) -> None:
        if self.status in {
            OrderStatus.FILLED,
            OrderStatus.CANCELLED,
            OrderStatus.REJECTED,
        }:
            raise ValueError(
                f"Cannot cancel an order with status {self.status.value}."
            )

        self.status = OrderStatus.CANCELLED