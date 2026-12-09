from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from exchange.order import Side


class SlippageModel(Protocol):
    def adjust_price(
        self,
        *,
        side: Side,
        price: Decimal,
    ) -> Decimal:
        ...


@dataclass(frozen=True)
class PercentageSlippageModel:
    """Adjusts execution price by a percentage."""

    rate: Decimal = Decimal(0)

    def __post_init__(self) -> None:
        if self.rate < 0 or self.rate >= 1:
            raise ValueError(
                "Slippage rate must be at least zero and below one."
            )

    def adjust_price(
        self,
        *,
        side: Side,
        price: Decimal,
    ) -> Decimal:
        if price <= 0:
            raise ValueError("Slippage price must be positive.")

        if side is Side.BUY:
            return price * (Decimal(1) + self.rate)

        return price * (Decimal(1) - self.rate)