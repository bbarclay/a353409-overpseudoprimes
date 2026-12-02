"""Check the mod-8 classification by exact integer arithmetic. Python 3.9+."""
from math import gcd, isqrt, prod


def odd_divisors(n):
    return sorted({v for k in range(1, isqrt(n)+1) if n % k == 0
                   for v in (k, n//k)})


def mobius(n):
    count = 0
    p = 2
    while p*p <= n:
        if n % p == 0:
            n //= p
            if n % p == 0:
                return 0
            count += 1
        p += 1
    return (-1)**(count + (n != 1))


def mobius_product(m, value):
    numerator = denominator = 1
    for d in odd_divisors(m):
        sign = mobius(m//d)
        if sign == 1:
            numerator *= value(d)
        elif sign == -1:
            denominator *= value(d)
    quotient, rem = divmod(numerator, denominator)
    if rem:
        raise ArithmeticError("Expected an integer quotient")
    return quotient


def norm(d, sign):
    # N((sign*(1+i))**d - 1), for odd d.
    cos_sign = 1 if d % 8 in (1,7) else -1
    return 2**d + 1 - sign*cos_sign*2**((d+1)//2)


def halves(m):
    return tuple(mobius_product(m, lambda d: norm(d, s)) for s in (-1,1))


def order_check(p, order):
    # The example primes fit trial division into a short demonstration.
    if p < 3 or p % 2 == 0 or any(p%t == 0 for t in range(3,isqrt(p)+1,2)):
        raise ArithmeticError("Composite witness")
    if pow(2,order,p)!=1 or any(pow(2,order//q,p)==1
                                for q in odd_divisors(order) if q>1):
        raise ArithmeticError("Incorrect multiplicative order")


def main():
    for m in range(1,10000,2):
        u,v=halves(m)
        # Φ_(4m)(2) follows from the factorization of 4**m + 1.
        c=mobius_product(m,lambda d: 4**d+1)
        if u*v!=c or gcd(u,v)!=1:
            raise ArithmeticError((m,"factorization"))
        if mobius(m)!=0:
            expected=[1,5]
        elif m%9==0 and gcd(m//9,6)==1 and mobius(m//9)!=0:
            expected=[5,5]
        else:
            expected=[1,1]
        if sorted([u%8,v%8])!=expected:
            raise ArithmeticError((m,"residues"))
    print("Verified all 5000 odd m through 9999, including both norm factors.")
    for n,pair in {
        18:(37,109),90:(181,29247661),198:(42373,235621),
        666:(13441213,449818591141),1962:(17951056093,49346313013)
    }.items():
        for p in pair:
            order_check(p,2*n)
            if p%8!=5 or pow(2,n,p)!=p-1:
                raise ArithmeticError((n,p))
        print(n, pair)


if __name__=="__main__":
    main()
