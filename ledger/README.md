# Exact minimality ledgers

Each ledger contains one terminal record per period that survives the initial exact bound for the corresponding factor count. The [validation guide](../validation/README.md) covers dependency setup and timed regeneration.

```bash
python ledger/check_ledger.py 8
python ledger/check_ledger.py 9
python ledger/check_ledger.py 10
```

A record has the form `DISPOSITION L X count p1 ... p_count`. For progression records, the listed primes are the primes of order `L` through the inclusive ceiling `X`. Let `k` be the target factor count, `N` the proposed minimum, `K` the product of the listed primes and `r = k - count`.

| Disposition | Result | k = 8 | k = 9 | k = 10 |
|---|---|---:|---:|---:|
| `ELIM_BOUND` | `K (X+1)^r > N` | 64 | 95 | 9,422 |
| `ELIM_COFACTOR` | The primitive cyclotomic cofactor is below `(X+1)^r` | 16 | 28 | 198 |
| `FACTORED` | The complete list of exact-order primes has fewer than `k`, or the `k` smallest exceed `N` when multiplied | 6 | 6 | 6 |
| `SCAN` | Nine primes of order 369636 through `X = 175769141987274288` and `K (X+1) > N` | 0 | 0 | 1 |
| `FULL` | The first `k` primes attain `N` | 1 | 1 | 1 |
| **Total** | | **87** | **130** | **9,628** |

The checker tests each exact-order claim, validates saved PARI certificates for larger primes, checks the integer bounds and matches terminal records to the survivor lists. `FACTORED` records derive completeness from the cyclotomic product. For progression records, completeness comes from the searches. The sieve finds all odd primes through one billion and groups them by exact order. `stage1_exact.c` bounds the smallest product per period. `gen_input.py` and `resolve_exact.c` resolve the ordinary survivors. The separate C++ scan in `validation/` replays the exceptional period.
