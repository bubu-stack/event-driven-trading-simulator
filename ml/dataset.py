from collections.abc import Sequence
from itertools import pairwise

from data.market_data import MarketBar
from ml.features import market_bar_features


def build_price_direction_dataset(
    bars: Sequence[MarketBar],
) -> tuple[list[list[float]], list[int]]:
    """Build features and next-bar price-direction targets."""
    if len(bars) < 2:
        raise ValueError("at least two market bars are required")

    features: list[list[float]] = []
    targets: list[int] = []

    for current_bar, next_bar in pairwise(bars):
        features.append(market_bar_features(current_bar))
        targets.append(int(next_bar.close > current_bar.close))

    return features, targets