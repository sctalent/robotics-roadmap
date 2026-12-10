#include <array>
#include <iostream>

int main() {
    const std::array<int, 4> counts{300, 550, 550, 500};
    for (std::size_t i = 1; i < counts.size(); ++i) {
        const double metres = (counts[i] - counts[i - 1]) * 0.20 / 100;
        std::cout << metres << '\n';
    }
}
