"""Verify fresh-prime counts of 2^n+1, including conservative lower bounds."""
import json, argparse
from pathlib import Path
from math import gcd, prod
from flint import fmpz
from sympy import factorint, divisors, mobius

def verify(row):
 n=row['n'];order=2*n
 primes=list(map(int,row['primes']))
 remainders=list(map(int,row['composite_residuals']))
 if n%4!=2 or any(a<2 for a in primes+remainders):raise ValueError(n)
 qs=list(factorint(order)); prod0=1
 mm=[(d,mobius(order//d)) for d in divisors(order)]
 val=prod((1<<d)-1 for d,mu in mm if mu==1)//prod((1<<d)-1 for d,mu in mm if mu==-1)
 while (c:=gcd(order,val))>1:val//=c
 for p in primes:
  if not fmpz(p).is_prime() or pow(2,n,p)!=p-1 or any(pow(2,order//q,p)==1 for q in qs):
   raise ValueError(('p',n))
  if gcd(p,prod0)!=1 or val%p:raise ValueError(n)
  while val%p==0:val//=p
  prod0*=p
 for c in remainders:
  if val%c or fmpz(c).is_prime() or fmpz(c).is_perfect_power() or gcd(c,prod0)!=1:
   raise ValueError(('residual',n))
  val//=c;prod0*=c
 if val!=1:raise ValueError(n)
 return len(primes)+2*len(remainders),not remainders

def main():
 a=argparse.ArgumentParser();a.add_argument('dataset');op=a.parse_args()
 rows=json.loads(Path(op.dataset).read_text())
 if len({r['n'] for r in rows})!=len(rows):raise ValueError('duplicate')
 cnt=0
 for row in rows:
  x,ex=verify(row);cnt+=ex
 print(f'{len(rows)} verified rows, {cnt} exact counts.')
if __name__=='__main__':main()
