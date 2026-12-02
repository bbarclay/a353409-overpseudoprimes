// count primes p=L*k+1, k<=K, and list those with ord_2(p)==L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static u64 pw(u64 b,u64 e,u64 m){u64 r=1%m;b%=m;while(e){if(e&1)r=(u128)r*b%m;b=(u128)b*b%m;e>>=1;}return r;}
static int64_t inv(int64_t a,int64_t m){int64_t g=m,x=0,x1=1,a1=a%m;while(a1){int64_t q=g/a1,t=g-q*a1;g=a1;a1=t;t=x-q*x1;x=x1;x1=t;}return ((x%m)+m)%m;}
int main(int c,char**v){u64 L=strtoull(v[1],0,10),K=strtoull(v[2],0,10);
 int nf=0;u64 pf[20];{u64 t=L;for(u64 q=2;q*q<=t;q++)if(t%q==0){pf[nf++]=q;while(t%q==0)t/=q;}if(t>1)pf[nf++]=t;}
 u64 maxn=L*K+1, s=(u64)sqrtl((long double)maxn)+2;
 char*sv=calloc(s+1,1);u64*pr=malloc(sizeof(u64)*(s/2+10));u64*nx=malloc(sizeof(u64)*(s/2+10));int np=0;
 for(u64 i=2;i<=s;i++)if(!sv[i]){if(L%i)pr[np++]=i;for(u64 j=i*i;j<=s;j+=i)sv[j]=1;}
 for(int i=0;i<np;i++){u64 q=pr[i];u64 k0=(q-inv(L%q,q))%q; if(k0==0)k0=q; /* k>=1 */ nx[i]=k0;}
 const u64 SEG=1<<24;char*b=malloc(SEG);u64 cnt=0,hits=0;
 for(u64 lo=1;lo<=K;lo+=SEG){u64 hi=lo+SEG-1;if(hi>K)hi=K;memset(b,0,hi-lo+1);
  for(int i=0;i<np;i++){u64 q=pr[i],k=nx[i];for(;k<=hi;k+=q){ if(L*k+1!=q) b[k-lo]=1;} nx[i]=k;}
  for(u64 k=lo;k<=hi;k++)if(!b[k-lo]){u64 p=L*k+1;cnt++;
   if(pw(2,L,p)==1){int ok=1;for(int j=0;j<nf;j++)if(pw(2,L/pf[j],p)==1){ok=0;break;}
    if(ok){hits++;printf("hit %llu\n",(unsigned long long)p);fflush(stdout);}}}}
 printf("L=%llu K=%llu primes=%llu exact_order_hits=%llu\n",(unsigned long long)L,(unsigned long long)K,(unsigned long long)cnt,(unsigned long long)hits);}
