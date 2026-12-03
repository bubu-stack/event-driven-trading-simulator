from abc import ABC, abstractmethod

from backtest.events import MarketEvent
from exchange.order import Order


class Strategy(ABC):
    @abstractmethod
    def on_market_event(self, event: MarketEvent) -> list[Order]:
        """Return orders generated from the market event."""
        raise NotImplementedError