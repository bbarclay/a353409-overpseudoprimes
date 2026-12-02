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
static inline vec square_exact(vec x,vec p,vec ph,vec inv) {
    const vec mask=S((1ull<<52)-1);
    const vec xh=_mm512_srli_epi64(x,52);
    const vec xl=_mm512_and_si512(x,mask);
    const vec m=L(L(x,x),inv);
    const vec mid=D(D(A(H(x,x),_mm512_slli_epi64(M(xl,xh),1)), H(m,p)),M(m,ph));
    const vec m2=L(mid,inv);
    const vec high=A(M(xh,xh),_mm512_srai_epi64(mid,52));
    const vec result=D(D(high,H(m2,p)),M(m2,ph));
    return _mm512_mask_add_epi64(result,_mm512_cmp_epi64_mask(result,Z(),_MM_CMPINT_LT),result,p);
}
template<int bit> static inline vec do_exact(vec x,vec p,vec ph,vec inv) {
    vec y=square_exact(x,p,ph,inv);
    if constexpr(((184818+104)>>bit)&1) {
        y=_mm512_mask_add_epi64(y,_mm512_test_epi64_mask(y,S(1)),y,p);
        y=_mm512_srli_epi64(y,1);
    }
    if constexpr(bit>0) return do_exact<bit-1>(y,p,ph,inv);
    else return y;
}
static inline vec independent_residue(const u* P){
    const vec p=_mm512_loadu_si512(P), ph=_mm512_srli_epi64(p,52);
    // Newton iteration of inverse, known to 3 bits from p itself.
    vec inv=p;
    for(int j=0;j<5;j++)inv=L(inv,D(S(2),L(p,inv)));
    constexpr u E=184818+104;
    constexpr u prefix=E>>11;
    static_assert(prefix==90);
    // Start with 2^-prefix in Montgomery representation scaled by 2^104.
    return do_exact<10>(S(1ull<<(104-prefix)),p,ph,inv);
}
unsigned exact(const u* P){
    const vec p=_mm512_loadu_si512(P);
    return _mm512_cmpeq_epi64_mask(independent_residue(P),D(p,S(1)));
}
struct Filter {unsigned p,root;};
int main(int ac,char**av){
 if(ac<3)return 1; u klo=strtoull(av[1],0,10),khi=strtoull(av[2],0,10);
 unsigned limit=ac>3?atoi(av[3]):32768,th=ac>4?atoi(av[4]):4;
 if(klo>khi || klo*order < (1ULL<<45) || khi>=(1ULL<<58)/order) return 2;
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
  std::vector<unsigned char> can(B);std::vector<u> pack(B+8);u tested=0;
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
    for(unsigned j=n;j<(n+7)/8*8;j++)pack[j]=pack[n-1];
    bool sm=(l+sz)*order<(1ULL<<51);
    for(unsigned j=0;j<n;j+=8){
        unsigned mask=exact(&pack[j]);
        if(j==0 && (block%97==0)){
           for(unsigned i=0;i<8;++i){unsigned m=pm(2,exponent,pack[j+i])==pack[j+i]-1;
              if(m!=((mask>>i)&1)){fprintf(stderr,"FAIL %llu\n",pack[j+i]);abort();}}
        }
        if(mask){for(unsigned i=0;i<8&&j+i<n;i++)if(mask>>i&1){u p=pack[j+i];if(pm(2,exponent,p)!=p-1){fprintf(stderr,"False positive\n");abort();}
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
