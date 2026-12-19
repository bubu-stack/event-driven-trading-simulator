from collections.abc import Sequence

from data.market_data import MarketBar
from ml.dataset import build_price_direction_dataset
from ml.features import market_bar_features
from ml.price_direction import PriceDirectionModel


def train_price_direction_model(
    bars: Sequence[MarketBar],
) -> PriceDirectionModel:
    """Train a price-direction model using historical market bars."""
    features, targets = build_price_direction_dataset(bars)

    model = PriceDirectionModel()
    model.fit(features, targets)

    return model


def predict_price_direction(
    model: PriceDirectionModel,
    bar: MarketBar,
) -> int:
    """Predict whether the next bar will move up or down."""
    features = market_bar_features(bar)
    return model.predict([features])[0]