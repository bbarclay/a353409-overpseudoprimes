#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
typedef uint64_t u64; typedef uint32_t u32;
static u64 pw(u64 b,u64 e,u64 m){u64 r=1;b%=m;while(e){if(e&1)r=r*b%m;b=b*b%m;e>>=1;}return r;}
static int cmp(const void*a,const void*b){u64 x=*(u64*)a,y=*(u64*)b;return x<y?-1:x>y;}
int main(){const u64 E=1000000000ULL,B=215917875ULL;
 long double lnN=logl(2.20234821729163723760451202150015761392848131842422766258893226606689972831789742141e83L);
 u32 sp[4000];int ns=0;{char s[31700]={0};for(int i=2;i<31700;i++)if(!s[i]){sp[ns++]=i;for(int j=i*i;j<31700;j+=i)s[j]=1;}}
 const u64 S=1<<20; u32*rem=malloc(4*S);u32(*fac)[10]=malloc(40*S);unsigned char*nf=malloc(S);char*isc=malloc(S);
 u64 cap=52000000;u64*key=malloc(8*cap);u64 np=0;
 for(u64 lo=0;lo<=E;lo+=S){u64 hi=lo+S; // n in [lo,hi), p=n+1
  for(u64 i=0;i<S;i++){rem[i]=(u32)(lo+i);nf[i]=0;isc[i]=0;}
  for(int t=0;t<ns;t++){u64 q=sp[t];
    u64 st=((lo+q-1)/q)*q; for(u64 n=st;n<hi;n+=q){u64 i=n-lo; if(n==0)continue; fac[i][nf[i]++]=q; while(rem[i]%q==0)rem[i]/=q;}
    // composite sieve for p=n+1: p multiple of q, p != q
    u64 p0=((lo+1+q-1)/q)*q; if(p0<q*q)p0=q*q; for(u64 p=p0;p<hi+1;p+=q)isc[p-1-lo]=1;}
  for(u64 i=0;i<S;i++){u64 p=lo+i+1; if(p<3||p>E||isc[i])continue;
    u64 L=p-1; int k=nf[i]; u32 f[11];memcpy(f,fac[i],4*k); if(rem[i]>1)f[k++]=rem[i];
    for(int j=0;j<k;j++)while(L%f[j]==0&&pw(2,L/f[j],p)==1)L/=f[j];
    key[np++]=(L<<32)|p;}}
 fprintf(stderr,"odd primes<=1e9: %llu\n",(unsigned long long)np);
 qsort(key,np,8,cmp);
 FILE*o=fopen("survivors.txt","w");u64 rel=0,surv=0,groups=0;
 for(u64 i=0;i<np;){u64 L=key[i]>>32;u64 j=i;while(j<np&&(key[j]>>32)==L)j++;groups++;
   u64 m=j-i; u64 p1=key[i]&0xffffffff;
   if(p1<=B){rel++; u64 M=(L&1)?2*L:L; long double lb=0; u64 t=m<10?m:10;
     for(u64 a=0;a<t;a++)lb+=logl((long double)(key[i+a]&0xffffffff));
     if(m<10){u64 k0=(E+M-1)/M; for(u64 a=0;a<10-m;a++)lb+=logl((long double)M*(k0+a)+1);}
     if(lb<=lnN+1e-9L){surv++;fprintf(o,"%llu %llu %.12Lf",(unsigned long long)L,(unsigned long long)m,lb-lnN);
       for(u64 a=0;a<t;a++)fprintf(o," %llu",(unsigned long long)(key[i+a]&0xffffffff));fprintf(o,"\n");}}
   i=j;}
 fclose(o);fprintf(stderr,"distinct periods=%llu relevant(p1<=B)=%llu survivors=%llu\n",(unsigned long long)groups,(unsigned long long)rel,(unsigned long long)surv);
 FILE*h=fopen("pairs.bin","wb");fwrite(key,8,np,h);fclose(h);}
