# Base-2 overpseudoprimes with 8, 9 and 10 prime factors

Daniel Suteu had already published bounds for the eight- and nine-factor cases of [OEIS A353409](https://oeis.org/A353409). I checked whether either bound could be lowered. Both survived the search. The ten-factor case gave an 84-digit candidate whose prime factors all have order 26140.

[Project site](https://bbarclay.github.io/a353409-overpseudoprimes/) · [Write-up](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html) · [GitHub release](https://github.com/bbarclay/a353409-overpseudoprimes/releases/tag/v1.0.0) · [Zenodo archive](https://doi.org/10.5281/zenodo.24884025)

## Proposed values

| Distinct prime factors | Proposed minimum | Order of 2 |
| ---: | --- | ---: |
| 8 | `98117433931341406381352476618801951316878459720486433149` | 369636 |
| 9 | `1252977736815195675988249271013258909221812482895905512953752551821` | 369636 |
| 10 | `220234821729163723760451202150015761392848131842422766258893226606689972831789742141` | 26140 |

The factorizations are verified. Daniel Suteu reported reproducing all three values with his own program. [OEIS discussion](https://oeis.org/draft/A353409) The [write-up](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html#results) lists the factors and gives the checked 106-digit upper bound for eleven factors.

## Run the witness check

From a checkout, with Python 3.10 or newer:

```bash
python -m pip install -r validation/requirements.txt
python verify.py
```

The checker verifies primality, products and exact orders. To check the recorded eliminations and scan reports as well, install PARI/GP and run:

```bash
python validation/validate.py quick --out /tmp/a353409-quick
```

The [validation guide](validation/README.md) lists dependencies for a full replay and explains what each command checks. [GitHub Actions](https://github.com/bbarclay/a353409-overpseudoprimes/actions/workflows/validation.yml) runs the quick check, replays one block of the upper scan and verifies the Lean proofs.

The [proposed OEIS extension](submission/README.md) includes the b-file and credits Suteu’s earlier bounds. The [referee guide](validation/REFEREE.md) gives the review order, exact cutoffs and replay commands. The [portable C++ replay](validation/runs/2026-12-05-portable.tsv) covers all 476 exceptional blocks and finds only the two already known primes of order 369636 above the one-billion sieve limit.

## Where to look first

For each order of 2, the smallest possible qualifying product uses the smallest primes of that order. The sieve and integer bounds leave 87, 130 and 9,628 order classes to resolve for 8, 9 and 10 factors, respectively. The [computation note](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html#method) explains the reduction and accounts for every survivor.

The case I would start with as a referee is **order 369636**, where the product of nine known primes sets the search limit for a possible tenth. The [exceptional scan](https://bbarclay.github.io/a353409-overpseudoprimes/writeup.html#scan) gives the candidate interval, the two scan protocols and links to the reports. The [exact ledgers and certificates](ledger/README.md) account for the other surviving classes.

The [Lean checks](formal/README.md) verify the witnesses, the reduction to the search, the ledger arithmetic, and the recorded exceptional interval and hits. The formal minimality implication treats search completeness as a premise.

## Cite or get in touch

Use [Zenodo DOI 10.5281/zenodo.24884025](https://doi.org/10.5281/zenodo.24884025) for release v1.0.0. Cite a commit when referring to follow-up evidence on `main`. The [citation file](CITATION.cff) contains the bibliographic metadata.

I’d especially like to hear from anyone who reruns the scan or checks a proof step. A [GitHub issue](https://github.com/bbarclay/a353409-overpseudoprimes/issues) with the revision, interval and result makes it easier for me to follow up. Daniel Suteu’s bounds and search method, and the Mers Project’s factor tables, are credited in the [source notes](original-evidence/AUDIT.md#public-record-and-the-conjecture). I used ChatGPT and Claude extensively in developing and checking the code.

Code is [MIT-licensed](LICENSE). Original data and prose are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party material retains the terms in the [attribution notes](original-evidence/REPRODUCE.md#data-and-attribution).
