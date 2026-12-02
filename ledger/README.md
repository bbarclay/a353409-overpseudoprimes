# Minimality ledgers (exact integer arithmetic)

One terminal record for every period that survives the first bound, for n = 8, 9 and 10. Every elimination decision here is made with exact integers (GMP). No floating point is used.

## Check the ledgers (about one second each)

```bash
pip install sympy
python check_ledger.py 10 ledger_a10.txt surv10.txt
python check_ledger.py 9  ledger_a9.txt  surv9.txt
python check_ledger.py 8  ledger_a8.txt  surv8.txt
```

## Record format

`DISPOSITION L X count p1 ... p_count`

The record asserts that the listed primes are **all** primes of exact order L that are at most X. With k the target number of factors, K the product of the listed primes and r = k - count:

| Disposition | Exact condition checked | n = 8 | n = 9 | n = 10 |
|---|---|---|---|---|
| `ELIM_BOUND` | K (X+1)^r > N | 64 | 95 | 9,422 |
| `ELIM_COFACTOR` | the cofactor of Phi_L(2) after removing the listed primes is below (X+1)^r, so r more primes cannot fit | 16 | 28 | 198 |
| `FACTORED` | the listed primes are the complete factorization of Phi_L(2) (up to the intrinsic prime); fewer than k of them, or the k smallest multiply to more than N | 6 | 6 | 6 |
| `SCAN` | period 369636: nine primes, then none up to X = 175769141987274288; K (X+1) > N | | | 1 |
| `FULL` | the k smallest primes of order L; their product equals N | 1 | 1 | 1 |
| Total survivors | | 87 | 130 | 9,628 |

## What the checker does and does not verify

It verifies: the cutoff floor(N^(1/k)); that every survivor has exactly one record; that every listed number is prime with exact order L; and every inequality above.

It does not re-verify the completeness claim ("all primes of order L up to X are listed"). That is what the search programs establish:

1. `stage1_exact.c`: from the list of all odd primes below 10^9 with their orders (`pairs.bin`, produced by `../independent-rerun/sweep.c`), discard a period only when the exact product bound exceeds N. Reports 630,861 / 1,330,286 / 11,432,412 relevant periods and writes `surv*.txt`.
2. `gen_input.py`, `resolve_exact.c`: scan each survivor's progression and emit the records. About 3 minutes for n = 10 on one core.
3. `../independent-rerun/up.c`: the period-369636 scan behind the `SCAN` record (about 75 minutes on two cores; hit lists in `../independent-rerun/outputs/`).
4. `certificates.json` and `../independent-rerun/certs.py`: the complete factorizations behind the `FACTORED` records, with every factor proven prime by PARI/GP.

Primes below 2^64 are tested with deterministic Miller-Rabin (first 12 prime bases).
