from decimal import Decimal

from backtest.events import MarketEvent
from exchange.order import Order, OrderType, Side
from strategies.base import Strategy


class MovingAverageStrategy(Strategy):
    def __init__(
        self,
        symbol: str,
        quantity: int,
        short_window: int = 2,
        long_window: int = 3,
        order_id: str = "MA-CROSS",
    ) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if short_window <= 0:
            raise ValueError("short_window must be positive")
        if long_window <= short_window:
            raise ValueError("long_window must exceed short_window")

        self.symbol = symbol.upper()
        self.quantity = quantity
        self.short_window = short_window
        self.long_window = long_window
        self.order_id = order_id
        self._prices: list[Decimal] = []
        self._in_position = False
        self._signal_count = 0

    def on_market_event(self, event: MarketEvent) -> list[Order]:
        if event.symbol.upper() != self.symbol or event.last_price is None:
            return []

        self._prices.append(event.last_price)

        if len(self._prices) < self.long_window:
            return []

        short_average = sum(
            self._prices[-self.short_window:],
            Decimal(0),
        ) / Decimal(self.short_window)

        long_average = sum(
            self._prices[-self.long_window:],
            Decimal(0),
        ) / Decimal(self.long_window)

        if short_average > long_average and not self._in_position:
            self._in_position = True
            return [self._create_order(event, Side.BUY)]

        if short_average < long_average and self._in_position:
            self._in_position = False
            return [self._create_order(event, Side.SELL)]

        return []

    def _create_order(self, event: MarketEvent, side: Side) -> Order:
        self._signal_count += 1

        return Order(
            order_id=f"{self.order_id}-{self._signal_count}",
            symbol=event.symbol,
            side=side,
            order_type=OrderType.LIMIT,
            quantity=self.quantity,
            price=event.last_price,
        )