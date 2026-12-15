# Event-Driven Trading Simulator

A Python-based electronic market simulator under development. Stage 1 implements
a validated order lifecycle, Stage 2 adds a limit order book with price levels
and market-depth snapshots, and Stage 3 adds price-time-priority matching and
trade records. Stage 4 adds pre-trade risk controls, portfolio accounting and
immediate trade settlement. Stage 5 adds event-driven market events, reusable
trading strategies, backtesting and portfolio-performance metrics. Stage 6 adds
a read-only evaluation dashboard with a self-contained HTML report. Stage 7 adds
configurable trading fees, execution slippage and latency-aware trade timestamps.
Stage 8 adds an optional C++ matching hot path, a Python `ctypes` bridge,
performance benchmarking and parity tests.

## Project objective

This project is being developed to explore the software-engineering principles
behind electronic trading systems. The focus is on correctness, testing,
realistic execution behaviour and risk control rather than claiming profitable
stock-price predictions.

## Current progress

### Stage 0: Project setup

- Created a Python virtual environment
- Organised the project into separate packages
- Configured Git version control
- Added pytest for automated testing
- Added Ruff for code-quality checking

### Stage 1: Order model

- Buy and sell order sides
- Limit and market order types
- Order-status tracking
- Accurate monetary values using `Decimal`
- UTC order timestamps
- Input validation
- Symbol normalisation
- Partial and complete fills
- Remaining-quantity calculation
- Order cancellation
- Protection against invalid order transitions
- Automated unit tests

### Stage 2: Limit order book

- Price-level organisation for bids and asks
- FIFO order queues at each price
- Highest bid and lowest ask tracking
- Spread calculation
- Order lookup and cancellation by order ID
- Duplicate order-ID protection
- Symbol consistency validation
- Aggregated market-depth snapshots
- Remaining-quantity-aware depth calculation
- Automated unit tests

### Stage 3: Matching engine

- Trade-record creation
- Limit-order crossing logic
- Execution at the resting order's price
- Price priority across different levels
- FIFO priority at the same price
- Partial fills across multiple resting orders
- Removal of fully filled resting orders
- Placement of unfilled limit-order remainder into the book
- Automated unit tests

### Stage 4: Risk controls and portfolio accounting

- Account cash-balance tracking
- Position and holdings tracking
- Buy-order cash reservations
- Sell-order quantity reservations
- Immediate trade settlement
- Price-improvement release
- Reservation release after cancellation
- Risk validation before order matching
- Exchange-level integration of risk checks, matching and settlement
- Reservation rollback when matching fails
- Automated unit tests

### Stage 5: Event-driven strategies and backtesting

- Timestamped market-event model
- Strategy interface for generating orders
- Buy-and-hold strategy
- Event-driven backtest engine
- Chronological event processing
- Trade execution metrics
- Portfolio valuation and return metrics
- Combined backtest result with trades and portfolio summary
- Automated unit tests

### Stage 6: Evaluation dashboard

- Read-only dashboard for backtest results
- Self-contained HTML report
- Trade execution and portfolio metrics
- Portfolio equity, return, cash and holdings display
- Current position reporting
- Automated dashboard tests

### Stage 7: Fees, slippage, latency and realistic execution

- Configurable fee models
- Fee-aware cash reservations and settlement
- Configurable percentage-based execution slippage
- Limit-price protection during slippage-adjusted matching
- Configurable deterministic execution latency
- Latency-adjusted trade timestamps
- Automated unit and integration tests

### Stage 8: Optional C++ matching performance extension

- Added a standalone C++ matching hot path in `cpp/matching_core.cpp`.
- Added Python `ctypes` integration through `benchmarks/benchmark_cpp.py`.
- Added parity tests covering partial, exact, and non-crossing matches.
- On the local benchmark, C++ was approximately 63× faster than the equivalent Python loop for 100,000 primitive comparisons.
- This benchmark measures only the isolated matching calculation; the full Python `MatchingEngine` remains responsible for order objects, risk, fees, slippage, and latency.
- The generated DLL is intentionally ignored and must be built locally.

