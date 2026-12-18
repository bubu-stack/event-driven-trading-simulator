from collections.abc import Iterable

from data.market_data import MarketBar


def market_bar_features(bar: MarketBar) -> list[float]:
    """Convert one market bar into numerical ML features."""
    return [
        float((bar.close - bar.open) / bar.open),
        float((bar.high - bar.low) / bar.open),
        float(bar.volume),
    ]


def market_bars_to_features(
    bars: Iterable[MarketBar],
) -> list[list[float]]:
    """Convert multiple market bars while preserving their order."""
    return [market_bar_features(bar) for bar in bars]