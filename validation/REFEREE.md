# Referee guide for A353409

The [proposed OEIS extension and b-file](../submission/README.md) cover a(8), a(9) and a(10). The statement at a(11) is an upper bound. The [computation note](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html) contains the definitions, values and references. The [Zenodo DOI](https://doi.org/10.5281/zenodo.24884025) identifies evidence release v1.0.0. The formal checks and follow-up replays are on `main`, so cite their commit separately.

## Start here

The archive contains a single ZIP. Run `python verify.py` for the three factorizations. The `quick` command checks the archived ledger and certificates. The `full` command reruns both searches. [Instructions for the archived release](https://github.com/bbarclay/a353409-overpseudoprimes/blob/v1.0.0/validation/README.md)

## Review order

1. **Check the witnesses.** Run `python verify.py`. The [Lean witness checks](../formal/README.md) also certify the primality, product and exact orders of the four factorizations. This establishes the upper bounds and the claimed order of each candidate.
2. **Check the reduction.** Taking the radical preserves the distinct prime count and the common order. Within any order class, the first k primes give the cheapest k-factor product. Any product at most N has a factor at most the floor of the k-th root of N. The Lean proof makes the search completeness requirement explicit.
3. **Replay the ordinary search.** Use the `ordinary` mode in an empty output directory. It regenerates the prime stream, independently verifies all primes and orders in the stream, and regenerates all three survivor lists and terminal ledgers byte for byte. The cutoff and survivor counts are listed below.
4. **Replay order 369636.** This is the only exceptional scan for the proposed terms. Multiplying the nine known primes and dividing the ten-factor target by that product gives the inclusive cutoff 175769141987274288. Above the one-billion sieve boundary every possible additional prime has the form 369636j + 1, with 2706 ≤ j ≤ 475519543516. An independent implementation can scan that interval with its own presieve and modular arithmetic, then classify the hits by primality and exact order.
5. **Report the scope you checked.** A partial replay is useful when the compiler, commit, inclusive interval and exact-order results are recorded. When comparing composite hit lists or post-sieve counts, use the same congruence and sieve limit. There are different raw-hit counts for the half-power and full-power protocols.

| Factor count | Integer cutoff for the smallest prime | Relevant orders | Survivors |
| ---: | ---: | ---: | ---: |
| 8 | 9,976,271 | 630,861 | 87 |
| 9 | 22,091,028 | 1,330,286 | 130 |
| 10 | 215,917,875 | 11,432,412 | 9,628 |

## Commands for the published implementation

Run from a checkout with the dependencies in the [validation guide](README.md).

```bash
python -m pip install -r validation/requirements.txt
python verify.py
python validation/validate.py quick --out /tmp/a353409-referee-quick
python validation/validate.py ordinary --out /tmp/a353409-referee-ordinary
python validation/validate.py scan --threads 8 --out /tmp/a353409-referee-scan
```

Use a clean output directory for a fresh scan. For a short replay, `--range 1` covers the first archived upper block and `--range 473` covers the final block through the quotient cutoff. Any other upper block can be selected by its 1-based position. The Python sample check `python validation/check_scan_windows.py` uses direct modular powering on windows from each block of the separate scalar report. It is a sample of the wider full-power run.

## What the evidence establishes

The witness checks, the ledger arithmetic and the interval endpoints can be verified from finite inputs. The [Lean ledger check](../formal/README.md) tests every terminal inequality and uses a separate gcd calculation for the cofactor and factored rows. It still relies on complete prime prefixes and the supplied primality checks for the factored rows. The claim that a smaller candidate is absent additionally requires search completeness. A referee should check that the prime stream covers its stated bound, every relevant period reaches a valid disposition, and each progression search visits every eligible prime up to its cutoff. For the 369636 case, the two reported exact-order primes above one billion are 1149937597 and 12770184529, both in the nine-prime list. The remaining question for an independent full replay is whether it finds any additional prime of that order through the cutoff.

The [full portable C++ replay](runs/2026-12-05-portable.tsv) matched every archived upper block and recovered exactly those two primes above the sieve cutoff. The full-power scalar and Metal runs reached the same result using a different presieve and congruence. These are internal replays. Daniel Suteu reported independently reproducing all three values with his own program. [OEIS discussion](https://oeis.org/draft/A353409) Please use the [issue tracker](https://github.com/bbarclay/a353409-overpseudoprimes/issues) for corrections or reproducibility reports.
