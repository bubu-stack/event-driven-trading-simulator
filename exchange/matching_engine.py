from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from exchange.order import Order, OrderStatus, OrderType, Side
from exchange.order_book import LimitOrderBook
from risk.latency import FixedLatencyModel, LatencyModel
from risk.slippage import PercentageSlippageModel, SlippageModel


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class Trade:
    trade_id: str
    symbol: str
    buy_order_id: str
    sell_order_id: str
    quantity: int
    price: Decimal
    timestamp: datetime = field(default_factory=_utc_now)

    def __post_init__(self) -> None:
        if not self.trade_id.strip():
            raise ValueError("Trade ID must not be empty.")

        if not self.symbol.strip():
            raise ValueError("Trade symbol must not be empty.")

        if not self.buy_order_id.strip():
            raise ValueError("Buy order ID must not be empty.")

        if not self.sell_order_id.strip():
            raise ValueError("Sell order ID must not be empty.")

        if self.quantity <= 0:
            raise ValueError("Trade quantity must be greater than zero.")

        if self.price <= 0:
            raise ValueError("Trade price must be greater than zero.")

        if self.timestamp.tzinfo is None:
            raise ValueError("Trade timestamp must be timezone-aware.")

        object.__setattr__(self, "trade_id", self.trade_id.strip())
        object.__setattr__(self, "symbol", self.symbol.strip().upper())
        object.__setattr__(self, "buy_order_id", self.buy_order_id.strip())
        object.__setattr__(self, "sell_order_id", self.sell_order_id.strip())


class MatchingEngine:
    def __init__(
            self,
            book: LimitOrderBook,
            slippage_model: SlippageModel | None = None,
            latency_model: LatencyModel | None = None,
    ) -> None:
        self.book = book
        self.slippage_model = (
            slippage_model
            if slippage_model is not None
            else PercentageSlippageModel()
        )
        self.latency_model = (
            latency_model
            if latency_model is not None
            else FixedLatencyModel()
        )
        self._trade_number = 1

    def process_order(self, incoming_order: Order) -> tuple[Trade, ...]:
        if incoming_order.order_type is not OrderType.LIMIT:
            raise ValueError("Only limit orders are supported at this stage.")

        if incoming_order.status is not OrderStatus.NEW:
            raise ValueError("Only new orders can be submitted for matching.")

        if incoming_order.symbol != self.book.symbol:
            raise ValueError("Order symbol does not match the book symbol.")

        trades: list[Trade] = []

        while incoming_order.remaining_quantity > 0:
            resting_order = self._best_opposite_order(incoming_order)

            if resting_order is None:
                break

            if not self._prices_cross(incoming_order, resting_order):
                break

            execution_quantity = min(
                incoming_order.remaining_quantity,
                resting_order.remaining_quantity,
            )

            reference_price = resting_order.price

            if reference_price is None:
                break

            execution_price = self.slippage_model.adjust_price(
                side=incoming_order.side,
                price=reference_price,
            )

            if incoming_order.price is None:
                break

            if incoming_order.side is Side.BUY:
                if execution_price > incoming_order.price:
                    break
            else:
                if execution_price < incoming_order.price:
                    break

            incoming_order.record_fill(execution_quantity)
            resting_order.record_fill(execution_quantity)

            trades.append(
                Trade(
                    trade_id=f"TRD-{self._trade_number:03d}",
                    symbol=incoming_order.symbol,
                    buy_order_id=(
                        incoming_order.order_id
                        if incoming_order.side is Side.BUY
                        else resting_order.order_id
                    ),
                    sell_order_id=(
                        incoming_order.order_id
                        if incoming_order.side is Side.SELL
                        else resting_order.order_id
                    ),
                    quantity=execution_quantity,
                    price=execution_price,
                    timestamp=self.latency_model.execution_timestamp(
                    now=_utc_now(),
                )
            )
            )

            self._trade_number += 1

            if resting_order.status is OrderStatus.FILLED:
                self.book.remove_filled_order(resting_order.order_id)

        if incoming_order.remaining_quantity > 0:
            self.book.add_order(incoming_order)

        return tuple(trades)

    def _best_opposite_order(self, incoming_order: Order) -> Order | None:
        levels = (
            self.book.ask_levels
            if incoming_order.side is Side.BUY
            else self.book.bid_levels
        )

        for level in levels:
            order = level.peek()

            if order is not None:
                return order

        return None

    def _prices_cross(
        self,
        incoming_order: Order,
        resting_order: Order,
    ) -> bool:
        if incoming_order.price is None or resting_order.price is None:
            return False

        if incoming_order.side is Side.BUY:
            return incoming_order.price >= resting_order.price

        return incoming_order.price <= resting_order.price