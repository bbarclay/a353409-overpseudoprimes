// Exact-integer bound stage. Usage: stage1_exact <pairs.bin> <k> <N decimal> <out survivors>
// pairs.bin: sorted u64 keys (L<<32 | p) for every odd prime p < 10^9, L = ord_p(2).
// A period L is discarded only if (product of its primes below 10^9, smallest first, up to k)
// times (the smallest admissible progression values above 10^9 for the missing ones) > N, in exact arithmetic.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <gmp.h>
#include <limits.h>
typedef uint64_t u64;
int main(int c,char**v){
 if(c!=5 || ULONG_MAX!=UINT64_MAX) return 1;
 const u64 E=1000000000ULL; int k=atoi(v[2]); mpz_t N,P,t,B; mpz_inits(N,P,t,B,NULL); if(k<8 || k>10 || mpz_set_str(N,v[3],10)!=0 || mpz_sgn(N)<=0) return 1;
 mpz_root(B,N,k); // floor(N^(1/k))
 mpz_pow_ui(t,B,k); if(mpz_cmp(t,N)>0){fprintf(stderr,"root error\n");return 1;} mpz_add_ui(t,B,1); mpz_pow_ui(t,t,k); if(mpz_cmp(t,N)<=0){fprintf(stderr,"root error\n");return 1;}
 u64 Bc=mpz_get_ui(B);
 FILE*f=fopen(v[1],"rb"); if(!f || fseek(f,0,SEEK_END)!=0) return 1;
 long size=ftell(f); if(size<=0 || size%8!=0) return 1; size_t n=size/8; rewind(f);
 u64*key=malloc(8*n); if(!key || fread(key,8,n,f)!=n)return 1; fclose(f);
 FILE*o=fopen(v[4],"w"); if(!o) return 1; u64 rel=0,surv=0,groups=0;
 for(size_t i=0;i<n;){ u64 L=key[i]>>32; size_t j=i; while(j<n&&(key[j]>>32)==L)j++; groups++;
   u64 m=j-i, p1=key[i]&0xffffffffULL;
   if(p1<=Bc){ rel++; u64 M=(L&1)?2*L:L; u64 tk=m<(u64)k?m:(u64)k; mpz_set_ui(P,1);
     for(u64 a=0;a<tk;a++) mpz_mul_ui(P,P,key[i+a]&0xffffffffULL);
     if(m<(u64)k){ u64 k0=(E+M-1)/M; for(u64 a=0;a<(u64)k-m;a++){ mpz_set_ui(t,M); mpz_mul_ui(t,t,k0+a); mpz_add_ui(t,t,1); mpz_mul(P,P,t);} }
     if(mpz_cmp(P,N)<=0){ surv++; fprintf(o,"%llu %llu",(unsigned long long)L,(unsigned long long)tk); for(u64 a=0;a<tk;a++)fprintf(o," %llu",(unsigned long long)(key[i+a]&0xffffffffULL)); fprintf(o,"\n"); } }
   i=j; }
 if(fclose(o)!=0) return 1;
 free(key); gmp_printf("k=%d cutoff floor(N^(1/k))=%Zd primes=%zu distinct_periods=%llu relevant_periods=%llu survivors=%llu\n",k,B,n,(unsigned long long)groups,(unsigned long long)rel,(unsigned long long)surv); mpz_clears(N,P,t,B,NULL); return 0; }
