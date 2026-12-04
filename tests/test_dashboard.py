from decimal import Decimal

from backtest.dashboard import (
    build_evaluation_report,
    render_html,
    write_html,
)
from backtest.engine import BacktestResult
from backtest.metrics import PortfolioSummary


def make_result() -> BacktestResult:
    return BacktestResult(
        trades=(),
        portfolio_summary=PortfolioSummary(
            initial_cash=Decimal(10000),
            cash_balance=Decimal(9500),
            reserved_cash=Decimal(100),
            available_cash=Decimal(9400),
            holdings_value=Decimal(600),
            equity=Decimal(10100),
            positions={"AAPL": 5},
            return_fraction=Decimal("0.01"),
        ),
    )


def test_build_evaluation_report() -> None:
    report = build_evaluation_report(make_result())

    assert report.trade_summary.trade_count == 0
    assert report.trade_summary.total_quantity == 0
    assert report.trade_summary.total_notional == Decimal(0)
    assert report.portfolio_summary.equity == Decimal(10100)


def test_render_html_contains_evaluation_values() -> None:
    report = build_evaluation_report(make_result())

    html = render_html(report)

    assert "Backtest Evaluation" in html
    assert "10,100.00" in html
    assert "1.00%" in html
    assert "AAPL" in html
    assert "5" in html


def test_write_html_creates_file(tmp_path) -> None:
    report = build_evaluation_report(make_result())
    output_path = tmp_path / "evaluation.html"

    write_html(report, output_path)

    assert output_path.exists()
    assert "Backtest Evaluation" in output_path.read_text(
        encoding="utf-8",
    )