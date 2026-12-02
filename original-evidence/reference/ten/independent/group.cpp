#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <gmpxx.h>
using U=std::uint64_t;using I=mpz_class;
int main(int argc,char**argv){
 if(argc!=2) return 1;
 const U R=750000000;
 I target("220234821729163723760451202150015761392848131842422766258893226606689972831789742141");
 I lim[11];lim[10]=target;for(int i=9;i>=0;i--) lim[i]=lim[i+1]/(R+1);
 std::vector<U>a; a.reserve(40000000);U block[20000];
 FILE*f=fopen(argv[1],"rb");if(!f)return 1;
 U prev=0;while(!feof(f)){auto n=fread(block,8,20000,f);for(size_t i=0;i<n;i++){U x=block[i],p=(uint32_t)x,d=x>>32;if(p<=prev||p<3||(p-1)%d)return 2;if(p>R)goto process;prev=p;a.push_back(x);}}
 process:std::sort(a.begin(),a.end());long groups=0,survive=0;auto stop=a.end();for(auto i=a.begin();i!=stop;){auto j=i+1;while(j!=stop&&(*j>>32)==(*i>>32))++j;auto n=std::min<std::ptrdiff_t>(10,j-i);I prod=1;for(int c=0;c<n;c++)prod*=(uint32_t)i[c];if(prod<=lim[n]){++survive;printf("%lu",*i>>32);for(int c=0;c<n;c++)printf(" %u",(uint32_t)i[c]);printf("\n");}groups++;i=j;}
 fprintf(stderr,"%zu primes, %ld groups, %ld surviving after price cutoff\n",a.size(),groups,survive);
}
