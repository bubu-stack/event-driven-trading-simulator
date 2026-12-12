from ctypes import CDLL, POINTER, c_int
from pathlib import Path
from statistics import mean
from time import perf_counter

COUNT = 100_000
REPEATS = 5


def create_orders() -> tuple[list[int], list[int], list[int], list[int]]:
    buy_prices = [101 if i % 2 == 0 else 99 for i in range(COUNT)]
    buy_quantities = [1 + i % 10 for i in range(COUNT)]
    sell_prices = [100 if i % 3 == 0 else 106 for i in range(COUNT)]
    sell_quantities = [1 + (i * 3) % 10 for i in range(COUNT)]

    return buy_prices, buy_quantities, sell_prices, sell_quantities


def python_match(
    buy_prices: list[int],
    buy_quantities: list[int],
    sell_prices: list[int],
    sell_quantities: list[int],
) -> int:
    total_filled = 0

    for buy_price, buy_quantity, sell_price, sell_quantity in zip(
        buy_prices,
        buy_quantities,
        sell_prices,
        sell_quantities,
    ):
        if buy_price >= sell_price:
            total_filled += min(buy_quantity, sell_quantity)

    return total_filled


def main() -> None:
    orders = create_orders()
    buy_prices, buy_quantities, sell_prices, sell_quantities = orders

    dll_path = Path(__file__).resolve().parents[1] / "cpp" / "matching_core.dll"
    core = CDLL(str(dll_path))

    core.match_batch.argtypes = [
        POINTER(c_int),
        POINTER(c_int),
        POINTER(c_int),
        POINTER(c_int),
        c_int,
    ]
    core.match_batch.restype = c_int

    int_array = c_int * COUNT

    cpp_buy_prices = int_array(*buy_prices)
    cpp_buy_quantities = int_array(*buy_quantities)
    cpp_sell_prices = int_array(*sell_prices)
    cpp_sell_quantities = int_array(*sell_quantities)

    expected_result = python_match(*orders)

    python_times = []
    for _ in range(REPEATS):
        start = perf_counter()
        python_result = python_match(*orders)
        python_times.append(perf_counter() - start)

    cpp_times = []
    for _ in range(REPEATS):
        start = perf_counter()
        cpp_result = core.match_batch(
            cpp_buy_prices,
            cpp_buy_quantities,
            cpp_sell_prices,
            cpp_sell_quantities,
            COUNT,
        )
        cpp_times.append(perf_counter() - start)

    if python_result != expected_result or cpp_result != expected_result:
        raise RuntimeError("Python and C++ results do not match")

    python_average = mean(python_times)
    cpp_average = mean(cpp_times)

    print(f"Orders processed: {COUNT:,}")
    print(f"Total quantity filled: {expected_result:,}")
    print(f"Python average time: {python_average:.6f} seconds")
    print(f"C++ average time: {cpp_average:.6f} seconds")
    print(f"Speedup: {python_average / cpp_average:.2f}x")


if __name__ == "__main__":
    main()