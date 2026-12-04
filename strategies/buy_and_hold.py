from backtest.events import MarketEvent
from exchange.order import Order, OrderType, Side
from strategies.base import Strategy


class BuyAndHoldStrategy(Strategy):
    def __init__(
        self,
        symbol: str,
        quantity: int,
        order_id: str = "BUY-HOLD-001",
    ) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        self.symbol = symbol.upper()
        self.quantity = quantity
        self.order_id = order_id
        self._submitted = False

    def on_market_event(self, event: MarketEvent) -> list[Order]:
        if self._submitted:
            return []

        if event.symbol != self.symbol or event.ask is None:
            return []

        self._submitted = True

        return [
            Order(
                order_id=self.order_id,
                symbol=event.symbol,
                side=Side.BUY,
                order_type=OrderType.LIMIT,
                quantity=self.quantity,
                price=event.ask,
            )
        ]