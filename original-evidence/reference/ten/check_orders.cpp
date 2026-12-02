#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <vector>
using u32=uint32_t; using u64=uint64_t;
u32 power(u32 order,u32 p) {
    u64 v=1, b=2;
    while(order){
       if(order&1) v=v*b%p;
       b=b*b%p; order>>=1;
    }
    return v;
}
int main(int argc,char**argv) {
    if(argc!=3) return 1;
    u32 R=std::stoul(argv[1]);
    if(R>1500000000) return 1;
    std::vector<uint16_t> factor(R/2+1);
    for(u32 q=3;(u64)q*q<=R;q+=2)
        if(factor[q/2]==0)
            for(u32 m=q*q; m<=R; m+=2*q) factor[m/2]=q;
    FILE *in=std::fopen(argv[2],"rb"); if(!in) return 1;
    u64 total=0;
    for(u32 p=3;p<=R;p+=2){
        if(factor[p/2]!=0) continue;
        u64 row; if(std::fread(&row,sizeof(row),1,in)!=1 || (u32)row!=p) return 2;
        u32 d=row>>32; if(!d || (p-1)%d || power(d,p)!=1) return 3;
        u32 m=d;
        if(m%2==0){if(power(d/2,p)==1)return 4; while(m%2==0)m/=2;}
        while(m>1){
            u32 q=factor[m/2]; if(!q)q=m;
            if(power(d/q,p)==1)return 5;
            while(m%q==0)m/=q;
        }
        total++;
    }
    std::printf("Independently checked every odd prime up to %u and its exact multiplicative order: %llu pairs.\n",R,(unsigned long long)total);
    return 0;
}
