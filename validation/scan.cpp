// Portable scalar scan for primes of exact order 369636.
// Build with c++ -O3 -std=c++17 -pthread scan.cpp -o scan.
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

using Word = std::uint64_t;
using Wide = __uint128_t;
constexpr Word order = 369636;
constexpr Word exponent = order / 2;
constexpr Word adjusted = exponent + 64;
constexpr Word block_size = 1 << 19;
constexpr unsigned sieve_limit = 32768;

Word power(Word base, Word exponent, Word modulus) {
    Word result = 1;
    for (; exponent; exponent >>= 1) {
        if (exponent & 1) result = Wide(result) * base % modulus;
        base = Wide(base) * base % modulus;
    }
    return result;
}

// Montgomery square with positive inverse. The low words of x*x and
// multiplier*p cancel, so subtracting the high words performs exact division.
inline Word square(Word x, Word p, Word inverse) {
    const Wide product = Wide(x) * x;
    const Word multiplier = Word(product) * inverse;
    const Word high = product >> 64;
    const Word correction = (Wide(multiplier) * p) >> 64;
    return high >= correction ? high - correction : high + p - correction;
}

template<int Bit>
inline Word inverse_power(Word x, Word p, Word inverse) {
    x = square(x, p, inverse);
    if constexpr ((adjusted >> Bit) & 1) {
        x = (x + (x & 1) * p) >> 1;
    }
    if constexpr (Bit > 0) return inverse_power<Bit - 1>(x, p, inverse);
    return x;
}

bool possible(Word p) {
    // This seed is R*2^(-45) mod p for R=2^64 and p>2^19.
    static_assert((adjusted >> 12) == 45);
    Word inverse = (3 * p) ^ 2;
    for (int i = 0; i < 4; ++i) inverse *= 2 - p * inverse;
    // At the end x=R*2^(-(exponent+64))=2^(-exponent) mod p.
    return inverse_power<11>(Word{1} << 19, p, inverse) == p - 1;
}

struct Filter { unsigned prime, residue; };
struct Result { Word tested = 0; std::vector<Word> hits; };

int main(int argc, char** argv) try {
    if (argc != 4) throw std::runtime_error("usage: scan first_k last_k threads");
    const Word first = std::stoull(argv[1]), last = std::stoull(argv[2]);
    const unsigned threads = std::stoul(argv[3]);
    if (first < 2 || first > last || last > ((Word{1} << 58) - 2) / order ||
        threads == 0 || threads > 256) {
        throw std::runtime_error("invalid interval or thread count");
    }

    std::vector<bool> composite(sieve_limit + 1);
    std::vector<Filter> filters;
    for (unsigned q = 2; q <= sieve_limit; ++q) {
        if (composite[q]) continue;
        for (Word m = Word(q) * q; m <= sieve_limit; m += q) composite[m] = true;
        if (order % q) filters.push_back({q, unsigned(q - power(order % q, q - 2, q))});
    }

    const auto start = std::chrono::steady_clock::now();
    const Word blocks = (last - first) / block_size + 1;
    std::atomic<Word> next{0};
    std::atomic<bool> discrepancy{false};
    std::vector<Result> results(threads);
    auto work = [&](Result& result) {
        std::vector<unsigned char> marked(block_size);
        for (Word block = next++; block < blocks && !discrepancy; block = next++) {
            const Word lo = first + block * block_size;
            const Word size = std::min(block_size, last - lo + 1);
            std::fill_n(marked.begin(), size, 0);
            for (const auto [q, root] : filters) {
                const Word residue = lo % q;
                const Word offset = root >= residue ? root - residue : root + q - residue;
                for (Word i = offset; i < size; i += q) marked[i] = 1;
            }
            bool sampled = false;
            for (Word i = 0; i < size; ++i) {
                if (marked[i]) continue;
                ++result.tested;
                const Word p = (lo + i) * order + 1;
                const bool hit = possible(p);
                if (hit || !sampled) {
                    if (hit != (power(2, exponent, p) == p - 1)) discrepancy = true;
                    sampled = true;
                }
                if (hit) result.hits.push_back(p);
            }
        }
    };
    std::vector<std::thread> workers;
    workers.reserve(threads - 1);
    for (unsigned i = 1; i < threads; ++i) workers.emplace_back(work, std::ref(results[i]));
    work(results[0]);
    for (auto& worker : workers) worker.join();
    if (discrepancy) throw std::runtime_error("Montgomery check disagrees with direct powering");

    std::vector<Word> hits;
    Word tested = 0;
    for (const auto& result : results) {
        tested += result.tested;
        hits.insert(hits.end(), result.hits.begin(), result.hits.end());
    }
    std::sort(hits.begin(), hits.end());
    for (Word p : hits) std::cout << "hit " << p << '\n';
    const std::chrono::duration<double> elapsed = std::chrono::steady_clock::now() - start;
    std::cout << "range " << first << ' ' << last << " tested " << tested
              << " hits " << hits.size() << " seconds " << elapsed.count() << '\n';
    return 0;
} catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
}
