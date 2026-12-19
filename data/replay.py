from collections.abc import Iterable, Iterator

from backtest.events import MarketEvent

from .market_data import MarketBar


def market_bar_to_event(bar: MarketBar) -> MarketEvent:
    """Convert one OHLCV bar into a backtest market event."""
    return MarketEvent(
        timestamp=bar.timestamp,
        symbol=bar.symbol,
        ask=bar.close,
        last_price=bar.close,
    )


def market_bars_to_events(
    bars: Iterable[MarketBar],
) -> Iterator[MarketEvent]:
    """Convert market bars into events while preserving their order."""
    for bar in bars:
        yield market_bar_to_event(bar)