# Prepare resolver input: for each surviving period, its prime factors and (when phi(L) <= 6000)
# the cofactor of Phi_L(2) after removing the known primes of order L and the intrinsic prime.
import sys, json
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
from sympy import totient, divisors, mobius, primefactors
k=int(sys.argv[1]); certs=set(map(int,json.load(open("certificates.json"))))
SCAN={10:{369636}}.get(k,set())
def phi2(L):
    num=den=1
    for d in divisors(L):
        mu=mobius(L//d)
        if mu==1: num*=2**d-1
        elif mu==-1: den*=2**d-1
    return num//den
out=open(f"rin{k}.txt","w"); n=0
for line in open(f"surv{k}.txt"):
    a=list(map(int,line.split())); L,m,ps=a[0],a[1],a[2:]
    if L in certs or L in SCAN: continue
    C=0
    if totient(L)<=6000:
        C=phi2(L)
        for p in ps: assert C%p==0; C//=p
        q=max(primefactors(L))
        while C%q==0: C//=q
    pf=primefactors(L)
    out.write(f"{L} {m} {C} {len(pf)} {' '.join(map(str,pf))} {' '.join(map(str,ps))}\n"); n+=1
print("k",k,"periods to resolver",n)
