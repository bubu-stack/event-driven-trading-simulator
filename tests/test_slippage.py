from decimal import Decimal

import pytest

from exchange.order import Side
from risk.slippage import PercentageSlippageModel


def test_buy_slippage_increases_execution_price() -> None:
    model = PercentageSlippageModel(rate=Decimal("0.01"))

    adjusted_price = model.adjust_price(
        side=Side.BUY,
        price=Decimal(100),
    )

    assert adjusted_price == Decimal(101)


def test_sell_slippage_decreases_execution_price() -> None:
    model = PercentageSlippageModel(rate=Decimal("0.01"))

    adjusted_price = model.adjust_price(
        side=Side.SELL,
        price=Decimal(100),
    )

    assert adjusted_price == Decimal(99)


def test_zero_slippage_preserves_price() -> None:
    model = PercentageSlippageModel()

    assert model.adjust_price(
        side=Side.BUY,
        price=Decimal(100),
    ) == Decimal(100)

    assert model.adjust_price(
        side=Side.SELL,
        price=Decimal(100),
    ) == Decimal(100)


@pytest.mark.parametrize(
    "invalid_rate",
    [Decimal("-0.01"), Decimal(1), Decimal("1.5")],
)
def test_invalid_slippage_rate_is_rejected(
    invalid_rate: Decimal,
) -> None:
    with pytest.raises(
        ValueError,
        match="Slippage rate must be at least zero and below one.",
    ):
        PercentageSlippageModel(rate=invalid_rate)


def test_non_positive_price_is_rejected() -> None:
    model = PercentageSlippageModel(rate=Decimal("0.01"))

    with pytest.raises(
        ValueError,
        match="Slippage price must be positive.",
    ):
        model.adjust_price(
            side=Side.BUY,
            price=Decimal(0),
        )