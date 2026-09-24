# Event-Driven Trading Simulator

A Python-based electronic market simulator under development. Stage 1
implements a validated order lifecycle, while later stages will introduce
order-book execution, trading strategies, risk controls and performance
evaluation.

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
├── risk/
├── strategies/
├── tests/
│   └── test_order.py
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

Stage 1 currently contains 17 passing tests covering order creation,
validation, fills, remaining quantities, status transitions and cancellation.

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