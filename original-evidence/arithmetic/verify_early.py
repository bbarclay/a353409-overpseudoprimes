"""Independently group freshly checked prime orders to reconstruct A353409 for k=2,...,7.

Read the packed little-endian uint64 (period << 32 | prime) stream produced by
the ten-prime verifier. Use a safe bound on every other prime rather than
factoring 2^d-1. Python integer powers and FLINT check each final prime.
"""
from array import array
from pathlib import Path
from math import prod, gcd
import argparse
from flint import fmpz
from sympy import integer_nthroot, factorint

targets=[2047,13421773,14073748835533,1376414970248942474729,
         48663264978548104646392577273,294413417279041274238472403168164964689]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('orders',type=Path);args=ap.parse_args()
    R=100_000_000
    max_low=int(integer_nthroot(targets[-1],7)[0])
    ps={}
    with args.orders.open('rb') as s:
        done=False
        while not done:
            chunk=array('Q');chunk.frombytes(s.read(8*65536))
            if not chunk:raise ValueError('prime stream truncated')
            for row in chunk:
                p=row & 0xffffffff; d=row >>32
                if p>R:
                    done=True;break
                if p<=max_low:
                    group=ps.setdefault(d,[])
                    if len(group)<7:group.append(p)
                elif d in ps and len(ps[d])<7:
                    ps[d].append(p)
    for k,T in enumerate(targets,2):
        cutoff=int(integer_nthroot(T,k)[0])
        winners=[];probed=0;orders=0
        for d,group in ps.items():
            if group[0]>cutoff:continue
            found=group[:k]
            P=prod(found)
            if P*(R+1)**(k-len(found))>T:continue
            orders+=1
            if len(found)<k:
                facts=list(factorint(d))
                stride=d if d%2==0 else 2*d
                p=1+((R-1)//stride+1)*stride
                while len(found)<k:
                    upper=int(integer_nthroot(T//P,k-len(found))[0])
                    if p>upper:break
                    if d<1500:
                        rem=(1<<d)-1
                        for q in facts:
                            small=(1<<(d//q))-1
                            while (c:=gcd(small,rem))>1:rem//=c
                        for v in found:
                            while rem%v==0:rem//=v
                        if rem<p**(k-len(found)) or (k-len(found)>1 and fmpz(rem).is_prime()):break
                    while p<=upper:
                        probed+=1
                        if pow(2,d,p)==1 and fmpz(p).is_prime() and all(pow(2,d//q,p)!=1 for q in facts):break
                        p+=stride
                    if p>upper:break
                    found.append(p);P*=p;p+=stride
            if len(found)==k and P<=T:winners.append((d,P))
        assert len(winners)==1 and winners[0][1]==T
        print('factor_count',k,'exact_minimum',T,'order',winners[0][0],'resolved_orders',orders,'additional_moduli_tested',probed,flush=True)
if __name__=='__main__':main()
