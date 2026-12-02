import re
from pathlib import Path
from math import gcd
import hashlib
p=Path(__file__).resolve().parent
a=(p/'1147-rerun.txt').read_text()
b=(p/'initial/search_1147_result.txt').read_text()
def value(s):
 return int(re.search(r'Product modulo residual = (\d+)',s).group(1))
assert value(a)==value(b)
C=3*(2**1147+1)//((2**31+1)*(2**37+1)*305771849)
assert gcd(value(a),C)==1 and all(f'Batch {i}/16, cumulative gcd 1' in a for i in range(1,17))
B=2294*2**42+1
assert B**19<C<B**20
print('Exact modular product identical to the saved calculation. GCD = 1.')
print('Covered all',2**42,'indices through',B)
print('The number of distinct first-appearance primes at exponent 1147 is between 3 and 20 inclusive.')
print('SHA-256 of the product residue (ASCII, without newline)',hashlib.sha256(str(value(a)).encode()).hexdigest())