## Order lifecycle

An order begins with the `NEW` status.

A partial execution changes it to `PARTIALLY_FILLED`. When the full quantity
has executed, it becomes `FILLED`. A new or partially filled order may also be
cancelled, causing it to become `CANCELLED`.

## Matching behaviour
A buy limit order matches a sell order when the buy price is greater than or equal
to the best available ask. A sell limit order matches a buy order when the sell
price is less than or equal to the best available bid.
Trades execute at the resting order's price. Better prices are matched first,
followed by FIFO order priority when multiple orders have the same price.
If a limit order is only partially matched, its remaining quantity rests in the order book.

The matching engine itself only creates trades and updates order state.
Stage 4's risk and exchange layers manage cash balances, reservations, settlement
and cancellation releases. Trading fees, slippage and latency are implemented in Stage 7.

## Project structure

```text
Hedge/
├── backtest/
│   ├── __init__.py
│   ├── backtest/
│   ├── dashboard.py
│   ├── engine.py
│   ├── events.py
│   └── metrics.py
├── benchmarks/
│   └── benchmark_cpp.py
├── cpp/
│   └── matching_core.cpp
├── docs/
│   └── assets/
│       └── evaluation-dashboard.png
├── exchange/
│   ├── __init__.py
│   ├── exchange.py
│   ├── matching_engine.py
│   ├── order.py
│   └── order_book.py
├── risk/
│   ├── __init__.py
│   ├── account.py
│   ├── fees.py
│   ├── latency.py
│   ├── risk_manager.py
│   └── slippage.py
├── strategies/
│   ├── __init__.py
│   └── buy_and_hold.py
├── tests/
│   ├── __init__.py
│   ├── test_account.py
│   ├── test_backtest_engine.py
│   ├── test_cpp_matching.py
│   ├── test_dashboard.py
│   ├── test_events.py
│   ├── test_exchange.py
│   ├── test_fee_settlement.py
│   ├── test_fees.py
│   ├── test_latency.py
│   ├── test_latency_matching.py
│   ├── test_matching_engine.py
│   ├── test_metrics.py
│   ├── test_order.py
│   ├── test_order_book.py
│   ├── test_risk_manager.py
│   ├── test_slippage.py
│   ├── test_slippage_matching.py
│   └── test_strategy.py
├── generate_dashboard.py
├── main.py
└── README.md
```


## Requirements

- Python 3.13
- pytest
- Ruff
- C++17-capable compiler, such as MinGW g++

## Build the optional C++ extension

Build the local DLL with:

```powershell
g++ -shared -O3 -static-libgcc -static-libstdc++ `
    -o cpp\matching_core.dll `
    cpp\matching_core.cpp
```

Run the C++ benchmark with:

```powershell
python -m benchmarks.benchmark_cpp
```

## Run the demonstration

```bash
python main.py
```

## Run the tests

```bash
pytest -v
```

## Check code quality

```bash
ruff check .
```

## Test status

The project currently has 113 passing tests covering order validation, order-book
behaviour, price-time matching, FIFO priority, account balances, reservations,
fee-aware settlement, cancellation release, rollback, exchange integration, execution
slippage, latency-aware trade timestamps, event-driven backtesting, portfolio metrics,
dashboard rendering and C++ matching parity.

## Evaluation dashboard

Stage 6 adds a read-only evaluation layer that converts backtest results into a
self-contained HTML report.

The dashboard displays:

- executed trade count and quantity
- average execution price
- portfolio equity and return
- cash balance and reservations
- holdings value
- current positions

The dashboard is implemented in `backtest/dashboard.py`.

Generate the dashboard with:

```powershell
python generate_dashboard.py
```

![Backtest evaluation dashboard](docs/assets/evaluation-dashboard.png)

Automated dashboard tests are provided in `tests/test_dashboard.py`.

## Planned development

- Stage 9: Optional data or machine-learning extension

## Disclaimer

This project is an educational trading-system simulation. It is not financial
advice and is not intended for live trading.