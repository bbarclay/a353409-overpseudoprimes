"""Recompute all 473 exceptional-order ranges with separate radix-2^60 arithmetic.

Pass the original archive's ten/run-evidence/passed_ranges.tsv. The output
reports every recomputed work interval with its independently determined
survivor count and its list of congruence hits.
"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import subprocess
import sys
from math import prod

ORDER = 369636
TARGET = 220234821729163723760451202150015761392848131842422766258893226606689972831789742141
NINE = (369637,739273,1108909,8131993,12197989,20699617,137134957,1149937597,12770184529)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    args = ArgumentParser(description=__doc__)
    args.add_argument("reference", type=Path)
    args.add_argument("--threads", type=int, default=8)
    selected = args.parse_args()
    require(selected.threads > 0, "Thread count must be positive")
    here = Path(__file__).resolve().parent
    first = (10**15 - 1)//ORDER+1
    last = (TARGET//prod(NINE)-1)//ORDER
    total = 0
    reported = []
    with TemporaryDirectory() as scratch:
        exe = Path(scratch)/"radix60"
        subprocess.run(["c++", "-O3", "-std=c++17", "-march=native", "-fopenmp",
                        str(here/"radix60.cpp"), "-o", str(exe)], check=True)
        with selected.reference.open() as reference:
            records = list(csv.DictReader(reference, delimiter="\t"))
        for idx, row in enumerate(records, 1):
            a, b = int(row["first_k"]), int(row["last_k"])
            require(a == first and a <= b <= last, "Invalid interval covering")
            answer = subprocess.run([str(exe), str(a), str(b), "32768", str(selected.threads)],
                                    capture_output=True, text=True, check=True)
            lines = answer.stdout.splitlines()
            hits = sorted(int(s.split()[1]) for s in lines[:-1] if s.startswith("hit "))
            expected = sorted(int(n) for n in row["hit_moduli"].split(",") if n)
            summary = lines[-1].split()
            require(summary[:6] == ["range", f"{a}..{b}", "candidates",
                row["moduli_after_presieve"],"hits",row["negative_one_residues"]],
                "Different survivor count or number of hits")
            require(hits == expected, "Different congruence hits")
            require(all((p-1)%ORDER == 0 and a <= (p-1)//ORDER <= b
                        and pow(2, ORDER//2, p) == p-1 for p in hits),
                    "Reported hit failed direct integer recheck")
            total += int(summary[3])
            first = b+1
            reported.extend(hits)
            print(idx, lines[-1], *hits, flush=True)
    require(first == last+1 and len(records) == 473, "Incomplete scan")
    print(f"All {len(records)} ranges and {total} tested residues agree. {len(reported)} hits.")

if __name__ == "__main__":
    main()
