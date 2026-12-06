// Exact-integer survivor resolver. Usage: resolve_exact <k> <N decimal> <input> ; ledger lines on stdout.
// For period L with modulus M (L if even, 2L if odd) scan n = M*j+1 upward from 10^9.
// Invariant: every prime of exact order L that is <= X is in the list. Terminal decisions (exact):
//   ELIM_BOUND     K * (X+1)^r > N         (K = product of listed primes, r = k - count)
//   ELIM_COFACTOR  C < (X+1)^r             (C = remaining cofactor of Phi_L(2); r further primes cannot fit)
//   FULL           k primes found (the k smallest); product printed for comparison with N
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>
#include <limits.h>
#include <gmp.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static inline u64 mm(u64 a,u64 b,u64 n,u64 ni){u128 t=(u128)a*b;u64 m=(u64)t*ni;u64 u=(u64)((t+(u128)m*n)>>64);return u>=n?u-n:u;}
typedef struct{u64 n,ni,one;}Mt;
static Mt mk(u64 n){Mt z;z.n=n;u64 ni=n;for(int t=0;t<5;t++)ni*=2-n*ni;z.ni=-ni;z.one=(u64)(-n)%n;return z;}
static u64 mpow(u64 b,u64 e,Mt*z){u64 r=z->one,x=(u64)(((u128)(b%z->n)<<64)%z->n);while(e){if(e&1)r=mm(r,x,z->n,z->ni);x=mm(x,x,z->n,z->ni);e>>=1;}return r;}
static int isprime64(u64 n){ if(n<2)return 0; static const u64 sp[]={2,3,5,7,11,13,17,19,23,29,31,37};
 for(int i=0;i<12;i++){if(n%sp[i]==0)return n==sp[i];}
 u64 d=n-1;int s=0;while(!(d&1)){d>>=1;s++;} Mt z=mk(n); u64 mone=z.n-z.one;
 for(int i=0;i<12;i++){u64 x=mpow(sp[i],d,&z); if(x==z.one||x==mone)continue; int ok=0;for(int r=1;r<s;r++){x=mm(x,x,z.n,z.ni);if(x==mone){ok=1;break;}} if(!ok)return 0;}
 return 1;}
static char buf[1<<16];
int main(int argc,char**argv){
 if(argc!=4 || ULONG_MAX!=UINT64_MAX) return 1;
 const u64 E=1000000000ULL, CAP=4000000000ULL; int KK=atoi(argv[1]);
 mpz_t N,K,C,t; mpz_inits(N,K,C,t,NULL); if(KK<8 || KK>10 || mpz_set_str(N,argv[2],10)!=0) return 1;
 int sp[200],nsp=0; for(int i=3;i<1100;i++){int p=1;for(int j=2;j*j<=i;j++)if(i%j==0){p=0;break;}if(p)sp[nsp++]=i;}
 FILE*in=fopen(argv[3],"r"); if(!in) return 1; u64 L,m; int npf;
 int fields;
 while((fields=fscanf(in,"%" SCNu64 " %" SCNu64 " %65535s %d",&L,&m,buf,&npf))==4){
  if(L<2 || L>E || m>(u64)KK || npf<1 || npf>20) return 1;
  if(mpz_set_str(C,buf,10)!=0) return 1; int hasC=mpz_sgn(C)>0;
  u64 pf[20]; for(int i=0;i<npf;i++) if(fscanf(in,"%" SCNu64,&pf[i])!=1) return 1;
  u64 pr[64]; int np=0; mpz_set_ui(K,1);
  for(u64 i=0;i<m;i++){ if(fscanf(in,"%" SCNu64,&pr[np])!=1) return 1; mpz_mul_ui(K,K,pr[np]); np++; }
  u64 M=(L&1)?2*L:L; int r=KK-np; u64 k=(E+M-1)/M, kstart=k; const int BL=1<<14; static char mark[1<<14]; const char*res=0; u64 X=E;
  while(!res){
    if(r==0){X=pr[np-1];res="FULL";break;}
    u64 nb=M*k+1; X=nb-1;   // every prime of order L up to X is listed
    mpz_set_ui(t,nb); mpz_pow_ui(t,t,r);            // (X+1)^r
    if(hasC && mpz_cmp(C,t)<0){res="ELIM_COFACTOR";break;}
    mpz_mul(t,t,K); if(mpz_cmp(t,N)>0){res="ELIM_BOUND";break;}
    if(k-kstart>CAP){res="CAPPED";break;}
    memset(mark,0,BL);
    for(int i=0;i<nsp;i++){u64 q=sp[i]; if(M%q==0)continue; u64 a=M%q, tt=(a*(k%q)+1)%q, inv=1;{u64 b=a,e=q-2;while(e){if(e&1)inv=inv*b%q;b=b*b%q;e>>=1;}}
      u64 j=((q-tt)%q)*inv%q; for(;j<(u64)BL;j+=q) if(M*(k+j)+1!=q) mark[j]=1;}
    int stop=0;
    for(int j=0;j<BL&&!stop;j++){ if(mark[j])continue; u64 n=M*(k+j)+1; if(n>=(UINT64_C(1)<<63)) return 1; Mt z=mk(n);
      if(mpow(2,L,&z)!=z.one)continue; if(!isprime64(n))continue;
      int ex=1; for(int i=0;i<npf;i++) if(mpow(2,L/pf[i],&z)==z.one){ex=0;break;} if(!ex)continue;
      pr[np++]=n; mpz_mul_ui(K,K,n); if(hasC){ if(!mpz_divisible_ui_p(C,n)) return 1; mpz_divexact_ui(C,C,n); } r--; X=n;
      if(r==0){res="FULL";break;}
      mpz_set_ui(t,n); mpz_add_ui(t,t,1); mpz_pow_ui(t,t,r);
      if(hasC && mpz_cmp(C,t)<0){res="ELIM_COFACTOR";stop=1;break;}
      mpz_mul(t,t,K); if(mpz_cmp(t,N)>0){res="ELIM_BOUND";stop=1;break;} }
    k+=BL; }
  printf("%s %llu %llu %d",res,(unsigned long long)L,(unsigned long long)X,np); for(int i=0;i<np;i++)printf(" %llu",(unsigned long long)pr[i]); printf("\n"); fflush(stdout);
 }
 if(fields!=EOF || ferror(in)) return 1;
 fclose(in); mpz_clears(N,K,C,t,NULL); return 0; }
