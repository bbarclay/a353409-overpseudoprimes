#!/usr/bin/env python3
"""Run A353409 checks and write wall-clock timings and transcripts."""
import argparse
import csv
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
from math import prod
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ledger"))
from check_ledger import (
    LIMIT64, SCAN_PERIOD, SIEVE_LIMIT, TERMS, VALUES, has_order, isprime,
    prove_large_primes, require,
)

LEDGER = ROOT / "ledger"
ORIGINAL = ROOT / "original-evidence"
RANGES = ORIGINAL / "reference/ten/run-evidence"
ARCHIVE_SHA = "6bf006600226d1056634558d67cb07c84a57427038c2a6e2ed38e0879221d846"
SCAN_MIN = (SIEVE_LIMIT - 1) // SCAN_PERIOD + 1
SCAN_MAX = (VALUES[10] // prod(TERMS[9][1]) - 1) // SCAN_PERIOD
PREFIX_END = (10**15 - 1) // SCAN_PERIOD
SUMMARY = re.compile(r"range (\d+) (\d+) tested (\d+) hits (\d+) seconds (\d+(?:\.\d+)?(?:e[+-]?\d+)?)")

class Run:
    def __init__(self, out, gp):
        self.out = out
        self.gp = gp
        out.mkdir(parents=True, exist_ok=True)

    def timing(self, name, elapsed, reused=False):
        with (self.out / "timings.jsonl").open("a") as file:
            print(json.dumps(dict(stage=name, wall_seconds=round(elapsed, 4), reused=reused)), file=file)
        print(f"{name}: {elapsed:.2f} s" + (" (checkpoint)" if reused else ""), flush=True)

    def command(self, name, args, cwd=None, output=None):
        start = perf_counter()
        path = output or self.out / f"{name}.stdout"
        pending = path.with_name(path.name + ".partial")
        with pending.open("w") as stdout, (self.out / f"{name}.stderr").open("w") as stderr:
            subprocess.run(args, cwd=cwd or self.out, stdout=stdout, stderr=stderr, check=True)
        pending.replace(path)
        self.timing(name, perf_counter() - start)

    def build(self, name, source, cpp=False, flags=()):
        language = "CXX" if cpp else "CC"
        compiler = shlex.split(os.environ.get(language, "c++" if cpp else "cc"))
        std = ["-std=c++17"] if cpp else []
        binary = self.out / name
        self.command(f"build-{name}", [*compiler, "-O3", *std, str(ROOT / source), *flags, "-o", str(binary)])
        return binary

def identical(actual, expected):
    require(actual.read_bytes() == expected.read_bytes(), f"{actual} differs from {expected}")

def archived_ranges():
    expected = json.loads((RANGES / "result.json").read_text())
    ranges = RANGES / "passed_ranges.tsv"
    require(hashlib.sha256(ranges.read_bytes()).hexdigest() == expected["sha256_ranges_tsv"],
            "archived range checksum differs")
    identical(ranges, ORIGINAL / "radix60/recomputed-ranges.tsv")
    first = PREFIX_END + 1
    count = 0
    all_hits = []
    rows = []
    with ranges.open() as file:
        for row in csv.DictReader(file, delimiter="\t"):
            a, b = int(row["first_k"]), int(row["last_k"])
            tested = int(row["moduli_after_presieve"])
            hits = [int(p) for p in row["hit_moduli"].split(",") if p]
            require(a == first and a <= b <= SCAN_MAX and 0 < tested <= b - a + 1, "invalid coverage row")
            require(len(hits) == int(row["negative_one_residues"]), "incorrect archived hit count")
            classify_hits(a, b, hits)
            rows.append((a, b, tested, hits))
            all_hits.extend(hits)
            count += tested
            first = b + 1
    require(first == SCAN_MAX + 1 and len(rows) == 473, "archived range coverage is incomplete")
    require(count == expected["moduli_after_presieve"] and
            all_hits == [p for p, _ in expected["hits_and_prime_factorizations"]],
            "archived summary disagrees with ranges")
    print(f"Archived upper interval: {len(rows)} contiguous blocks, {count:,} tests, "
          f"{len(all_hits)} preliminary hits, no prime of order {SCAN_PERIOD}.")
    return rows

def classify_hits(first, last, hits, *, full_power=False):
    require(hits == sorted(set(hits)), "unordered or duplicate scan hits")
    exact_primes = []
    for p in hits:
        k, remainder = divmod(p - 1, SCAN_PERIOD)
        exponent, residue = (SCAN_PERIOD, 1) if full_power else (SCAN_PERIOD // 2, p - 1)
        require(first <= k <= last and remainder == 0 and pow(2, exponent, p) == residue,
                f"invalid scan hit {p}")
        if isprime(p) and has_order(p, SCAN_PERIOD):
            exact_primes.append(p)
    if first > PREFIX_END:
        require(not exact_primes, f"unexpected exact-order primes: {exact_primes}")
    return exact_primes

def scalar_replay_report():
    first = SCAN_MIN
    blocks = tested = hit_count = 0
    exact_primes = [p for p in TERMS[9][1] if p <= SIEVE_LIMIT]
    with (ROOT / "validation/runs/2026-12-05-scalar.tsv").open() as file:
        for row in csv.DictReader(file, delimiter="\t"):
            a, b = int(row["first_k"]), int(row["last_k"])
            count = int(row["moduli_after_presieve"])
            hits = [int(p) for p in row["hit_moduli"].split(",") if p]
            require(a == first and a <= b <= SCAN_MAX and 0 < count <= b - a + 1,
                    "invalid scalar replay interval")
            require(len(hits) == int(row["hits"]), "incorrect scalar replay hit count")
            exact_primes.extend(classify_hits(a, b, hits, full_power=True))
            first = b + 1
            blocks += 1
            tested += count
            hit_count += len(hits)
    require(first == SCAN_MAX + 1 and blocks == 476, "scalar replay report is incomplete")
    require(tested == 58_322_004_500 and hit_count == 26, "scalar replay totals disagree")
    require(exact_primes == TERMS[9][1], "scalar replay exact-order primes disagree")
    print(f"Scalar replay report: {blocks} contiguous blocks, {tested:,} tests, {hit_count} reported hits.")


def scan_prefix():
    return [(a, min(PREFIX_END, a + 999_999_999), None, None)
            for a in range(SCAN_MIN, PREFIX_END + 1, 1_000_000_000)]

def portable_replay_report(upper):
    first = SCAN_MIN
    tested = hit_count = 0
    exact_primes = [p for p in TERMS[9][1] if p <= SIEVE_LIMIT]
    expected_rows = scan_prefix() + upper
    with (ROOT / "validation/runs/2026-12-05-portable.tsv").open() as file:
        rows = csv.DictReader(file, delimiter="\t")
        for row, (expected_a, expected_b, archived_count, archived_hits) in zip(
            rows, expected_rows, strict=True,
        ):
            a, b = int(row["first_k"]), int(row["last_k"])
            count = int(row["moduli_after_presieve"])
            hits = [int(p) for p in row["hit_moduli"].split(",") if p]
            require((a, b) == (expected_a, expected_b) and a == first
                    and 0 < count <= b - a + 1, "invalid portable replay interval")
            require(len(hits) == int(row["hits"]), "incorrect portable replay hit count")
            if archived_count is not None:
                require(count == archived_count and hits == archived_hits,
                        f"portable report differs from archive on {a}..{b}")
            exact_primes.extend(classify_hits(a, b, hits))
            first = b + 1
            tested += count
            hit_count += len(hits)
    require(first == SCAN_MAX + 1, "portable replay report is incomplete")
    require(tested == 76_961_388_516 and hit_count == 43, "portable replay totals disagree")
    require(exact_primes == TERMS[9][1], "portable replay exact-order primes disagree")
    print(f"Portable replay report: {len(expected_rows)} contiguous blocks, "
          f"{tested:,} tests, {hit_count} reported hits.")


def quick(run):
    start = perf_counter()
    require(hashlib.sha256((ORIGINAL / "doubling_sequence_verification_evidence.zip").read_bytes()).hexdigest()
            == ARCHIVE_SHA, "original ZIP checksum differs")
    for line in (ORIGINAL / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        require(hashlib.sha256((ORIGINAL / name).read_bytes()).hexdigest() == expected,
                f"original evidence differs: {name}")
    portable_replay_report(archived_ranges())
    scalar_replay_report()
    run.timing("archived-evidence", perf_counter() - start)
    run.command("witnesses", [sys.executable, str(ROOT / "verify.py")])
    start = perf_counter()
    data = json.loads((LEDGER / "certificates.json").read_text())
    primes = {int(p) for row in data.values() for p in row["factors"]}
    for path in (ORIGINAL / "arithmetic/larger_witnesses.json",
                 ROOT / "validation/additional-witnesses.json"):
        for k, record in json.loads(path.read_text()).items():
            factors = list(map(int, record["primes"]))
            period = int(record["order"])
            require(len(factors) == len(set(factors)) == int(k) and prod(factors) == int(record["product"])
                    and all(has_order(p, period) for p in factors), f"bad upper-bound witness for {k}")
            primes.update(factors)
    require(all(isprime(p) for p in primes if p < LIMIT64), "a small factor is composite")
    prove_large_primes({p for p in primes if p >= LIMIT64}, run.gp)
    run.timing("factor-certificates-and-larger-witnesses", perf_counter() - start)
    for k in VALUES:
        run.command(f"ledger-{k}", [sys.executable, str(LEDGER / "check_ledger.py"), str(k), "--gp", run.gp])

def ordinary(run, reuse_pairs):
    gmp = shlex.split(os.environ.get("GMP_FLAGS", "-lgmp"))
    stage1 = run.build("stage1_exact", "ledger/stage1_exact.c", flags=gmp)
    resolver = run.build("resolve_exact", "ledger/resolve_exact.c", flags=gmp)
    pair_checker = run.build("check_pairs", "validation/check_pairs.cpp", cpp=True)
    pairs = run.out / "pairs.bin"
    if not reuse_pairs:
        sweep = run.build("sweep", "independent-rerun/sweep.c", flags=("-lm",))
        run.command("sweep", [sweep])
    run.command("check-pairs", [pair_checker, pairs])
    (run.out / "certificates.json").write_bytes((LEDGER / "certificates.json").read_bytes())
    for k, target in VALUES.items():
        survivors = run.out / f"surv{k}.txt"
        run.command(f"stage1-{k}", [stage1, pairs, str(k), str(target), survivors])
        identical(survivors, LEDGER / survivors.name)
        run.command(f"resolver-input-{k}", [sys.executable, str(LEDGER / "gen_input.py"), str(k)])
        run.command(f"resolver-{k}", [resolver, str(k), str(target), f"rin{k}.txt"],
                    output=run.out / f"led{k}.raw")
        run.command(f"rebuild-ledger-{k}", [sys.executable, str(LEDGER / "build_ledger.py"), str(k)])
        ledger = run.out / f"ledger_a{k}.txt"
        identical(ledger, LEDGER / ledger.name)
        run.command(f"ledger-{k}", [sys.executable, str(LEDGER / "check_ledger.py"),
                                    str(k), ledger, survivors, "--gp", run.gp])

def read_scan(path, first, last):
    *rows, summary = path.read_text().splitlines()
    match = SUMMARY.fullmatch(summary)
    require(match is not None, f"bad scan summary in {path}")
    a, b, tested, count = map(int, match.groups()[:4])
    require((a, b) == (first, last) and 0 < tested <= b - a + 1, f"wrong coverage in {path}")
    require(all(re.fullmatch(r"hit \d+", row) for row in rows), f"malformed hit row in {path}")
    hits = [int(row.split()[1]) for row in rows]
    require(len(hits) == count, f"wrong scan hit count in {path}")
    return tested, hits

def scan(run, threads, selection):
    executable = run.build("scan", "validation/scan.cpp", cpp=True, flags=("-pthread",))
    binary_hash = hashlib.sha256(executable.read_bytes()).hexdigest()
    # A checkpoint belongs to this exact compiled scanner.
    code_hash = hashlib.sha256((ROOT / "validation/scan.cpp").read_bytes()).hexdigest()
    checkpoint = run.out / f"scan-{code_hash[:12]}-{binary_hash[:12]}"
    checkpoint.mkdir(exist_ok=True)
    upper = archived_ranges()
    if selection:
        require(1 <= selection <= len(upper), "choose an archived range from 1 to 473")
        intervals = [upper[selection - 1]]
    else:
        intervals = scan_prefix() + upper

    exact_primes = []
    for a, b, count, expected_hits in intervals:
        name = f"scan-{a}-{b}"
        path = checkpoint / f"{name}.stdout"
        if not path.exists():
            run.command(name, [executable, str(a), str(b), str(threads)], output=path)
        else:
            run.timing(name, 0, reused=True)
        tested, hits = read_scan(path, a, b)
        if expected_hits is not None:
            require(tested == count and hits == expected_hits, f"archived comparison failed on {a}..{b}")
        exact_primes.extend(classify_hits(a, b, hits))
    if not selection:
        earlier_primes = [p for p in TERMS[9][1] if p <= SIEVE_LIMIT]
        require(earlier_primes + exact_primes == TERMS[9][1], "exceptional scan prime list differs")
        print(f"Verified {SCAN_MAX - SCAN_MIN + 1:,} multipliers above the sieve cutoff.")
        print("The checked sieve prefix and the exceptional scan account for exactly nine primes.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("quick", "ordinary", "scan", "full"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--gp", default="gp")
    parser.add_argument("--threads", type=int, default=min(os.cpu_count() or 1, 8))
    parser.add_argument("--range", type=int, help="recompute only this archived range in scan mode")
    parser.add_argument("--reuse-pairs", action="store_true", help="verify and reuse pairs.bin in --out")
    args = parser.parse_args()
    if args.range is not None and (args.mode != "scan" or args.range < 1):
        parser.error("--range must be positive and used with scan")
    if not 1 <= args.threads <= 256:
        parser.error("--threads must be from 1 to 256")
    gp = str(Path(args.gp).resolve()) if "/" in args.gp else args.gp
    run = Run(args.out.resolve(), gp)
    start = perf_counter()
    if args.mode in ("quick", "full"):
        quick(run)
    if args.mode in ("ordinary", "full"):
        ordinary(run, args.reuse_pairs)
    if args.mode in ("scan", "full"):
        scan(run, args.threads, args.range)
    run.timing(f"total-{args.mode}", perf_counter() - start)

if __name__ == "__main__":
    main()
