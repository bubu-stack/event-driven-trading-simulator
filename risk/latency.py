from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol


class LatencyModel(Protocol):
    def execution_timestamp(self, *, now: datetime) -> datetime:
        ...


@dataclass(frozen=True)
class FixedLatencyModel:
    """Adds a fixed simulated delay to execution timestamps."""

    latency: timedelta = timedelta(0)

    def __post_init__(self) -> None:
        if self.latency < timedelta(0):
            raise ValueError("Latency cannot be negative.")

    def execution_timestamp(self, *, now: datetime) -> datetime:
        if now.tzinfo is None:
            raise ValueError(
                "Latency timestamp must be timezone-aware."
            )

        return now + self.latency