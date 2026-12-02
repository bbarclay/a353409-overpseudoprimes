"""Independently recover all nine primes of order 369636 through 10^15."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from argparse import ArgumentParser
from flint import fmpz

D = 369636
SEED = [369637,739273,1108909,8131993,12197989,20699617,137134957,1149937597,12770184529]
def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("threads must be positive")
    top = (10**15-1)//D
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/"radix60"
        run(["c++","-O3","-std=c++17","-march=native","-fopenmp",
             str(Path(__file__).with_name("radix60.cpp")),"-o",str(exe)],check=True)
        answer = run([str(exe),"1",str(top),"32768",str(args.threads)],
                    check=True,capture_output=True,text=True)
    primes = []
    for line in answer.stdout.splitlines():
        if line.startswith("hit "):
            p = int(line.split()[1])
            if (p-1)%D or not 1 <= (p-1)//D <= top or pow(2,D//2,p) != p-1:
                raise ValueError("Inconsistent direct modular test")
            if fmpz(p).is_prime() and all(pow(2,D//q,p)!=1 for q in (2,3,30803)):
                primes.append(p)
    if sorted(primes) != SEED:
        raise ValueError(("Unexpected prime list",primes))
    print(answer.stdout.splitlines()[-1])
    print("All nine smallest primes in increasing order:", *sorted(primes))

if __name__=="__main__":
    main()
