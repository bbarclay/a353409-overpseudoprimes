// The renamed entry point is never called. Only the eight-lane residue function is compared.
#define main archived_scanner_entry
#include "ten/exceptional_avx512.cpp"
#undef main
#include <iostream>
#include <stdexcept>
#include <string>

namespace audit {
constexpr u D0 = 369636;
constexpr u E0 = 184818;
constexpr int SMALL = 32768;

u forward(u mod) {
    // Scan bits left to right. Squaring uses ordinary unsigned 128-bit remainder.
    // A one bit multiplies by 2 with at most one subtraction.
    u v = 1;
    for (int bit = 17; bit >= 0; --bit) {
        v = (wide(v) * v) % mod;
        if ((E0 >> bit) & 1) {
            v += v;
            if (v >= mod) v -= mod;
        }
    }
    return v;
}

int inv_euclid(int a, int m) {
    int rem=m, next=a;
    int coeff=0, new_coeff=1;
    while(next) {
        int q=rem/next;
        int t=rem%next; rem=next; next=t;
        t=coeff-q*new_coeff; coeff=new_coeff; new_coeff=t;
    }
    if(rem != 1) throw std::domain_error("nonunit");
    return (coeff % m + m) % m;
}

std::vector<int> primes_by_trial() {
    std::vector<int> primes;
    for(int n=2;n<=SMALL;++n){
        bool good=true;
        for(int q:primes) {
            if(q*q>n) break;
            if(n%q==0) {good=false; break;}
        }
        if(good) primes.push_back(n);
    }
    return primes;
}

void window(std::string const &name,u lo,u hi,std::vector<int> const& primes) {
    size_t len=hi-lo+1;
    std::vector<uint8_t> eliminated(len);
    u p_start=lo*D0+1;
    // Mark the first offset j with p_start + D0*j == 0 mod q using extended Euclid.
    for(int q:primes) if(D0%q){
        auto inv=inv_euclid(D0%q,q);
        size_t j=((q-p_start%q)*inv)%q;
        for (;j<len;j+=q) eliminated[j]=1;
    }
    u survived=0, marks=0, scalar_negative=0;
    std::vector<u> hits;
    for(size_t pos=0;pos<len;pos+=8){
        u mod[8], rev[8];
        for(size_t j=0;j<8;++j)mod[j]=D0*(lo+std::min(len-1,pos+j))+1;
        _mm512_storeu_si512(rev,independent_residue(mod));
        for(size_t j=0;j<8 && pos+j<len;++j){
            auto m=mod[j], y=forward(m);
            if((wide(y)*rev[j])%m!=1) throw std::runtime_error("lane residue disagrees at " + std::to_string(m));
            if(!eliminated[pos+j]) ++survived;
            if (y==m-1){
                ++scalar_negative;
                // Verify every filtered hit truly has a certified proper small divisor.
                bool small_divisor = false;
                for(int q:primes) if(m%q==0){small_divisor=true;break;}
                if(small_divisor!=bool(eliminated[pos+j])) throw std::runtime_error("sieve differs");
                if(!small_divisor){++marks; hits.push_back(m);}
            }
        }
    }
    std::cout<<name<<' '<<lo<<' '<<hi<<' '<<survived<<' '<<marks<<' '<<scalar_negative;
    for(auto h:hits)std::cout<<' '<<h;
    std::cout<<'\n';
}
}

int main(){
    auto primes=audit::primes_by_trial();
    std::string name; u lo,hi;
    while(std::cin>>name>>lo>>hi) audit::window(name,lo,hi,primes);
    return 0;
}
