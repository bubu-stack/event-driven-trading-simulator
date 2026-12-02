from datetime import datetime, timezone
from decimal import Decimal

import pytest

from exchange.matching_engine import Trade


def test_create_valid_trade() -> None:
    trade = Trade(
        trade_id="TRD-001",
        symbol=" aapl ",
        buy_order_id="BUY-001",
        sell_order_id="SELL-001",
        quantity=25,
        price=Decimal("225.50"),
    )

    assert trade.trade_id == "TRD-001"
    assert trade.symbol == "AAPL"
    assert trade.buy_order_id == "BUY-001"
    assert trade.sell_order_id == "SELL-001"
    assert trade.quantity == 25
    assert trade.price == Decimal("225.50")
    assert trade.timestamp.tzinfo is not None


@pytest.mark.parametrize("quantity", [0, -1])
def test_reject_non_positive_trade_quantity(quantity: int) -> None:
    with pytest.raises(
        ValueError,
        match="Trade quantity must be greater than zero.",
    ):
        Trade(
            trade_id="TRD-002",
            symbol="AAPL",
            buy_order_id="BUY-001",
            sell_order_id="SELL-001",
            quantity=quantity,
            price=Decimal("225.50"),
        )


def test_reject_non_positive_trade_price() -> None:
    with pytest.raises(
        ValueError,
        match="Trade price must be greater than zero.",
    ):
        Trade(
            trade_id="TRD-003",
            symbol="AAPL",
            buy_order_id="BUY-001",
            sell_order_id="SELL-001",
            quantity=25,
            price=Decimal(0),
        )


def test_reject_naive_trade_timestamp() -> None:
    with pytest.raises(
        ValueError,
        match="Trade timestamp must be timezone-aware.",
    ):
        Trade(
            trade_id="TRD-004",
            symbol="AAPL",
            buy_order_id="BUY-001",
            sell_order_id="SELL-001",
            quantity=25,
            price=Decimal("225.50"),
            timestamp=datetime(
                2026,
                1,
                1,
                tzinfo=timezone.utc,
            ).replace(tzinfo=None),
        )


def test_trade_is_immutable() -> None:
    trade = Trade(
        trade_id="TRD-005",
        symbol="AAPL",
        buy_order_id="BUY-001",
        sell_order_id="SELL-001",
        quantity=25,
        price=Decimal("225.50"),
    )

    with pytest.raises(AttributeError):
        trade.quantity = 30  # type: ignore[misc]