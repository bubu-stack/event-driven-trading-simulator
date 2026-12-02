from collections import deque
from dataclasses import dataclass, field
from decimal import Decimal

from exchange.order import Order, OrderStatus, OrderType, Side


@dataclass
class PriceLevel:
    price: Decimal
    _orders: deque[Order] = field(
        default_factory=deque,
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        if self.price <= 0:
            raise ValueError("Price level must be greater than zero.")

    @property
    def orders(self) -> tuple[Order, ...]:
        return tuple(self._orders)

    @property
    def order_count(self) -> int:
        return len(self._orders)

    @property
    def total_quantity(self) -> int:
        return sum(order.remaining_quantity for order in self._orders)

    @property
    def is_empty(self) -> bool:
        return not self._orders

    def add_order(self, order: Order) -> None:
        if order.order_type is not OrderType.LIMIT:
            raise ValueError("Only limit orders can rest at a price level.")

        if order.price != self.price:
            raise ValueError("Order price does not match the price level.")

        if order.status not in {
            OrderStatus.NEW,
            OrderStatus.PARTIALLY_FILLED,
        }:
            raise ValueError("Only active orders can rest at a price level.")

        self._orders.append(order)

    def remove_order(self, order_id: str) -> Order:
        for order in self._orders:
            if order.order_id == order_id:
                self._orders.remove(order)
                return order

        raise ValueError(
            f"Order ID {order_id} is not present at price level."
        )

    def peek(self) -> Order | None:
        if not self._orders:
            return None

        return self._orders[0]

@dataclass(frozen=True)
class DepthLevel:
    price: Decimal
    quantity: int
    order_count: int

@dataclass
class LimitOrderBook:
    symbol: str
    _bids: dict[Decimal, PriceLevel] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )
    _asks: dict[Decimal, PriceLevel] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )
    _orders: dict[str, Order] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )
    _order_locations: dict[str, tuple[Side, Decimal]] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self.symbol = self.symbol.strip().upper()

        if not self.symbol:
            raise ValueError("Order-book symbol must not be empty.")

    @property
    def bid_levels(self) -> tuple[PriceLevel, ...]:
        prices = sorted(self._bids, reverse=True)
        return tuple(self._bids[price] for price in prices)

    @property
    def depth_snapshot(self) -> dict[str, tuple[DepthLevel, ...]]:
        return {
            "bids": tuple(
                DepthLevel(
                    price=level.price,
                    quantity=level.total_quantity,
                    order_count=level.order_count,
                )
                for level in self.bid_levels
            ),
            "asks": tuple(
                DepthLevel(
                    price=level.price,
                    quantity=level.total_quantity,
                    order_count=level.order_count,
                )
                for level in self.ask_levels
            ),
        }

    @property
    def ask_levels(self) -> tuple[PriceLevel, ...]:
        prices = sorted(self._asks)
        return tuple(self._asks[price] for price in prices)

    @property
    def best_bid(self) -> PriceLevel | None:
        if not self._bids:
            return None

        return self._bids[max(self._bids)]

    @property
    def best_ask(self) -> PriceLevel | None:
        if not self._asks:
            return None

        return self._asks[min(self._asks)]

    @property
    def spread(self) -> Decimal | None:
        if self.best_bid is None or self.best_ask is None:
            return None

        return self.best_ask.price - self.best_bid.price

    @property
    def order_count(self) -> int:
        return len(self._orders)

    def add_order(self, order: Order) -> None:
        if order.order_id in self._orders:
            raise ValueError(
                f"Order ID {order.order_id} already exists in the order book."
            )

        if order.symbol != self.symbol:
            raise ValueError(
                f"Order symbol {order.symbol} does not match "
                f"order-book symbol {self.symbol}."
            )

        if order.order_type is not OrderType.LIMIT:
            raise ValueError("Only limit orders can rest in the order book.")

        if order.price is None:
            raise ValueError("A resting limit order must have a price.")

        levels = self._bids if order.side is Side.BUY else self._asks
        level = levels.get(order.price)

        if level is None:
            level = PriceLevel(price=order.price)
            levels[order.price] = level

        level.add_order(order)

        self._orders[order.order_id] = order
        self._order_locations[order.order_id] = (
            order.side,
            order.price,
        )

    def cancel_order(self, order_id: str) -> Order:
        order = self._orders.get(order_id)

        if order is None:
            raise ValueError(
                f"Order ID {order_id} is not active in the order book."
            )

        side, price = self._order_locations[order_id]
        levels = self._bids if side is Side.BUY else self._asks
        level = levels[price]

        order.cancel()
        level.remove_order(order_id)

        del self._orders[order_id]
        del self._order_locations[order_id]

        if level.is_empty:
            del levels[price]

        return order

    def remove_filled_order(self, order_id: str) -> Order:
        order = self._orders.get(order_id)

        if order is None:
            raise ValueError(f"Order ID {order_id} is not present in the book.")

        if order.status is not OrderStatus.FILLED:
            raise ValueError("Only filled orders can be removed this way.")

        side, price = self._order_locations.pop(order_id)
        levels = self._bids if side is Side.BUY else self._asks
        level = levels[price]

        level.remove_order(order_id)

        if level.is_empty:
            del levels[price]

        del self._orders[order_id]

        return order