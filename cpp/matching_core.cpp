#include <algorithm>

extern "C" __declspec(dllexport)
int match_batch(
    const int* buy_prices,
    const int* buy_quantities,
    const int* sell_prices,
    const int* sell_quantities,
    int count
) {
    if (count < 0 ||
        buy_prices == nullptr ||
        buy_quantities == nullptr ||
        sell_prices == nullptr ||
        sell_quantities == nullptr) {
        return -1;
    }

    int total_filled = 0;

    for (int i = 0; i < count; ++i) {
        if (buy_prices[i] >= sell_prices[i]) {
            total_filled += std::min(
                buy_quantities[i],
                sell_quantities[i]
            );
        }
    }

    return total_filled;
}