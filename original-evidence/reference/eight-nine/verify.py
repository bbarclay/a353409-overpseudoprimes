"""Verify the global minimum of a base-2 overpseudoprime with eight or nine distinct primes.

Requires python-flint and a C++17 compiler with unsigned __int128 (e.g. GCC or
Clang on Linux). Run python verify.py in the extracted directory.
"""
import argparse
import ctypes
import json
import os
import struct
import subprocess
from collections import Counter
from functools import cache
from math import gcd, prod
from pathlib import Path
from tempfile import TemporaryDirectory

from flint import fmpz

EIGHT = 98117433931341406381352476618801951316878459720486433149
FIRST_EIGHT = (369637, 739273, 1108909, 8131993, 12197989, 20699617, 137134957, 1149937597)
NINTH = 12770184529
NINE = 1252977736815195675988249271013258909221812482895905512953752551821
HERE = Path(__file__).resolve().parent


def iroot(x, degree):
    """Floor of the positive integer degree-th root. No floating point."""
    low, high = 0, 1 << ((x.bit_length() + degree-1)//degree)
    while low + 1 < high:
        mid = (low + high)//2
        if mid**degree <= x:
            low = mid
        else:
            high = mid
    return high if high**degree <= x else low


@cache
def prime_divisors(x):
    factors = []
    d = 2
    while d*d <= x:
        if x%d == 0:
            factors.append(d)
            while x%d == 0:
                x //= d
        d += 1 if d==2 else 2
    if x > 1:
        factors.append(x)
    return factors


def prime_has_order(p, order):
    return (bool(fmpz(p).is_prime()) and pow(2,order,p)==1
            and all(pow(2,order//q,p)!=1 for q in prime_divisors(order)))


def primitive_part(order):
    # Every prime with order properly dividing m divides 2^(m/q)-1 for
    # some prime q|m. Remove its entire power from 2^m-1.
    value = 2**order-1
    for q in prime_divisors(order):
        earlier = 2**(order//q)-1
        common = gcd(value,earlier)
        while common > 1:
            value //= common
            common = gcd(value,earlier)
    return value


def remove_all(value, primes):
    for p in primes:
        if value % p:
            raise ValueError("Claimed prime does not divide the integer")
        while value % p == 0:
            value //= p
    return value


def load_certificates():
    rows = json.loads((HERE/'factorizations.json').read_text())
    certificates = {}
    for name, values in rows.items():
        order = int(name)
        primes = sorted(map(int,values))
        if len(set(primes)) != len(primes):
            raise ValueError(f"Repeated prime in certificate for {order}")
        if not all(prime_has_order(p,order) for p in primes):
            raise ValueError(f"Invalid prime or order in certificate for {order}")
        if remove_all(primitive_part(order),primes) != 1:
            raise ValueError(f"Missing divisor in certificate for {order}")
        certificates[order] = primes
    return certificates


def load_backend(work):
    so = work/'scan.so'
    cmd = [os.getenv("CXX","c++"),"-O3","-std=c++17","-shared","-fPIC",
           str(HERE/'scan.cpp'),"-o",str(so)]
    subprocess.run(cmd,check=True)
    backend = ctypes.CDLL(str(so))
    backend.write_orders.argtypes = [ctypes.c_uint32,ctypes.c_char_p]
    backend.write_orders.restype = ctypes.c_int
    backend.next_possible_prime.argtypes = [ctypes.c_uint64]*3
    backend.next_possible_prime.restype = ctypes.c_uint64
    return backend


def partial_groups(backend, work, bound, target, k):
    path = work/'orders.bin'
    if backend.write_orders(bound,os.fsencode(path)) != 0:
        raise IOError("Order sieve failed")
    smallest_limit = iroot(target,k)
    groups = {}
    with path.open('rb') as stream:
        while chunk := stream.read(8 * 32768):
            for p,order in struct.iter_unpack('=II',chunk):
                if p <= smallest_limit:
                    groups.setdefault(order,[]).append(p)
                elif order in groups and len(groups[order]) < k:
                    groups[order].append(p)
    return {m: ps[:k] for m,ps in groups.items()}


def resolve(order, primes, bound, certificates, backend, target, k):
    if order in certificates:
        return certificates[order][:k],"full factorization"
    if len(primes)==k:
        return primes,"sieve supplied enough factors"
    if order<=1200:
        left = remove_all(primitive_part(order),primes)
        needed = k-len(primes)
        if left < (bound+1)**needed or (needed>1 and fmpz(left).is_prime()):
            return [],"size or primality of remaining integer"
    low = bound+1
    while len(primes)<k:
        high = iroot(target//prod(primes),k-len(primes))
        if low > high:
            break
        if not (43 < low <= high < 2**63 and order < 2**31):
            raise ArithmeticError("Candidate range falls outside C++ integer bounds")
        p = backend.next_possible_prime(order,low,high)
        if not p:
            break
        if not (low <= p <= high and (p-1)%order == 0):
            raise ArithmeticError("Backend returned out-of-range candidate")
        if prime_has_order(p,order):
            primes.append(p)
        low = p+1
    return primes,"progression exhausted or requested factor count located"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sieve-limit',type=int)
    parser.add_argument('--factors',type=int,choices=(8,9),default=8)
    args = parser.parse_args()
    k = args.factors
    target = EIGHT if k==8 else NINE
    expected = FIRST_EIGHT if k==8 else (*FIRST_EIGHT,NINTH)
    bound = args.sieve_limit or (30_000_000 if k==8 else 65_000_000)
    if not iroot(target,k) <= bound <= 100_000_000:
        parser.error("sieve limit must cover the required root and be at most 100 million")
    if prod(expected) != target or not all(prime_has_order(p,369636) for p in expected):
        raise ValueError("Witness failed")
    certificates = load_certificates()
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        backend = load_backend(work)
        groups = partial_groups(backend,work,bound,target,k)
        print("Possible common orders from the smallest prime:",len(groups),flush=True)
        status = Counter()
        matches = []
        for order, primes in groups.items():
            lower = prod(primes) * (bound+1)**(k-len(primes))
            if lower > target:
                continue
            first,method = resolve(order,primes,bound,certificates,backend,target,k)
            status[method] += 1
            if len(first)==k and prod(first)<=target:
                matches.append((order,tuple(first),prod(first)))
        print("Orders surviving the initial product bound:",sum(status.values()))
        print("Search finishes:",dict(sorted(status.items())))
        print("All orders with a qualifying product:",matches)
        if matches != [(369636,expected,target)]:
            raise ArithmeticError("Exhaustive search does not match the asserted minimum")
        print("Verified exact minimum:",target)


if __name__ == '__main__':
    main()
