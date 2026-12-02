# Event-Driven Trading Simulator

A Python-based electronic market simulator under development. Stage 1
implements a validated order lifecycle, while Stage 2 adds a limit order book
with price levels, FIFO queues, order cancellation and market-depth snapshots.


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

## Order lifecycle

An order begins with the `NEW` status.

A partial execution changes it to `PARTIALLY_FILLED`. When the full quantity
has executed, it becomes `FILLED`. A new or partially filled order may also be
cancelled, causing it to become `CANCELLED`.

## Project structure

```text
Hedge/
├── backtest/
├── exchange/
│   └── order.py
│   └── order_book.py
├── risk/
├── strategies/
├── tests/
│   └── test_order.py
│   └── test_order_book.py
├── main.py
└── README.md
```


## Requirements

- Python 3.13
- pytest
- Ruff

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

The project currently contains 41 passing tests:

- 17 tests covering the Stage 1 order lifecycle
- 24 tests covering the Stage 2 limit order book and market-depth snapshots


## Planned development

- Stage 2: Limit order book
- Stage 3: Price-time-priority matching engine
- Stage 4: Pre-trade risk controls
- Stage 5: Event-driven strategies and backtesting
- Stage 6: Evaluation dashboard
- Stage 7: Fees, slippage, latency and realistic execution
- Stage 8: Optional C++ performance extension
- Stage 9: Optional data or machine-learning extension

## Disclaimer

This project is an educational trading-system simulation. It is not financial
advice and is not intended for live trading.