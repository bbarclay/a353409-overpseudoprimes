# Independent rerun

A second implementation of the minimality proof, written without reusing the data files of the original archive. Tested on Linux x86-64 with gcc and Python 3 (sympy, gmpy2, numpy).

| File | Role | Runtime on 2 cores |
|---|---|---|
| `prog.c` | Sieve p = L k + 1, list primes of exact period L. `./prog 26140 1055801088` returns exactly the ten factors of a(10) | 18 s |
| `sweep.c` | All odd primes below 10^9 with exact periods (`pairs.bin`), lower bound per period for n = 10, survivors list | 98 s, about 2 GB RAM |
| `b89.py`, `b567.py` | Same bound stage for n = 8, 9 and n = 5, 6, 7 (reads `pairs.bin`) | minutes |
| `res.c`, `resk.c` | Resolve survivors: progression search with dynamic stop and cyclotomic cofactor cap | 4.5 min for n = 10 |
| `fdb.py` | Check complete factorizations of 2^397-1, 2^414+1, 2^538+1, 2^614+1, 2^786+1 by exact product and primality | seconds |
| `up.c` | Scan period 369636 from 10^15 to 175769141987274288 for 2^369636 = 1 (Montgomery arithmetic) | about 75 min |
| `hits.py` | Classify the hits of the scan | seconds |
| `certs.py` | Exact-product check and PARI/GP primality proofs for every factor in the factorization certificates; writes `certificates.json` | under a minute |

Build: `gcc -O3 -march=native -o prog prog.c -lm` (same pattern for the other C files).

Outputs from the actual runs are in `outputs/`:

- `survivors.txt`: the 9,628 periods that survive the n = 10 lower bound.
- `res.out`, `res8.out`, `res9.out`: resolver results. Only period 26140 reaches ten primes within the bound; only 369636 reaches eight and nine.
- `upA*.out` and `upB*.out` preserve 16 preliminary hits and only two explicit completion ranges. The complete interval record, including endpoints and all 18 hits under the original half-power test, is in [the original evidence](../original-evidence/reference/ten/run-evidence/passed_ranges.tsv). The two implementations use different small-prime sieves and test different necessary congruences, so their composite hit lists can differ. Both record the prime 136345794094532497, of order 123212.

Periods the resolver leaves to complete factorizations: 397, 828 and 2388 have only nine primes each; 1076, 1228 and 1572 have minima far above a(10).
