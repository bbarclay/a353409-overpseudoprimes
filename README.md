# Smallest base-2 overpseudoprimes with 8, 9 and 10 prime factors (OEIS A353409)

Proposed exact values for three terms of [OEIS A353409](https://oeis.org/A353409), "Smallest overpseudoprime to base 2 with n distinct prime factors", with a computational proof of minimality and the evidence behind it.

**Status.** Proposed exact values supported by internally replicated searches. Independent external replication is pending. The quick validation checks the witnesses, exact ledger arithmetic, primality certificates and archived scan reports. The full validation recomputes the searches.

The versioned evidence is available as [GitHub release v1.0.0](https://github.com/bbarclay/a353409-overpseudoprimes/releases/tag/v1.0.0) and in the [Zenodo archive](https://doi.org/10.5281/zenodo.24884025).

## Results

| n | a(n) | Digits | Period |
|---|---|---|---|
| 8 | 98117433931341406381352476618801951316878459720486433149 | 56 | 369636 |
| 9 | 1252977736815195675988249271013258909221812482895905512953752551821 | 67 | 369636 |
| 10 | 220234821729163723760451202150015761392848131842422766258893226606689972831789742141 | 84 | 26140 |

- a(8) and a(9) equal the upper bounds listed in the OEIS entry as checked on 2026-12-05.
- a(10) = 26141 x 182981 x 392101 x 12494921 x 40778401 x 105971561 x 725724821 x 102145892581 x 1062982786321 x 27598640440321. Every factor has multiplicative order of 2 equal to 26140.
- The winning periods for n = 2..9 are 11, 52, 92, 1076, 397, 1572, 369636, 369636. Each is a prime, 4p or 12p. The period for n = 10 is 26140 = 4 x 5 x 1307, which is none of these, so that period restriction fails at n = 10.

## Quick check (seconds)

```bash
python -m pip install -r validation/requirements.txt
python verify.py
```

This confirms the candidate factorizations, primality, exact periods and overpseudoprime property. The [validation guide](validation/README.md) gives the commands for the minimality ledgers, archived evidence checks and full timed reproduction.

## Upper bounds for n = 11, 12, 13

The archived [11-, 12- and 13-factor witnesses](original-evidence/arithmetic/larger_witnesses.json) have 107, 141 and 178 digits. The [106-digit witness of order 10628204](validation/additional-witnesses.json) from the local OEIS submission draft improves the 11-factor upper bound by a factor of about 48.16. The quick validation checks both sets of witnesses. Minimality remains open for these three indices.

## Why these are minimal

A base-2 overpseudoprime is an odd composite whose divisors greater than 1 all have the same multiplicative order of 2, the period L. Every prime of period L is 1 mod L and divides the cyclotomic value Phi_L(2).

1. Any product of n primes that is at most the candidate N has a prime at most N^(1/n). So a smaller candidate has the period of some prime below that cutoff.
2. Enumerate every odd prime below 10^9 with its exact order of 2. The independent C++ stream checker verifies that every odd prime is present and checks every recorded order.
3. For each period, bound the smallest possible n-prime product from below using its known primes and the smallest admissible values of the progression L k + 1 above 10^9. Discard periods whose bound exceeds N.
4. Resolve the survivors: search the progression upward until the bound exceeds N, and for small periods use the size of the remaining cofactor of Phi_L(2) or its complete factorization.
5. Period 369636 has nine primes below 10^15. A tenth would have to be at most N divided by their product, 175769141987274288. The archived upper scan covers 472,814,179,320 consecutive progression multipliers above 10^15. A segmented sieve leaves 76,523,096,733 moduli for the archived congruence check. Of 18 preliminary hits, 17 are composite and the remaining prime has order 123212.

Counts of periods examined: 630,861 for n = 8; 1,330,286 for n = 9; 11,432,412 for n = 10. The same pipeline reproduces the published a(5), a(6) and a(7).

## Contents

| Path | What it is |
|---|---|
| `verify.py` | Quick validity check of the three values |
| `original-evidence/` | The original proof archive, extracted, plus the ZIP itself. Start with `AUDIT.md` and `REPRODUCE.md` there. ZIP SHA-256: `6bf006600226d1056634558d67cb07c84a57427038c2a6e2ed38e0879221d846` |
| `independent-rerun/` | A second implementation written separately, with its outputs. See the README in that folder |
| `ledger/` | Exact-integer minimality ledgers and PARI primality certificates |
| `validation/` | Timed reproducibility runner, C++ prime-stream checker and parallel C++ exceptional scan |

## Proof obligations

- **Squarefree minima.** The radical of any qualifying integer retains its distinct prime factors and the common order on every nontrivial divisor. A repeated prime would only increase the product.
- **Prime proofs.** The archived exact resolver uses deterministic Miller–Rabin in its supported machine-word interval. The checker verifies the larger factors with saved PARI ECPP certificates. The proof of exact order tests the exponent and every quotient by a prime divisor of the exponent.
- **Survivor coverage.** The exact sweep leaves 87, 130 and 9,628 surviving periods. The ledger checks one terminal record per survivor. The full replay must also reproduce the sieve and progression searches, which establish that every relevant period and every smaller eligible prime were considered.
- **Prior work.** Daniel Suteu published the upper bounds for the eight- and nine-factor cases and the common-period minimization approach. The Mers Project supplied the previously listed factors used for the ten-prime witness. The new claims concern exact minimality and the resulting counterexample to the earlier period restriction. See the [original audit](original-evidence/AUDIT.md) for citations.

The [period-structure note](validation/period-structure.md) derives the quadratic-character constraint and reproduces the corrected finite-sample comparison.

## Use of AI tools

The search, the code and the checking were carried out with heavy use of AI assistants (OpenAI ChatGPT for the original investigation and archive, Anthropic Claude for the independent rerun). The author directed the work and is responsible for the claims.

## License

Repository code is under the [MIT License](LICENSE). Original data and prose are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party material retains its original terms, including the [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) OEIS reference table. See the [attribution notes](original-evidence/REPRODUCE.md#data-and-attribution).

## Author

Brandon Barclay
