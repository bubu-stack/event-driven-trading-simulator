from collections.abc import Mapping
from csv import DictReader
from datetime import datetime
from decimal import Decimal
from itertools import pairwise
from pathlib import Path

from .market_data import MarketBar

_REQUIRED_COLUMNS = (
    "timestamp",
    "symbol",
    "open",
    "high",
    "low",
    "close",
    "volume",
)


def _required(row: Mapping[str, str | None], column: str) -> str:
    value = row.get(column)

    if value is None or not value.strip():
        raise ValueError(f"{column} must not be empty")

    return value.strip()


def load_market_bars(path: str | Path) -> list[MarketBar]:
    bars: list[MarketBar] = []

    with Path(path).open(newline="", encoding="utf-8") as file:
        reader = DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("CSV must include a header")

        missing = [
            column
            for column in _REQUIRED_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing:
            raise ValueError(
                f"CSV is missing required columns: {', '.join(missing)}"
            )

        for row_number, row in enumerate(reader, start=2):
            try:
                bar = MarketBar(
                    timestamp=datetime.fromisoformat(
                        _required(row, "timestamp")
                    ),
                    symbol=_required(row, "symbol").upper(),
                    open=Decimal(_required(row, "open")),
                    high=Decimal(_required(row, "high")),
                    low=Decimal(_required(row, "low")),
                    close=Decimal(_required(row, "close")),
                    volume=int(_required(row, "volume")),
                )
            except (ArithmeticError, TypeError, ValueError) as error:
                raise ValueError(
                    f"invalid market bar at CSV row {row_number}: {error}"
                ) from error

            bars.append(bar)

    for previous, current in pairwise(bars):
        if current.timestamp <= previous.timestamp:
            raise ValueError("timestamps must be strictly increasing")

    return bars