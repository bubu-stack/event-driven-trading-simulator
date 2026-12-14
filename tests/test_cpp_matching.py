from ctypes import CDLL, POINTER, c_int
from pathlib import Path

import pytest

DLL_PATH = (
    Path(__file__).resolve().parents[1]
    / "cpp"
    / "matching_core.dll"
)

pytestmark = pytest.mark.skipif(
    not DLL_PATH.exists(),
    reason="Build cpp/matching_core.dll before running C++ tests",
)


@pytest.fixture
def core():
    library = CDLL(str(DLL_PATH))
    library.match_batch.argtypes = [
        POINTER(c_int),
        POINTER(c_int),
        POINTER(c_int),
        POINTER(c_int),
        c_int,
    ]
    library.match_batch.restype = c_int
    return library


def run_match(core, buy_prices, buy_quantities, sell_prices, sell_quantities):
    count = len(buy_prices)
    int_array = c_int * count

    return core.match_batch(
        int_array(*buy_prices),
        int_array(*buy_quantities),
        int_array(*sell_prices),
        int_array(*sell_quantities),
        count,
    )


def test_partial_and_multiple_matches(core):
    result = run_match(
        core,
        [101, 99, 105],
        [4, 7, 2],
        [100, 98, 106],
        [3, 5, 8],
    )

    assert result == 8


def test_non_crossing_orders_do_not_fill(core):
    result = run_match(
        core,
        [99, 100],
        [5, 5],
        [100, 101],
        [5, 5],
    )

    assert result == 0


def test_exact_matches_fill_correctly(core):
    result = run_match(
        core,
        [100, 101],
        [4, 6],
        [100, 101],
        [4, 2],
    )

    assert result == 6