// scan n=M*k+1, k in [k0,k1], sieve by primes<=Z (not dividing M), test 2^M==1 mod n (Montgomery). print hits.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static inline u64 mm(u64 a,u64 b,u64 n,u64 ni){u128 t=(u128)a*b;u64 m=(u64)t*ni;u64 u=(u64)((t+(u128)m*n)>>64);return u>=n?u-n:u;}
int main(int c,char**v){u64 M=strtoull(v[1],0,10),k0=strtoull(v[2],0,10),k1=strtoull(v[3],0,10);u64 Z=1<<20;
 char*s=calloc(Z+1,1);u64*pr=malloc(8*Z);u64*nx=malloc(8*Z);int np=0;
 for(u64 i=2;i<=Z;i++)if(!s[i]){for(u64 j=i*i;j<=Z;j+=i)s[j]=1;if(M%i)pr[np++]=i;}
 for(int i=0;i<np;i++){u64 q=pr[i];// k ≡ -M^{-1} mod q, first k>=k0
   int64_t a=M%q,g=q,x=0,x1=1;while(a){int64_t t=g/a,r=g-t*a;g=a;a=r;r=x-t*x1;x=x1;x1=r;} u64 iv=((x%(int64_t)q)+q)%q; u64 r=(q-iv)%q; // k≡r
   u64 k=k0+((r+q-(k0%q))%q); nx[i]=k;}
 int nb=0;int bits[64];for(u64 e=M;e;e>>=1)bits[nb++]=e&1;
 const u64 SEG=1<<23;char*b=malloc(SEG);u64 tested=0,hits=0;u64 rep=(k1-k0)/50+1,nextrep=k0+rep;
 for(u64 lo=k0;lo<=k1;lo+=SEG){u64 hi=lo+SEG-1;if(hi>k1)hi=k1;memset(b,0,hi-lo+1);
  for(int i=0;i<np;i++){u64 q=pr[i],k=nx[i];for(;k<=hi;k+=q)b[k-lo]=1;nx[i]=k;}
  for(u64 k=lo;k<=hi;k++)if(!b[k-lo]){u64 n=M*k+1;tested++;
    u64 ni=n;for(int t=0;t<5;t++)ni*=2-n*ni; ni=-ni; // -n^-1 mod 2^64
    u64 one=(u64)(-n)%n; u64 x=one<<1; if(x>=n)x-=n; // mont(2)
    for(int j=nb-2;j>=0;j--){x=mm(x,x,n,ni);if(bits[j]){x<<=1;if(x>=n)x-=n;}}
    if(x==one){hits++;printf("hit %llu\n",(unsigned long long)n);fflush(stdout);}}
  if(hi>=nextrep){fprintf(stderr,"progress k=%llu tested=%llu hits=%llu\n",(unsigned long long)hi,(unsigned long long)tested,(unsigned long long)hits);nextrep+=rep;}}
 printf("DONE M=%llu k=[%llu,%llu] tested=%llu hits=%llu\n",(unsigned long long)M,(unsigned long long)k0,(unsigned long long)k1,(unsigned long long)tested,(unsigned long long)hits);}
