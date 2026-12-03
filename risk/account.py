from dataclasses import dataclass, field
from decimal import Decimal

from exchange.order import Order, OrderStatus, OrderType, Side


@dataclass
class Account:
    cash_balance: Decimal
    positions: dict[str, int] = field(default_factory=dict)

    _cash_reservations: dict[str, Decimal] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )
    _sell_reservations: dict[str, tuple[str, int]] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        if self.cash_balance < 0:
            raise ValueError("Cash balance cannot be negative.")

        if any(quantity < 0 for quantity in self.positions.values()):
            raise ValueError("Positions cannot be negative.")

    @property
    def reserved_cash(self) -> Decimal:
        return sum(self._cash_reservations.values(), Decimal(0))

    @property
    def available_cash(self) -> Decimal:
        return self.cash_balance - self.reserved_cash

    def position(self, symbol: str) -> int:
        return self.positions.get(symbol, 0)

    def reserved_position(self, symbol: str) -> int:
        return sum(
            quantity
            for reserved_symbol, quantity in self._sell_reservations.values()
            if reserved_symbol == symbol
        )

    def available_position(self, symbol: str) -> int:
        return self.position(symbol) - self.reserved_position(symbol)

    def reserve_order(self, order: Order) -> None:
        if order.order_type is not OrderType.LIMIT:
            raise ValueError("Only limit orders can be reserved.")

        if order.status not in {
            OrderStatus.NEW,
            OrderStatus.PARTIALLY_FILLED,
        }:
            raise ValueError("Only active orders can be reserved.")

        if order.order_id in self._cash_reservations:
            raise ValueError("Order already has a cash reservation.")

        if order.order_id in self._sell_reservations:
            raise ValueError("Order already has a quantity reservation.")

        quantity = order.remaining_quantity

        if order.side is Side.BUY:
            if order.price is None:
                raise ValueError("Limit buy order must have a price.")

            required_cash = order.price * quantity

            if required_cash > self.available_cash:
                raise ValueError("Insufficient available cash.")

            self._cash_reservations[order.order_id] = required_cash
            return

        available_quantity = self.available_position(order.symbol)

        if quantity > available_quantity:
            raise ValueError("Insufficient available position.")

        self._sell_reservations[order.order_id] = (
            order.symbol,
            quantity,
        )

    def release_order(self, order_id: str) -> None:
        if order_id in self._cash_reservations:
            del self._cash_reservations[order_id]
            return

        if order_id in self._sell_reservations:
            del self._sell_reservations[order_id]
            return

        raise ValueError(f"Order ID {order_id} has no reservation.")