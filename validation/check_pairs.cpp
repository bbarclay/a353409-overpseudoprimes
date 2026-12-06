// Independently check the binary pairs (order << 32 | prime) used by stage 1.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

using Word = std::uint64_t;
using Small = std::uint32_t;

Small power_of_two(Small exponent, Small modulus) {
    Word v = 1, base = 2;
    for (; exponent; exponent >>= 1) {
        if (exponent & 1) v = v * base % modulus;
        base = base * base % modulus;
    }
    return v;
}

int main(int argc, char** argv) try {
    constexpr Small limit = 1'000'000'000;
    constexpr std::size_t count = 50'847'533;
    if (argc != 2) throw std::runtime_error("usage: check_pairs pairs.bin");
    std::ifstream source(argv[1], std::ios::binary);
    std::vector<Word> pairs(count);
    if (!source.read(reinterpret_cast<char*>(pairs.data()), count * sizeof(Word)) ||
        source.peek() != std::char_traits<char>::eof()) {
        throw std::runtime_error("incorrect pair stream size");
    }
    if (!std::is_sorted(pairs.begin(), pairs.end())) {
        throw std::runtime_error("pair stream must be in order-then-prime order");
    }
    std::sort(pairs.begin(), pairs.end(), [](Word a, Word b) { return Small(a) < Small(b); });

    // An independent odd-only sieve also factors the odd parts of each order.
    std::vector<std::uint16_t> factor(limit / 2 + 1);
    for (Small q = 3; Word(q) * q <= limit; q += 2) {
        if (factor[q / 2]) continue;
        for (Small n = q * q; n <= limit; n += 2 * q) factor[n / 2] = q;
    }
    std::size_t i = 0;
    for (Small p = 3; p <= limit; p += 2) {
        if (factor[p / 2]) continue;
        if (i == pairs.size() || Small(pairs[i]) != p) {
            throw std::runtime_error("missing, extra, or duplicate prime near " + std::to_string(p));
        }
        const Small order = pairs[i++] >> 32;
        if (order <= 1 || (p - 1) % order || power_of_two(order, p) != 1) {
            throw std::runtime_error("invalid period at " + std::to_string(p));
        }
        Small rest = order;
        if (rest % 2 == 0) {
            if (power_of_two(order / 2, p) == 1) {
                throw std::runtime_error("nonminimal period at " + std::to_string(p));
            }
            do { rest /= 2; } while (rest % 2 == 0);
        }
        while (rest > 1) {
            const Small q = factor[rest / 2] ? factor[rest / 2] : rest;
            if (power_of_two(order / q, p) == 1) {
                throw std::runtime_error("nonminimal period at " + std::to_string(p));
            }
            do { rest /= q; } while (rest % q == 0);
        }
    }
    if (i != count) throw std::runtime_error("unexpected trailing pair");
    std::cout << "Verified every odd prime through " << limit << " and all " << i << " exact orders\n";
    return 0;
} catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
}
