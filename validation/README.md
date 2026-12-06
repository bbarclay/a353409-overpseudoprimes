# Timed validation

The [public computation note](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html#reproduce) explains the proof obligations and links to the evidence for each stage.

Run from the repository root on 64-bit Linux or macOS. The checks use Python 3.10+, SymPy and PARI/GP. Search replay also needs a C++17 compiler with unsigned 128-bit integer support, a C compiler and GMP development files. The ordinary replay uses roughly 1.5 GB of RAM for the independent pair checker and keeps a 407 MB binary stream.

```bash
python -m pip install -r validation/requirements.txt
python validation/validate.py quick --out /tmp/a353409-quick
python validation/validate.py ordinary --out /tmp/a353409-ordinary
python validation/validate.py scan --threads 8 --range 1 --out /tmp/a353409-scan
python validation/validate.py full --threads 8 --out /tmp/a353409-full
```

| Mode | What it checks |
| --- | --- |
| `quick` | Candidate and larger witness factorizations, exact orders, saved primality certificates, ledger arithmetic and original archive hashes. It checks that the two archived upper-interval reports agree across all 473 ranges and independently classifies their reported hits. It also verifies coverage and classifies the hits in both follow-up reports. GitHub Actions runs this mode and replays the first upper-interval block. |
| `ordinary` | Regenerates the one-billion prime-order stream, independently checks every prime and order in C++, and rebuilds the three exact survivor lists and terminal ledgers. |
| `scan` | Recomputes every progression multiplier above the sieve limit for period 369636 in C++, through 475,519,543,516 inclusive. In the upper interval it compares the test count and complete hit list for each block against the archive. `--range` selects one of the 473 archived upper blocks. |
| `full` | Runs all three checks. This is the end-to-end minimality replay. |

The runner records elapsed wall-clock seconds per stage in `timings.jsonl`. It retains stdout and stderr, including the elapsed seconds and tested modulus count for every C++ scan block. Use a separate output directory for a fresh benchmark. A repeat scan with the same output directory and identical binary reuses completed blocks and marks them as checkpoints. The tool publishes each completed block atomically. A rerun still checks its bounds, hit count and archived comparison. An ordinary replay can explicitly reuse the binary stream with `--reuse-pairs`, which still independently checks the entire stream. `CC`, `CXX`, `GMP_FLAGS` and `--gp` can select local dependencies. For Homebrew GMP, use `GMP_FLAGS="-I$(brew --prefix gmp)/include -L$(brew --prefix gmp)/lib -lgmp"`.

On an Apple M2 Max with concurrent jobs, one C++ thread replayed the first billion-multiplier upper block in 19.2 seconds. The archived C scanner took 32.0 seconds on the same block with one thread and a different presieve. Both found the same two hits. The C++ two-thread replay took 10.2 seconds inside the scanner. These measurements describe that block and machine.

The decisive interval is expensive. The archived upper interval alone has about 473 billion multipliers and 76.5 billion modular tests after sieving. The original x86-64 AVX-512 route is in [the original reproduction guide](../original-evidence/REPRODUCE.md). The portable C++ scanner implements the same necessary condition for exact order, `2^184818 ≡ −1 mod p`. It uses a segmented small-prime sieve, integer Montgomery arithmetic and C++ threads. Each sieve block samples a surviving modulus with ordinary modular exponentiation, and the code checks every reported hit both ways. The Python driver then proves primality and checks exact order on the small hit list.

The quick check assesses the recorded evidence. Establishing that no eligible prime was missed requires replaying the searches. Reports from this project are internal replications. An external rerun should start with an empty output directory and record the machine and compiler alongside the timing log.

## December 5, 2026 replays

The [fresh scalar replay](runs/2026-12-05-scalar.tsv) records 476 contiguous blocks from multiplier 2,706 through 475,519,543,516 using `independent-rerun/up.c`. The CPU and a separate Metal implementation agreed on all 26 preliminary hits across that wider interval. Direct classification recovered the two already known primes of exact order above the one-billion sieve limit and found no tenth prime. The Metal scan and its separate final three scalar tests took about 7 minutes 45 seconds on the M2 Max. The interrupted CPU replay resumed from completed blocks, so it supplies coverage and hit evidence without an uninterrupted total wall time.

The [portable C++ replay](runs/2026-12-05-portable.tsv) uses the half-power test and presieves through 32768. The replay covered all 475,519,540,811 multipliers in 476 contiguous blocks, with 76,961,388,516 post-sieve tests and 43 preliminary hits. Its last 473 blocks matched the archived post-sieve counts and hit lists. The same two exact-order primes were recovered above the one-billion sieve limit, completing the nine-prime list. The fresh run took 19 minutes 31 seconds of wall time on an Apple M2 Max using Apple Clang 21.0.0 and ten threads. Every block has its scanner-reported duration in the replay record.

## Certificate data

`ledger/certificates.json` records the six complete factorizations used in the exact ledgers. The older file counts 84 factor entries across the six products, including repeated entries across different products. `ledger/primecerts.json` holds standalone PARI ECPP certificates for every distinct factor above the 64-bit range used by those factorizations or by the larger witnesses. It was generated with PARI/GP 2.17.4 and checked using `primecertisvalid`. The verifier binds each certificate to the integer it names. Factors below 2^64 use deterministic primality checks.
