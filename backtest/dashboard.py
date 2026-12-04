from dataclasses import dataclass
from decimal import Decimal
from html import escape
from pathlib import Path

from backtest.engine import BacktestResult
from backtest.metrics import (
    PortfolioSummary,
    TradeSummary,
    summarise_trades,
)


@dataclass(frozen=True, slots=True)
class EvaluationReport:
    trade_summary: TradeSummary
    portfolio_summary: PortfolioSummary


def build_evaluation_report(result: BacktestResult) -> EvaluationReport:
    return EvaluationReport(
        trade_summary=summarise_trades(result.trades),
        portfolio_summary=result.portfolio_summary,
    )


def _format_decimal(value: Decimal | None) -> str:
    if value is None:
        return "—"

    return f"{value:,.2f}"


def _metric_card(label: str, value: str) -> str:
    return (
        '<div class="metric-card">'
        f"<span>{escape(label)}</span>"
        f"<strong>{escape(value)}</strong>"
        "</div>"
    )


def _position_rows(positions: dict[str, int]) -> str:
    if not positions:
        return '<tr><td colspan="2">No open positions</td></tr>'

    return "".join(
        "<tr>"
        f"<td>{escape(symbol)}</td>"
        f"<td>{quantity:,}</td>"
        "</tr>"
        for symbol, quantity in sorted(positions.items())
    )


def render_html(report: EvaluationReport) -> str:
    trades = report.trade_summary
    portfolio = report.portfolio_summary

    metrics = "".join(
        (
            _metric_card("Trades", f"{trades.trade_count:,}"),
            _metric_card("Executed quantity", f"{trades.total_quantity:,}"),
            _metric_card(
                "Average price",
                _format_decimal(trades.average_price),
            ),
            _metric_card(
                "Portfolio equity",
                _format_decimal(portfolio.equity),
            ),
            _metric_card(
                "Return",
                f"{portfolio.return_percent:,.2f}%",
            ),
        )
    )

    styles = """
        :root {
            color-scheme: dark;
            font-family: Arial, sans-serif;
            background: #101827;
            color: #e5e7eb;
        }

        body {
            margin: 0;
        }

        .container {
            max-width: 1100px;
            margin: 0 auto;
            padding: 40px 24px;
        }

        .subtitle {
            color: #9ca3af;
        }

        .metrics {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 16px;
            margin: 28px 0;
        }

        .metric-card,
        .panel {
            background: #1f2937;
            border: 1px solid #374151;
            border-radius: 12px;
            padding: 20px;
        }

        .metric-card span {
            display: block;
            color: #9ca3af;
            margin-bottom: 10px;
        }

        .metric-card strong {
            font-size: 1.5rem;
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th,
        td {
            text-align: left;
            padding: 10px 0;
            border-bottom: 1px solid #374151;
        }

        th {
            color: #9ca3af;
        }
    """

    return f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Backtest Evaluation</title>
    <style>{styles}</style>
</head>
<body>
    <main class="container">
        <h1>Backtest Evaluation</h1>
        <p class="subtitle">
            Summary of executed trades and portfolio state.
        </p>

        <section class="metrics">
            {metrics}
        </section>

        <section class="grid">
            <div class="panel">
                <h2>Portfolio</h2>
                <table>
                    <tr>
                        <th>Initial cash</th>
                        <td>{_format_decimal(portfolio.initial_cash)}</td>
                    </tr>
                    <tr>
                        <th>Cash balance</th>
                        <td>{_format_decimal(portfolio.cash_balance)}</td>
                    </tr>
                    <tr>
                        <th>Reserved cash</th>
                        <td>{_format_decimal(portfolio.reserved_cash)}</td>
                    </tr>
                    <tr>
                        <th>Available cash</th>
                        <td>{_format_decimal(portfolio.available_cash)}</td>
                    </tr>
                    <tr>
                        <th>Holdings value</th>
                        <td>{_format_decimal(portfolio.holdings_value)}</td>
                    </tr>
                </table>
            </div>

            <div class="panel">
                <h2>Positions</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Symbol</th>
                            <th>Quantity</th>
                        </tr>
                    </thead>
                    <tbody>
                        {_position_rows(portfolio.positions)}
                    </tbody>
                </table>
            </div>
        </section>
    </main>
</body>
</html>
"""


def write_html(
    report: EvaluationReport,
    output_path: str | Path,
) -> None:
    Path(output_path).write_text(
        render_html(report),
        encoding="utf-8",
    )