"""Prove the minimum base-2 overpseudoprime with ten distinct prime factors.

Requires Python 3.10+, python-flint, a C++17 compiler, and GMP development
headers. The default last stage uses portable integer arithmetic. To accelerate
it on a compatible Linux CPU use --threads 8 --avx512. All intervals include
their endpoints.
"""
import argparse
import ctypes
import json
import os
import struct
import subprocess
from collections import Counter
from functools import cache
from math import gcd, isqrt, prod
from pathlib import Path
from tempfile import TemporaryDirectory

from flint import fmpz

HERE = Path(__file__).resolve().parent
T = 220234821729163723760451202150015761392848131842422766258893226606689972831789742141
R = 1_000_000_000
D = 369636
SEED = (369637,739273,1108909,8131993,12197989,20699617,137134957,1149937597,12770184529)
WITNESS = (26141,182981,392101,12494921,40778401,105971561,725724821,102145892581,1062982786321,27598640440321)


@cache
def divisors_of_order(d):
    primes = []
    q = 2
    while q*q <= d:
        if d%q == 0:
            primes.append(q)
            while d%q == 0:
                d //= q
        q += 1 if q == 2 else 2
    if d > 1:
        primes.append(d)
    return primes


def prime_has_order(p, d):
    return (p > 2 and fmpz(p).is_prime() and pow(2,d,p) == 1
            and all(pow(2,d//q,p) != 1 for q in divisors_of_order(d)))


def root(x, k):
    low, high = 0, 1 << ((x.bit_length()+k-1)//k)
    while low+1 < high:
        middle = (low+high)//2
        if middle**k <= x:
            low = middle
        else:
            high = middle
    return high if high**k <= x else low


def primitive_part(d):
    z = 2**d-1
    for q in divisors_of_order(d):
        w = 2**(d//q)-1
        while (c := gcd(z,w)) > 1:
            z //= c
    return z


def strip(z, primes):
    for p in primes:
        if z%p:
            raise ArithmeticError("Inconsistent factor")
        while z%p == 0:
            z //= p
    return z


def load_certificates():
    result = {}
    for key, values in json.loads((HERE/'factorizations.json').read_text()).items():
        d = int(key)
        ps = sorted(map(int,values))
        if len(ps) != len(set(ps)) or not all(prime_has_order(p,d) for p in ps):
            raise ArithmeticError(f"Bad prime certificate at {d}")
        if strip(primitive_part(d),ps) != 1:
            raise ArithmeticError(f"Incomplete certificate at {d}")
        result[d] = ps
    return result


def build(work, avx):
    compiler = os.getenv('CXX','c++')
    def compile_file(source, destination, extra=()):
        subprocess.run([compiler,'-std=c++17','-O3',str(HERE/source),
                        '-o',str(work/destination),*extra],check=True)
    compile_file('prime_orders.cpp','orders')
    compile_file('check_orders.cpp','check')
    compile_file('shortlist.cpp','shortlist',('-lgmpxx','-lgmp'))
    compile_file('scan_advanced.cpp','scan.so',('-shared','-fPIC'))
    if avx:
        compile_file('exceptional_avx512.cpp','vector',('-march=native','-fopenmp'))
    fun = ctypes.CDLL(str(work/'scan.so')).first
    fun.argtypes = [ctypes.c_uint64]*3
    fun.restype = ctypes.c_uint64
    return fun


def scan_interval(scan, d, lo, hi):
    if not 5003 < lo <= hi < 2**62:
        raise ArithmeticError("Interval violates the scalar kernel bounds")
    while lo <= hi:
        p = scan(d,lo,hi)
        if not p:
            return
        if not lo <= p <= hi or (p-1)%d:
            raise ArithmeticError("Out-of-range hit")
        if prime_has_order(p,d):
            yield p
        lo = p+1


def ordinary(d, ps, certificates, scan):
    if d in certificates:
        return certificates[d][:10], 'complete factorization'
    if len(ps) < 10 and d <= 3000:
        remainder = strip(primitive_part(d),ps)
        needed = 10-len(ps)
        if remainder < (R+1)**needed or (needed > 1 and fmpz(remainder).is_prime()):
            return [], 'remainder bound'
    lo = R+1
    while len(ps) < 10:
        hi = root(T//prod(ps), 10-len(ps))
        if lo > hi:
            break
        p = next(scan_interval(scan,d,lo,hi),None)
        if p is None:
            break
        ps.append(p)
        lo = p+1
    return ps, 'progression search'


def exceptional(work, scan, small, args):
    high = T//prod(SEED)
    boundary = 10**15
    prefix = small + list(scan_interval(scan,D,R+1,boundary))
    if tuple(prefix) != SEED:
        raise ArithmeticError("First nine primes of the exceptional order differ")
    first_k = (boundary-1)//D+1
    last_k = (high-1)//D
    marks = []
    for start in range(first_k,last_k+1,1_000_000_000):
        stop = min(start+1_000_000_000-1,last_k)
        if args.avx512:
            out = subprocess.run([str(work/'vector'),str(start),str(stop),'32768',
                                  str(args.threads)],check=True,capture_output=True,text=True)
            for line in out.stdout.splitlines():
                if line.startswith('hit '):
                    p = int(line.split()[1])
                    if not start*D+1 <= p <= stop*D+1 or (p-1)%D:
                        raise ArithmeticError("Vector hit outside its interval")
                    if prime_has_order(p,D):
                        marks.append(p)
        else:
            marks.extend(scan_interval(scan,D,start*D+1,stop*D+1))
        if marks:
            break
        if (start-first_k)//1_000_000_000 % 25 == 0:
            print('Verified exceptional interval through multiplier',stop,flush=True)
    return sorted(prefix+marks)[:10]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads',type=int,default=4)
    parser.add_argument('--avx512',action='store_true')
    args = parser.parse_args()
    if args.threads < 1:
        parser.error('threads must be positive')
    if prod(WITNESS)!=T or not all(prime_has_order(p,26140) for p in WITNESS):
        raise ArithmeticError("Candidate factorization failed")
    if not all(prime_has_order(p,D) for p in SEED):
        raise ArithmeticError("Nine-prime witness failed")
    certificates = load_certificates()
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        scan = build(work,args.avx512)
        data = work/'orders.bin'
        subprocess.run([str(work/'orders'),str(R),str(data)],check=True)
        subprocess.run([str(work/'check'),str(R),str(data)],check=True)
        groups = work/'possible.txt'
        subprocess.run([str(work/'shortlist'),str(R),str(root(T,10)),str(T),
                        str(data),str(groups)],check=True)
        matches = []
        exception = None
        counts = Counter()
        for line in groups.read_text().splitlines():
            d,*ps = map(int,line.split())
            if d==D:
                exception=ps
                continue
            primes,method = ordinary(d,ps,certificates,scan)
            counts[method] += 1
            if len(primes)==10 and prod(primes)<=T:
                matches.append((d,prod(primes)))
        if exception is None or matches != [(26140,T)]:
            raise ArithmeticError(f"Unexpected ordinary periods: {matches}")
        print('Ordinary periods concluded:',dict(counts),flush=True)
        primes = exceptional(work,scan,exception,args)
        if len(primes)==10:
            matches.append((D,prod(primes)))
        print('Exact minimum and period:',min((v,d) for d,v in matches))


if __name__=='__main__':
    main()
