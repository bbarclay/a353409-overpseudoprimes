#include <cstdint>
#include <cstdio>
#include <vector>

using u32 = std::uint32_t;
using u64 = std::uint64_t;
using u128 = __uint128_t;

// All calls use modulus at most 2^63. Multiplication is exact in u128;
// the faster u64 path is exact when the modulus fits in 32 bits.
static u64 pow_two(u64 exponent, u64 modulus) {
    u64 power = 2;
    u64 result = 1;
    if (modulus <= UINT32_MAX) {
        while (exponent) {
            if (exponent & 1) result = result * power % modulus;
            power = power * power % modulus;
            exponent >>= 1;
        }
    } else {
        while (exponent) {
            if (exponent & 1) result = static_cast<u128>(result) * power % modulus;
            power = static_cast<u128>(power) * power % modulus;
            exponent >>= 1;
        }
    }
    return result;
}

// Write pairs (odd prime p, ord_p(2)), in increasing prime order. The linear
// sieve supplies both the primes and the complete factorization of each p-1.
extern "C" int write_orders(u32 bound, const char *path) {
    FILE *out = std::fopen(path, "wb");
    if (!out) return 1;
    std::vector<u32> least(bound + 1), primes;
    for (u32 i = 2; i <= bound; ++i) {
        if (least[i] == 0) {
            least[i] = i;
            primes.push_back(i);
        }
        for (u32 p : primes) {
            if (p > least[i] || static_cast<u64>(i) * p > bound) break;
            least[i*p] = p;
        }
    }
    for (u32 p : primes) {
        if (p == 2) continue;
        u32 order = p-1, rest = p-1;
        while (rest > 1) {
            const u32 q = least[rest];
            while (rest % q == 0) rest /= q;
            while (order % q == 0 && pow_two(order/q,p) == 1) order /= q;
        }
        u32 record[2] = {p, order};
        if (std::fwrite(record, sizeof(u32), 2, out) != 2) {
            std::fclose(out);
            return 2;
        }
    }
    return std::fclose(out);
}

// Search inclusive interval for a potential prime of the specified order.
// Python validates primality and exact order for every returned hit. This
// function can return a composite or a divisor of smaller order; the only
// excluded numbers are composite or fail a necessary modular congruence.
extern "C" u64 next_possible_prime(u64 order, u64 low, u64 high) {
    const u64 start = 1 + order * ((low + order - 2) / order);
    for (u64 p = start; p <= high; p += order) {
        if (p%2==0 || p%3==0 || p%5==0 || p%7==0 || p%11==0 || p%13==0 ||
            p%17==0 || p%19==0 || p%23==0 || p%29==0 || p%31==0 || p%37==0 ||
            p%41==0 || p%43==0) continue;
        if (pow_two(order,p) == 1) return p;
    }
    return 0;
}
