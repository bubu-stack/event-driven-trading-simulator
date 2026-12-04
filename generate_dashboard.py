from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from backtest.dashboard import build_evaluation_report, write_html
from backtest.engine import BacktestEngine
from backtest.events import MarketEvent
from exchange.exchange import Exchange
from exchange.matching_engine import MatchingEngine
from exchange.order import Order, OrderType, Side
from exchange.order_book import LimitOrderBook
from risk.account import Account
from risk.risk_manager import RiskManager
from strategies.buy_and_hold import BuyAndHoldStrategy


def main() -> None:
    order_book = LimitOrderBook(symbol="AAPL")
    matching_engine = MatchingEngine(order_book)
    risk_manager = RiskManager()
    exchange = Exchange(
        order_book=order_book,
        matching_engine=matching_engine,
        risk_manager=risk_manager,
    )

    buyer_account = Account(
        cash_balance=Decimal(10000),
    )

    seller_account = Account(
        cash_balance=Decimal(0),
        positions={"AAPL": 10},
    )

    sell_order = Order(
        order_id="SELL-001",
        symbol="AAPL",
        side=Side.SELL,
        order_type=OrderType.LIMIT,
        quantity=10,
        price=Decimal(100),
    )

    exchange.submit_order(sell_order, seller_account)

    strategy = BuyAndHoldStrategy(
        symbol="AAPL",
        quantity=10,
    )

    engine = BacktestEngine(
        exchange=exchange,
        account=buyer_account,
        strategy=strategy,
    )

    events = (
        MarketEvent(
            timestamp=datetime(
                2026,
                1,
                1,
                tzinfo=timezone.utc,
            ),
            symbol="AAPL",
            bid=Decimal(99),
            ask=Decimal(101),
        ),
    )

    result = engine.run_with_summary(
        events=events,
        initial_cash=Decimal(10000),
        marks={"AAPL": Decimal(101)},
    )

    report = build_evaluation_report(result)
    output_path = Path("evaluation.html")
    write_html(report, output_path)

    print(f"Dashboard written to: {output_path.resolve()}")


if __name__ == "__main__":
    main()