from datetime import datetime, timedelta, timezone

import pytest

from risk.latency import FixedLatencyModel


def test_fixed_latency_advances_execution_timestamp() -> None:
    timestamp = datetime(
        2026,
        1,
        1,
        tzinfo=timezone.utc,
    )
    model = FixedLatencyModel(
        latency=timedelta(milliseconds=25),
    )

    result = model.execution_timestamp(now=timestamp)

    assert result == timestamp + timedelta(milliseconds=25)


def test_zero_latency_preserves_timestamp() -> None:
    timestamp = datetime(
        2026,
        1,
        1,
        tzinfo=timezone.utc,
    )
    model = FixedLatencyModel()

    assert model.execution_timestamp(now=timestamp) == timestamp


def test_negative_latency_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Latency cannot be negative.",
    ):
        FixedLatencyModel(
            latency=timedelta(milliseconds=-1),
        )


def test_naive_timestamp_is_rejected() -> None:
    model = FixedLatencyModel(
        latency=timedelta(milliseconds=25),
    )

    with pytest.raises(
        ValueError,
        match="Latency timestamp must be timezone-aware.",
    ):
        model.execution_timestamp(
            now=datetime(
                2026,
                1,
                1,
                tzinfo=timezone.utc,
            ).replace(tzinfo=None),
        )