from exchange.matching_engine import MatchingEngine, Trade
from exchange.order import Order
from exchange.order_book import LimitOrderBook
from risk.account import Account
from risk.risk_manager import RiskManager


class Exchange:
    def __init__(
        self,
        order_book: LimitOrderBook,
        matching_engine: MatchingEngine,
        risk_manager: RiskManager,
    ) -> None:
        self._order_book = order_book
        self._matching_engine = matching_engine
        self._risk_manager = risk_manager

    def submit_order(
        self,
        order: Order,
        account: Account,
    ) -> tuple[Trade, ...]:
        self._risk_manager.accept_order(order, account)

        try:
            trades = self._matching_engine.process_order(order)
        except Exception:
            self._risk_manager.release_order(order.order_id)
            raise

        for trade in trades:
            self._risk_manager.settle_trade(trade)

        return trades

    def cancel_order(self, order_id: str) -> Order:
        cancelled_order = self._order_book.cancel_order(order_id)

        self._risk_manager.release_order(order_id)

        return cancelled_order