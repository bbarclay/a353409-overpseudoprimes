#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static inline u64 mm(u64 a,u64 b,u64 n,u64 ni){u128 t=(u128)a*b;u64 m=(u64)t*ni;u64 u=(u64)((t+(u128)m*n)>>64);return u>=n?u-n:u;}
typedef struct{u64 n,ni,one;}Mt;
static Mt mk(u64 n){Mt z;z.n=n;u64 ni=n;for(int t=0;t<5;t++)ni*=2-n*ni;z.ni=-ni;z.one=(u64)(-n)%n;return z;}
static u64 tom(u64 a,Mt*z){return (u64)(((u128)a<<64)%z->n);}
static u64 mpow(u64 b,u64 e,Mt*z){u64 r=z->one,x=tom(b%z->n,z);while(e){if(e&1)r=mm(r,x,z->n,z->ni);x=mm(x,x,z->n,z->ni);e>>=1;}return r;}
static int isprime64(u64 n){ if(n<2)return 0; static const u64 sp[]={2,3,5,7,11,13,17,19,23,29,31,37};
 for(int i=0;i<12;i++){if(n%sp[i]==0)return n==sp[i];}
 u64 d=n-1;int s=0;while(!(d&1)){d>>=1;s++;} Mt z=mk(n); u64 mone=z.n-z.one;
 for(int i=0;i<12;i++){u64 x=mpow(sp[i],d,&z); if(x==z.one||x==mone)continue; int ok=0;for(int r=1;r<s;r++){x=mm(x,x,z.n,z.ni);if(x==mone){ok=1;break;}} if(!ok)return 0;}
 return 1;}
int main(){const u64 E=1000000000ULL; const u64 CAP=4000000000ULL; // max k steps per period
 long double lnN=logl(2.20234821729163723760451202150015761392848131842422766258893226606689972831789742141e83L);
 int sp[200];int nsp=0;for(int i=3;i<1100;i++){int p=1;for(int j=2;j*j<=i;j++)if(i%j==0){p=0;break;}if(p)sp[nsp++]=i;}
 FILE*in=fopen("rin.txt","r");u64 L,m;double lnC0;int npf;
 u64 totk=0; int cntE=0,cntC=0,cntF=0,cntCap=0;
 while(fscanf(in,"%llu %llu %lf %d",(unsigned long long*)&L,(unsigned long long*)&m,&lnC0,&npf)==4){
  u64 pf[20];for(int i=0;i<npf;i++)fscanf(in,"%llu",(unsigned long long*)&pf[i]);
  u64 known[10];long double lnK=0;for(u64 i=0;i<m;i++){fscanf(in,"%llu",(unsigned long long*)&known[i]);lnK+=logl((long double)known[i]);}
  u64 M=(L&1)?2*L:L; int r=10-(int)m; long double lnC=lnC0; u64 found[10];int nfnd=0;
  u64 k=(E+M-1)/M, kstart=k; const int BL=1<<14; char mark[1<<14]; const char*res=0;
  while(!res){
    u64 nb=M*k+1; long double y=(long double)(nb-1); // all primes <= y of period L are known
    // bound: r more distinct primes, each >= nb
    if(lnK + r*logl((long double)nb) > lnN+1e-9L){res="ELIM_BOUND";break;}
    if(lnC>=0 && lnC < r*logl(y) - 1e-9L){res="ELIM_COFACTOR";break;}
    if(k-kstart>CAP){res="CAPPED";break;}
    memset(mark,0,BL);
    for(int i=0;i<nsp;i++){u64 q=sp[i]; if(M%q==0)continue; u64 a=M%q; // find j: M(k+j)+1 ≡0 mod q
      u64 t=(a*(k%q)+1)%q; // value at j=0
      // need j with a*j ≡ -t mod q
      u64 inv=1;{u64 b=a,e=q-2;while(e){if(e&1)inv=inv*b%q;b=b*b%q;e>>=1;}}
      u64 j=((q-t)%q)*inv%q; for(;j<(u64)BL;j+=q)mark[j]=1;}
    for(int j=0;j<BL && !res;j++){ if(mark[j])continue; u64 n=M*(k+j)+1; Mt z=mk(n);
      u64 x=mpow(2,L,&z); if(x!=z.one)continue;
      if(!isprime64(n))continue; int ex=1;for(int i=0;i<npf;i++)if(mpow(2,L/pf[i],&z)==z.one){ex=0;break;}
      if(!ex)continue;
      found[nfnd++]=n; lnK+=logl((long double)n); if(lnC>=0)lnC-=logl((long double)n); r--;
      if(r==0){res="FULL";break;}
      // re-check bound immediately from next candidate
      u64 nn=n+M; if(lnK + r*logl((long double)nn) > lnN+1e-9L){res="ELIM_BOUND";break;}}
    k+=BL;}
  totk+=k-kstart;
  if(!strcmp(res,"ELIM_BOUND"))cntE++; else if(!strcmp(res,"ELIM_COFACTOR"))cntC++; else if(!strcmp(res,"FULL"))cntF++; else cntCap++;
  if(res[0]=='F'||res[0]=='C'){printf("%s L=%llu",res,(unsigned long long)L);for(u64 i=0;i<m;i++)printf(" %llu",(unsigned long long)known[i]);for(int i=0;i<nfnd;i++)printf(" %llu",(unsigned long long)found[i]);printf("\n");fflush(stdout);}
 }
 printf("SUMMARY elim_bound=%d elim_cofactor=%d full=%d capped=%d ksteps=%llu\n",cntE,cntC,cntF,cntCap,(unsigned long long)totk);}
