from dataclasses import dataclass, field
from decimal import Decimal

from exchange.order import Order, OrderStatus, OrderType, Side
from risk.fees import FeeModel, PercentageFeeModel


@dataclass
class Account:
    cash_balance: Decimal
    positions: dict[str, int] = field(default_factory=dict)
    fee_model: FeeModel = field(default_factory=PercentageFeeModel)
    fees_paid: Decimal = Decimal(0)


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

        if self.fees_paid < 0:
            raise ValueError("Fees paid cannot be negative.")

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

            estimated_fee = self.fee_model.calculate(
                side=order.side,
                price=order.price,
                quantity=quantity,
            )

            required_cash = order.price * quantity + estimated_fee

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

    def settle_fill(
        self,
        order: Order,
        execution_price: Decimal,
        quantity: int,
    ) -> None:
        if quantity <= 0:
            raise ValueError("Fill quantity must be positive.")

        if execution_price <= 0:
            raise ValueError("Execution price must be positive.")

        if order.price is None:
            raise ValueError("Limit order must have a price.")

        if order.side is Side.BUY:
            reserved_cash = self._cash_reservations.get(order.order_id)

            if reserved_cash is None:
                raise ValueError("Buy order has no cash reservation.")

            if execution_price > order.price:
                raise ValueError(
                    "Buy execution price cannot exceed the limit price."
                )

            reserved_fee = self.fee_model.calculate(
                side=order.side,
                price=order.price,
                quantity=quantity,
            )

            reserved_for_fill = order.price * quantity + reserved_fee

            if reserved_for_fill > reserved_cash:
                raise ValueError(
                    "Fill quantity exceeds the reserved buy quantity."
                )

            fee = self.fee_model.calculate(
                side=order.side,
                price=execution_price,
                quantity=quantity,
            )

            actual_cost = execution_price * quantity + fee

            self.cash_balance -= actual_cost
            self.fees_paid += fee
            self.positions[order.symbol] = (
                self.position(order.symbol) + quantity
            )

            remaining_reserved_cash = reserved_cash - reserved_for_fill

            if remaining_reserved_cash == Decimal(0):
                del self._cash_reservations[order.order_id]
            else:
                self._cash_reservations[order.order_id] = (
                    remaining_reserved_cash
                )

            return

        reserved_position = self._sell_reservations.get(order.order_id)

        if reserved_position is None:
            raise ValueError("Sell order has no position reservation.")

        reserved_symbol, reserved_quantity = reserved_position

        if reserved_symbol != order.symbol:
            raise ValueError("Reserved symbol does not match the order.")

        if execution_price < order.price:
            raise ValueError(
                "Sell execution price cannot be below the limit price."
            )

        if quantity > reserved_quantity:
            raise ValueError(
                "Fill quantity exceeds the reserved sell quantity."
            )

        if quantity > self.position(order.symbol):
            raise ValueError("Fill quantity exceeds the current position.")

        fee = self.fee_model.calculate(
            side=order.side,
            price=execution_price,
            quantity=quantity,
        )

        actual_proceeds = execution_price * quantity - fee

        self.positions[order.symbol] = (
            self.position(order.symbol) - quantity
        )
        self.cash_balance += actual_proceeds
        self.fees_paid += fee

        remaining_reserved_quantity = reserved_quantity - quantity

        if remaining_reserved_quantity == 0:
            del self._sell_reservations[order.order_id]
        else:
            self._sell_reservations[order.order_id] = (
                order.symbol,
                remaining_reserved_quantity,
            )