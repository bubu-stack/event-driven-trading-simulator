from decimal import Decimal

import pytest

from exchange.order import Side
from risk.fees import PercentageFeeModel


def test_zero_fee_model_returns_zero() -> None:
    fee_model = PercentageFeeModel()

    assert (
        fee_model.calculate(
            side=Side.BUY,
            price=Decimal(100),
            quantity=10,
        )
        == Decimal(0)
    )


def test_percentage_fee_is_based_on_trade_value() -> None:
    fee_model = PercentageFeeModel(rate=Decimal("0.001"))

    fee = fee_model.calculate(
        side=Side.SELL,
        price=Decimal(100),
        quantity=10,
    )

    assert fee == Decimal("1.000")


@pytest.mark.parametrize(
    ("price", "quantity"),
    [
        (Decimal(0), 10),
        (Decimal(100), 0),
        (Decimal(100), -1),
    ],
)
def test_fee_inputs_must_be_positive(
    price: Decimal,
    quantity: int,
) -> None:
    fee_model = PercentageFeeModel()

    with pytest.raises(ValueError):
        fee_model.calculate(
            side=Side.BUY,
            price=price,
            quantity=quantity,
        )


def test_negative_fee_rate_is_rejected() -> None:
    with pytest.raises(ValueError):
        PercentageFeeModel(rate=Decimal("-0.001"))