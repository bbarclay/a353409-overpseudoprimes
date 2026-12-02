"""Check arithmetic statements in the audit against the included witness and first-appearance records."""
from math import prod
from pathlib import Path
import json
from flint import fmpz
from sympy import factorint

HERE=Path(__file__).resolve().parent
def require(condition, message):
    if not condition: raise ArithmeticError(message)

def main():
    w = json.loads((HERE/'larger_witnesses.json').read_text())
    for key,row in sorted(w.items(), key=lambda kv:int(kv[0])):
        k=int(key);d=row['order'];ps=list(map(int,row['primes']))
        require(len(ps)==len(set(ps))==k and prod(ps)==int(row['product']), f'Bad {k}-prime product')
        for p in ps:
            require(fmpz(p).is_prime() and pow(2,d,p)==1 and
                    all(pow(2,d//q,p)!=1 for q in factorint(d)),f'Wrong order or prime factor at {k}')
        print('k',k,'verified witness with',len(str(prod(ps))),'digits and period',d)
    T=int(w['10']['product'])
    public = 179956551781727855312421540307439274354787884732076665324030222904473503226859514812761627444155634285996836425340835804928330642219771987560340607234606554205389
    require((2**538+1) == 5*public and len(str(public))==162,'Incorrect old bound')
    small=215917875
    require(small**10<=T<(small+1)**10,'Incorrect tenth root')
    # Keep this quick check separate from the exhaustive minimality computations.
    early=[2047,13421773,14073748835533,1376414970248942474729,48663264978548104646392577273,
        294413417279041274238472403168164964689,98117433931341406381352476618801951316878459720486433149,
        1252977736815195675988249271013258909221812482895905512953752551821,T]
    for k,(v,d) in enumerate(zip(early,[11,52,92,1076,397,1572,369636,369636,26140]),2):
        require(pow(2,d,v)==1 and all(pow(2,d//q,v)!=1 for q in factorint(d)), f'Bad period at k={k}')
        fits=any(d%j==0 and fmpz(d//j).is_prime() for j in (1,4,12))
        require(fits==(k<10),'Unexpected pattern')
    rows = json.loads((HERE/'prime_counts.json').read_text())['rows']
    rows={row['n']:row for row in rows}
    require(all(rows[n]['exact_count'] is not None and rows[n]['exact_count']<10 for n in range(538))
            and rows[538]['exact_count']==10, 'Earliest exponent disagrees')
    refs=list(map(int,rows[538]['primes']))
    require(len(refs)==10 and prod(refs)==public,'Old bound differs from 538 factors')
    for p in refs:
        require(fmpz(p).is_prime() and pow(2,538,p)==p-1 and
                all(pow(2,1076//q,p)!=1 for q in factorint(1076)),'Old bound has an invalid prime')
    print('Public 162-digit comparison equals (2^538+1)/5 and is the product of ten order-1076 primes.')
    print('Earliest exponent with >=10 fresh primes is 538. The smallest product occurs at 13070.')
    print('Orders at k=2 to 9 fit p, 4p or 12p. The order at k=10 is 26140 = 4*5*1307.')
if __name__=='__main__':main()
