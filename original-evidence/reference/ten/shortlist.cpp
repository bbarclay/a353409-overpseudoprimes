#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <vector>
#include <gmpxx.h>
using Big=mpz_class;
using u64=uint64_t;
using u32=uint32_t;
int main(int argc,char**argv){
    if(argc!=6) return 2;
    u64 R=std::stoull(argv[1]), smallest=std::stoull(argv[2]);
    Big target(argv[3]);
    Big root; mpz_root(root.get_mpz_t(),target.get_mpz_t(),10);
    if(root!=smallest || R<smallest) return 3;
    std::ifstream f(argv[4],std::ios::binary);
    std::ofstream out(argv[5]); if(!f || !out) return 4;
    std::vector<u64> rows; rows.reserve(static_cast<size_t>(R/14+100));
    std::vector<u64> chunk(65536);
    bool done=false;
    while(!done && f){
        f.read(reinterpret_cast<char*>(chunk.data()),chunk.size()*sizeof(u64));
        if(f.gcount()%sizeof(u64)!=0) return 5;
        for(int i=0;i<f.gcount()/static_cast<int>(sizeof(u64));i++){
            u64 val=chunk[i];
            if(static_cast<u32>(val)>R){done=true;break;}
            rows.push_back(val);
        }
    }
    // All production datasets either cover R exactly or include a prime beyond R.
    std::sort(rows.begin(),rows.end());
    size_t groups=0,live=0;
    for(size_t i=0;i<rows.size();){
        size_t end=i+1; u64 d=rows[i]>>32;
        while(end<rows.size() && (rows[end]>>32)==d) ++end;
        if(static_cast<u32>(rows[i])<=smallest){
            ++groups;
            size_t s=std::min<size_t>(10,end-i);
            Big lo=1;
            for(size_t j=0;j<s;j++) lo*=static_cast<u32>(rows[i+j]);
            u64 step=d*(d%2==1 ? 2:1);
            // Count the earliest possible future primes in the progression.
            // Values divisible by a small prime cannot themselves be prime above R.
            u64 v=1+((R-1)/step+1)*step;
            for(size_t j=s; j<10 && lo<=target; v+=step){
                if(v%3 && v%5 && v%7 && v%11 && v%13 && v%17 && v%19){
                    lo*=v; ++j;
                }
            }
            if(lo<=target){
                out<<d;
                for(size_t j=0;j<s;j++) out<<' '<<static_cast<u32>(rows[i+j]);
                out<<'\n'; ++live;
            }
        }
        i=end;
    }
    std::cerr<<"Odd primes "<<rows.size()<<" relevant orders "<<groups<<" shortlisted "<<live<<"\n";
    return !out;
}
