#include <algorithm>
#include <cstdint>
#include <vector>
using u64=uint64_t; using u128=__uint128_t;
static u64 modest_pow(u64 b,u64 e,u64 p){
    u64 y=1;
    while(e){if(e&1)y=y*b%p; b=b*b%p;e>>=1;}
    return y;
}
// Test 2^(-e) directly using Montgomery squaring and modular halving.
// At the end an ordinary 1 or -1 is expected because the exponent
// used in the loop is e+64 and the Montgomery scale is 2^64.
static bool possible(u64 p,u64 d) {
    const u64 E=(d%2 ? d:d/2)+64;
    u64 inv=p;
    for(int j=0;j<5;++j) inv*=2-p*inv;
    const int extra=(63-__builtin_clzll(E))-5;
    const u64 prefix=E>>extra;
    u64 x=(u64{1}<<(64-prefix))%p;
    for(int b=extra-1;b>=0;b--){
        const u128 square=(u128)x*x;
        const u64 u=static_cast<u64>(square)*(-inv);
        x=static_cast<u64>((square+static_cast<u128>(u)*p)>>64);
        if(x>=p)x-=p;
        if((E>>b)&1) x=(x+((x&1)?p:0))>>1;
    }
    return x==(d%2?1:p-1);
}
extern "C" u64 first(u64 d,u64 lo,u64 hi){
    if(lo>hi)return 0;
    const u64 stride=(d%2?2*d:d), start=(lo-1)/stride+((lo-1)%stride!=0), end=(hi-1)/stride;
    if(start>end)return 0;
    if(end-start<=20000){
        for(u64 k=start;k<=end;k++){
            const u64 p=1+k*stride;
            if(p%3 && p%5 && p%7 && p%11 && p%13 && p%17 && p%19 && possible(p,d))return p;
        }
        return 0;
    }
    // Multiples of a small q satisfy k = -stride^(-1) mod q.
    constexpr int L=5003, len=262144;
    static const std::vector<unsigned> small=[]{
        std::vector<bool> sieve(L+1,true); std::vector<unsigned> v;
        for(int q=2;q<=L;q++)if(sieve[q]){
            if(q>2)v.push_back(q);
            for(int j=q*q;j<=L;j+=q)sieve[j]=false;
        }
        return v;
    }();
    std::vector<unsigned> moduli, offsets;
    for(u64 q:small)if(stride%q){
        u64 residue=q-modest_pow(stride%q,q-2,q);
        moduli.push_back(q);offsets.push_back((residue+q-start%q)%q);
    }
    std::vector<unsigned char> can(len);
    for(u64 left=start;left<=end;left+=len){
        unsigned n=std::min<u64>(len,end-left+1);
        std::fill(can.begin(),can.begin()+n,1);
        for(size_t j=0;j<moduli.size();j++){
            unsigned off=offsets[j];
            while(off<n){can[off]=0;off+=moduli[j];}
            offsets[j]=off-n;
        }
        for(unsigned t=0;t<n;t++)if(can[t]){
            u64 p=1+(left+t)*stride;
            if(possible(p,d))return p;
        }
    }
    return 0;
}
