from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from exchange.order import Side


class FeeModel(Protocol):
    def calculate(
        self,
        *,
        side: Side,
        price: Decimal,
        quantity: int,
    ) -> Decimal:
        ...


@dataclass(frozen=True)
class PercentageFeeModel:
    """Charges a percentage of the executed trade value."""

    rate: Decimal = Decimal(0)

    def __post_init__(self) -> None:
        if self.rate < 0:
            raise ValueError("Fee rate cannot be negative.")

    def calculate(
        self,
        *,
        side: Side,
        price: Decimal,
        quantity: int,
    ) -> Decimal:
        if price <= 0:
            raise ValueError("Fee price must be positive.")

        if quantity <= 0:
            raise ValueError("Fee quantity must be positive.")

        # The side is accepted so future fee models can distinguish
        # maker/taker or buy/sell rates.
        _ = side

        return price * Decimal(quantity) * self.rate