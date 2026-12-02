"""Independent second implementation of the exhaustive ten-prime search.
Supply the record file emitted by the main verifier. Uses Python 3, python-flint,
SymPy, C++17 and GMP. To scan the exceptional order in full, pass --full.
"""
import argparse
import ctypes
import json
import math
import subprocess
import tempfile
from pathlib import Path
from flint import fmpz
from sympy import divisors, factorint, integer_nthroot, mobius

TARGET = 220234821729163723760451202150015761392848131842422766258893226606689972831789742141
SIEVE_LIMIT = 750_000_000
EXCEPTION = 369_636
HERE = Path(__file__).resolve().parent


def primitive_part(order):
    indices = divisors(order)
    top = math.prod(2**d - 1 for d in indices if mobius(order//d) == 1)
    bottom = math.prod(2**d - 1 for d in indices if mobius(order//d) == -1)
    value, rem = divmod(top, bottom)
    if rem:
        raise ArithmeticError('Nonintegral cyclotomic value')
    while (common := math.gcd(order, value)) > 1:
        value //= common
    return value


def true_order(p, d, divisors_of_order):
    return (bool(fmpz(p).is_prime()) and pow(2,d,p)==1 and
            all(pow(2, d//q, p)!=1 for q in divisors_of_order))


def verify_certificates():
    hints = json.loads((HERE/'hints.json').read_text())
    certified = {}
    for key, values in hints.items():
        d = int(key)
        primes = sorted(map(int,values))
        orders = list(factorint(d))
        z = primitive_part(d)
        if len(primes) != len(set(primes)):
            raise ValueError(d)
        for p in primes:
            if z%p or not true_order(p,d,orders):
                raise ValueError((d,p))
            while z%p == 0:
                z //= p
        if z != 1:
            raise ValueError((d,'incomplete certificate'))
        certified[d] = primes
    return certified


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument('orders',type=Path)
    options.add_argument('--full',action='store_true')
    args=options.parse_args()
    certified = verify_certificates()
    matches = []
    exceptional = None
    with tempfile.TemporaryDirectory() as tmp:
        wd = Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'group.cpp'),
                        '-lgmpxx','-lgmp','-o',str(wd/'group')],check=True)
        subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC',str(HERE/'scan.cpp'),
                        '-o',str(wd/'scan.so')],check=True)
        with (wd/'shortlist').open('w') as output:
            subprocess.run([str(wd/'group'),str(args.orders)],check=True,stdout=output)
        test=ctypes.CDLL(str(wd/'scan.so')).first
        test.argtypes=[ctypes.c_uint64]*3
        test.restype=ctypes.c_uint64
        count=0
        for line in (wd/'shortlist').read_text().splitlines():
            d,*primes=map(int,line.split())
            count+=1
            if d in certified:
                primes=certified[d][:10]
            else:
                divs=list(factorint(d))
                start=SIEVE_LIMIT+1
                while len(primes)<10:
                    high=int(integer_nthroot(TARGET//math.prod(primes),10-len(primes))[0])
                    if d==EXCEPTION and not args.full:
                        high=min(high,150_000_000_000_000)
                    if high<start:
                        break
                    if high>=2**62 or start<=65000:
                        raise ValueError((d,'unsupported interval',start,high))
                    candidate=test(d,start,high)
                    if not candidate:
                        break
                    if not start<=candidate<=high or pow(2,d,candidate)!=1:
                        raise ArithmeticError((d,candidate))
                    if true_order(candidate,d,divs):
                        primes.append(candidate)
                    start=candidate+1
                if d==EXCEPTION and not args.full:
                    exceptional=primes.copy()
            if len(primes)==10 and math.prod(primes)<=TARGET:
                matches.append((d,primes,math.prod(primes)))
    print('Order groups surviving cost filter',count)
    print('Qualifying order groups',matches)
    if exceptional:
        print('Exceptional order prefix verified through 150000000000000',exceptional)


if __name__=='__main__':
    main()
