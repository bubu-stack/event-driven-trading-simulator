from dataclasses import dataclass, field

from exchange.matching_engine import Trade
from exchange.order import Order
from risk.account import Account


@dataclass
class RiskManager:
    _accounts_by_order_id: dict[str, Account] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )
    _orders_by_id: dict[str, Order] = field(
        default_factory=dict,
        init=False,
        repr=False,
    )

    def accept_order(self, order: Order, account: Account) -> None:
        if order.order_id in self._orders_by_id:
            raise ValueError(
                f"Order ID {order.order_id} is already registered."
            )

        account.reserve_order(order)

        self._orders_by_id[order.order_id] = order
        self._accounts_by_order_id[order.order_id] = account

    def settle_trade(self, trade: Trade) -> None:
        buy_order = self._orders_by_id.get(trade.buy_order_id)
        sell_order = self._orders_by_id.get(trade.sell_order_id)

        if buy_order is None or sell_order is None:
            raise ValueError("Trade references an unknown order.")

        buyer_account = self._accounts_by_order_id[buy_order.order_id]
        seller_account = self._accounts_by_order_id[sell_order.order_id]

        buyer_account.settle_fill(
            order=buy_order,
            execution_price=trade.price,
            quantity=trade.quantity,
        )

        seller_account.settle_fill(
            order=sell_order,
            execution_price=trade.price,
            quantity=trade.quantity,
        )

    def release_order(self, order_id: str) -> None:
        account = self._accounts_by_order_id.get(order_id)

        if account is None:
            raise ValueError(
                f"Order ID {order_id} is not registered."
            )

        account.release_order(order_id)

        del self._accounts_by_order_id[order_id]
        del self._orders_by_id[order_id]