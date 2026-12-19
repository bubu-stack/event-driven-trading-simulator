from datetime import datetime, timezone
from decimal import Decimal

from data.market_data import MarketBar
from ml.pipeline import (
    predict_price_direction,
    train_price_direction_model,
)
from ml.price_direction import PriceDirectionModel


def make_bar(day: int, close: str) -> MarketBar:
    return MarketBar(
        timestamp=datetime(2026, 1, day, tzinfo=timezone.utc),
        symbol="AAPL",
        open=Decimal(100),
        high=Decimal(110),
        low=Decimal(98),
        close=Decimal(close),
        volume=1000,
    )


def test_train_price_direction_model_fits_model() -> None:
    bars = [
        make_bar(1, "103"),
        make_bar(2, "106"),
        make_bar(3, "104"),
        make_bar(4, "107"),
        make_bar(5, "103"),
        make_bar(6, "108"),
        make_bar(7, "102"),
        make_bar(8, "109"),
    ]

    model = train_price_direction_model(bars)

    assert isinstance(model, PriceDirectionModel)

    predictions = model.predict([[0.03, 0.12, 1000.0]])

    assert len(predictions) == 1
    assert predictions[0] in {0, 1}


def test_predict_price_direction_returns_binary_prediction() -> None:
    bars = [
        make_bar(1, "103"),
        make_bar(2, "106"),
        make_bar(3, "104"),
        make_bar(4, "107"),
        make_bar(5, "103"),
        make_bar(6, "108"),
        make_bar(7, "102"),
        make_bar(8, "109"),
    ]

    model = train_price_direction_model(bars)
    prediction = predict_price_direction(model, make_bar(9, "110"))

    assert prediction in {0, 1}