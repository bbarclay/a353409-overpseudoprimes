#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <vector>

using u32 = uint32_t;
using u64 = uint64_t;

// Montgomery representation x*2^32 (mod p). Here p <= 1,500,000,000,
// ensuring that both intermediate products and their sum fit in uint64_t.
struct Montgomery {
    u32 p, inverse, one, two;
    explicit Montgomery(u32 prime) : p(prime) {
        u32 v = p;
        for (int j=0;j<5;++j) v *= 2u - p*v;
        inverse = 0u-v;
        one = (u64{1}<<32) % p;
        two = (2ull*one) % p;
    }
    u32 multiply(u32 a, u32 b) const {
        u64 t=static_cast<u64>(a)*b;
        u32 correction=static_cast<u32>(t)*inverse;
        u32 v=(t+static_cast<u64>(correction)*p)>>32;
        return v>=p ? v-p : v;
    }
    bool power_is_one(u32 e) const {
        u32 z=one, b=two;
        while(e){
            if(e&1) z=multiply(z,b);
            e>>=1;
            if(e) b=multiply(b,b);
        }
        return z==one;
    }
};

int main(int argc,char**argv) {
    if(argc!=3) return 1;
    u32 limit=std::stoul(argv[1]);
    if(limit>1500000000 || limit<3) return 1;
    FILE *out=std::fopen(argv[2],"wb");
    if(!out) return 2;
    // For odd x<=limit/2, a zero means prime or one.
    u32 half=limit/2;
    std::vector<uint16_t> least(half/2+1);
    for(u32 q=3;static_cast<u64>(q)*q<=half;q+=2){
        if(least[q/2]) continue;
        for(u32 v=q*q; v<=half; v+=2*q) if(!least[v/2]) least[v/2]=q;
    }
    std::vector<u32> small;
    for(u32 q=3;static_cast<u64>(q)*q<=limit;q+=2)
        if(least[q/2]==0) small.push_back(q);
    const u32 span=1000000;
    std::vector<uint8_t> composite(span/2+1);
    std::vector<u64> records;
    for(u32 left=0;left<limit;left+=span){
        u32 end=std::min(limit,left+span);
        std::fill(composite.begin(),composite.end(),0);
        for(u32 q:small){
            if(static_cast<u64>(q)*q>end) break;
            u32 start=std::max(q*q,((left+q)/q)*q);
            if(!(start&1)) start+=q;
            for(u32 v=start;v<=end;v+=2*q) composite[(v-left)/2]=1;
        }
        records.clear();
        for(u32 p=std::max(3u,left+1);p<=end;p+=2){
            if(composite[(p-left)/2]) continue;
            Montgomery ring(p);
            u32 ord=p-1, rem=ord;
            while(!(rem&1)) rem/=2;
            while(!(ord&1) && ring.power_is_one(ord/2)) ord/=2;
            while(rem>1){
                u32 q=least[rem/2]; if(q==0) q=rem;
                while(rem%q==0) rem/=q;
                while(ord%q==0 && ring.power_is_one(ord/q)) ord/=q;
            }
            records.push_back((static_cast<u64>(ord)<<32)|p);
        }
        if(std::fwrite(records.data(),sizeof(u64),records.size(),out)!=records.size()) return 3;
        if(end%50000000==0 || end==limit){
            std::fflush(out); std::fprintf(stderr,"Sieved through %u\n",end);
        }
    }
    return std::fclose(out);
}
