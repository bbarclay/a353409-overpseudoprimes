#!/usr/bin/env python3
"""Verify a minimality ledger for A353409 using integer arithmetic only.
Usage: python check_ledger.py <k> <ledger file> <survivor list>
Each ledger line: DISPOSITION L X count p1 ... p_count
The line asserts: the listed primes are all the primes of exact order L that are <= X.
This checker verifies everything except that completeness claim, which is what the
search programs establish (rerun resolve_exact.c / up.c to verify it)."""
import sys
sys.set_int_max_str_digits(0)
from math import prod
from sympy import isprime, primefactors, divisors, mobius, integer_nthroot
VALUES={8:98117433931341406381352476618801951316878459720486433149,
 9:1252977736815195675988249271013258909221812482895905512953752551821,
 10:220234821729163723760451202150015761392848131842422766258893226606689972831789742141}
k=int(sys.argv[1]); N=VALUES[k]
B,_=integer_nthroot(N,k); assert B**k<=N<(B+1)**k
def phi2(L):
    num=den=1
    for d in divisors(L):
        mu=mobius(L//d)
        if mu==1: num*=2**d-1
        elif mu==-1: den*=2**d-1
    return num//den
def exact_order(p,L,pf): return pow(2,L,p)==1 and all(pow(2,L//q,p)!=1 for q in pf)
surv={int(l.split()[0]) for l in open(sys.argv[3])}
seen=set(); counts={}; winners=[]
for line in open(sys.argv[2]):
    a=line.split(); disp=a[0]; L,X,c=int(a[1]),int(a[2]),int(a[3]); ps=list(map(int,a[4:]))
    assert L not in seen and L in surv, f"period {L} duplicated or not a survivor"; seen.add(L)
    assert len(ps)==c==len(set(ps)) and ps==sorted(ps)
    pf=primefactors(L)
    assert all(isprime(p) and exact_order(p,L,pf) for p in ps), f"bad prime at {L}"
    K=prod(ps); r=k-c
    if disp=="ELIM_BOUND":
        assert r>=0 and all(p<=X for p in ps) and K*(X+1)**r>N, L
    elif disp=="ELIM_COFACTOR":
        C=phi2(L)
        for p in ps: assert C%p==0; C//=p
        q=max(pf)
        while C%q==0: C//=q
        assert r>=1 and all(p<=X for p in ps) and C<(X+1)**r, L
    elif disp=="FACTORED":
        C=phi2(L)
        for p in ps: assert C%p==0; C//=p
        q=max(pf)
        while C%q==0: C//=q
        assert C==1, f"Phi_{L}(2) not completely factored by listed primes"
        assert c<k or prod(ps[:k])>N, L
    elif disp=="SCAN":
        assert r==1 and all(p<=X for p in ps) and K*(X+1)>N, L
    elif disp=="FULL":
        assert c==k and X==ps[-1]
        if K==N: winners.append(L)
        else: assert K>N, f"SMALLER VALUE FOUND at period {L}"
    else: raise SystemExit("unknown disposition "+disp)
    counts[disp]=counts.get(disp,0)+1
assert seen==surv, f"{len(surv-seen)} survivors have no ledger line"
assert len(winners)==1
print(f"a({k}): cutoff {B}; {len(surv)} surviving periods, each with exactly one terminal record: {counts}")
print(f"a({k}) = {N}; unique period attaining it: {winners[0]}.  LEDGER OK")
