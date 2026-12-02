#include <immintrin.h>
#include <algorithm>
#include <cstdlib>
#include <cstdio>
#include <chrono>
#include <vector>
#include <omp.h>
#include <cassert>
#include <atomic>
using u=unsigned long long; using wide=__uint128_t;
constexpr u order=369636, exponent=184818, B=1<<18;
u pm(u a,u e,u p){u t=1;while(e){if(e&1)t=(wide)t*a%p;a=(wide)a*a%p;e>>=1;}return t;}
using vec = __m512i;
static inline vec Z(){return _mm512_setzero_si512();}
static inline vec S(u x){return _mm512_set1_epi64(x);}
static inline vec L(vec x,vec y){return _mm512_madd52lo_epu64(Z(),x,y);}
static inline vec H(vec x,vec y){return _mm512_madd52hi_epu64(Z(),x,y);}
static inline vec A(vec x,vec y){return _mm512_add_epi64(x,y);}
static inline vec D(vec x,vec y){return _mm512_sub_epi64(x,y);}
static inline vec M(vec x,vec y){return _mm512_mullo_epi64(x,y);}

// A different Montgomery representation from the archive. R=2^60.
static inline vec sq60(vec x,vec p,vec pl,vec ph,vec inv) {
 const vec lo52=S((1ull<<52)-1), lo60=S((1ull<<60)-1);
 const vec xl=_mm512_and_si512(x,lo52), xh=_mm512_srli_epi64(x,52);
 const vec m=_mm512_and_si512(M(M(x,x),inv),lo60);
 const vec ml=_mm512_and_si512(m,lo52), mh=_mm512_srli_epi64(m,52);
 const vec midx=_mm512_madd52hi_epu64(M(xl,A(xh,xh)),xl,xl);
 const vec midp=_mm512_madd52hi_epu64(A(M(ml,ph),M(mh,pl)),ml,pl);
 const vec cross=D(_mm512_srli_epi64(midx,8),_mm512_srli_epi64(midp,8));
 const vec high=_mm512_slli_epi64(D(M(xh,xh),M(mh,ph)),44);
 const vec y=A(cross,high);
 return _mm512_mask_add_epi64(y,_mm512_cmp_epi64_mask(y,Z(),_MM_CMPINT_LT),y,p);
}
template<int N> struct Batch {vec p[N],pl[N],ph[N],inv[N],x[N];};
template<int j,int N> inline void step(Batch<N>& b) {
 #pragma GCC unroll 4
 for(unsigned i=0;i<N;i++){
  vec y=sq60(b.x[i],b.p[i],b.pl[i],b.ph[i],b.inv[i]);
  if constexpr(((184818+60)>>j)&1) {
   y=_mm512_mask_add_epi64(y,_mm512_test_epi64_mask(y,S(1)),y,b.p[i]);
   y=_mm512_srli_epi64(y,1);
  }
  b.x[i]=y;
 }
 if constexpr(j>0) step<j-1>(b);
}
template<int N> inline void full(const u* P,Batch<N>& b){
 static_assert(((184818+60)>>12)==45);
 #pragma GCC unroll 4
 for(unsigned i=0;i<N;i++){
  vec p=_mm512_loadu_si512(P+8*i);
  b.p[i]=p; b.pl[i]=_mm512_and_si512(p,S((1ull<<52)-1)); b.ph[i]=_mm512_srli_epi64(p,52);
  vec v=_mm512_xor_si512(A(p,A(p,p)),S(2));
  for(unsigned k=0;k<4;k++) v=M(v,D(S(2),M(p,v)));
  b.inv[i]=v;b.x[i]=S(32768);
 }
 step<11>(b);
}
static vec independent_residue(const u* P){Batch<1> b;full(P,b);return b.x[0];}
template<int N> unsigned exactN(const u* P){
 Batch<N> b;full(P,b);unsigned m=0;
 #pragma GCC unroll 4
 for(unsigned i=0;i<N;i++)m|=unsigned(_mm512_cmpeq_epi64_mask(b.x[i],D(b.p[i],S(1))))<<(8*i);
 return m;
}
unsigned exact(const u* P){return exactN<1>(P);}
struct Filter {unsigned p,root;};
int main(int ac,char**av){
 if(ac<3)return 1; u klo=strtoull(av[1],0,10),khi=strtoull(av[2],0,10);
 unsigned limit=ac>3?atoi(av[3]):32768,th=ac>4?atoi(av[4]):4;
 if(klo>khi || klo == 0 || khi>=(1ULL<<58)/order) return 2;
 std::vector<bool> prime(limit+1,true);std::vector<Filter> qs;
 for(unsigned q=2;q<=limit;q++)if(prime[q]){
   if(q<=limit/q)for(u j=q*q;j<=limit;j+=q)prime[j]=false;
   if(order%q)qs.push_back({q,q-(unsigned)pm(order%q,q-2,q)});
 }
 auto t0=std::chrono::steady_clock::now();std::atomic<unsigned long long> vectors=0;
 std::atomic<u> reported=0; u blocks=(khi-klo)/B+1;
 omp_set_num_threads(th);
 #pragma omp parallel
 {
  std::vector<unsigned char> can(B);std::vector<u> pack(B+32);u tested=0;
  #pragma omp for schedule(dynamic,4)
  for(u block=0;block<blocks;block++){
    u l=klo+block*B,sz=std::min(B,khi-l+1);
    std::fill(can.begin(),can.begin()+sz,1);
    for(auto [q,r]:qs){unsigned x=l%q;unsigned ss=r>=x?r-x:r+q-x;for(unsigned j=ss;j<sz;j+=q)can[j]=0;}
    unsigned n=0, j=0;
    for (;j+64<=sz;j+=64) {
      u bits=_mm512_cmpneq_epi8_mask(_mm512_loadu_si512(can.data()+j),_mm512_setzero_si512());
      while(bits){unsigned off=__builtin_ctzll(bits);pack[n++]=(l+j+off)*order+1;bits&=bits-1;}
    }
    for(;j<sz;j++)if(can[j])pack[n++]=(l+j)*order+1;
    for(unsigned j=n;j<(n+31)/32*32;j++)pack[j]=pack[n-1];
    bool sm=(l+sz)*order<(1ULL<<51);
    for(unsigned j=0;j<n;j+=32){
        unsigned mask=exactN<4>(&pack[j]);
        if(j==0 && (block%97==0)){
           for(unsigned i=0;i<8;++i){unsigned m=pm(2,exponent,pack[j+i])==pack[j+i]-1;
              if(m!=((mask>>i)&1)){fprintf(stderr,"FAIL %llu\n",pack[j+i]);abort();}}
        }
        if(mask){for(unsigned i=0;i<32&&j+i<n;i++)if(mask>>i&1){u p=pack[j+i];if(pm(2,exponent,p)!=p-1){fprintf(stderr,"False positive\n");abort();}
           #pragma omp critical
           {printf("hit %llu\n",p);fflush(stdout);}
           ++reported;}}
    }
    tested+=n;
  }
  vectors+=tested;
 }
 double secs=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();printf("range %llu..%llu candidates %llu hits %llu %.3fs %.3f Mk/s\n",klo,khi,(u)vectors,(u)reported,secs,(khi-klo+1)/secs/1e6); 
}
