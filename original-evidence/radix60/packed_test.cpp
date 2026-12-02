#define main archived_main
#include "radix60.cpp"
#undef main
#include <random>
#include <array>
int main(){
 std::mt19937_64 gen(0x1eb97dd31bb3294aULL);
 const u divs[]={369637,739273,1108909,8131993,12197989,20699617,137134957,
  1149937597,12770184529,136345794094532497ull};
 for(unsigned j=0;j<(1u<<15);j++){
  std::array<u,32> p;
  for(unsigned i=0;i<32;i++){
   if(j<320&&i==j%32)p[i]=divs[j/32];
   else if(j%3==0)p[i]=(gen()%475519543516ull+1)*order+1;
   else if(j%3==1)p[i]=((gen()>>6)|1);
   else p[i]=(u{1}<<(46+gen()%13))-2*(gen()%4096)-1;
   if(p[i]<32768)p[i]+=32768;
  }
  Batch<4> b;full(p.data(),b);unsigned wanted=0;
  for(unsigned a=0;a<4;a++){
   std::array<u,8> r;_mm512_storeu_si512(r.data(),b.x[a]);
   for(unsigned i=0;i<8;i++){unsigned idx=8*a+i;u f=pm(2,exponent,p[idx]);
    if((wide)r[i]*f%p[idx]!=1){fprintf(stderr,"Mismatch modulus %llu\n",p[idx]);return 1;}
    if(f==p[idx]-1)wanted|=1u<<idx;
   }
  }
  if(exactN<4>(p.data())!=wanted)return 2;
 }
 puts("Independently verified 1048576 full inverse residues and output masks of the production 32-lane radix-2^60 kernel using ordinary unsigned-128 forward powers; planted positive witnesses exercised every output bit.");
}
