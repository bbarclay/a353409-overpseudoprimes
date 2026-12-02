#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <numeric>
using U=uint64_t; using W=__uint128_t;
U modpow(U a,U b,U p){U y=1;while(b){if(b&1)y=y*a%p;a=a*a%p;b>>=1;}return y;}
U red(W a,U p,U inv) {
 U v=(U)a*inv;
 W s=(W)v*p;
 U result=(U)(a>>64)+(U)(s>>64)+((U)a!=0);
 return result>=p ? result-p:result;
}
bool check(U n,U e) {
 U x=n; for(int i=0;i<6;i++)x*=2-n*x;
 U inv=-x,r=-(U)n%n,base=r+r;
 if(base>=n)base-=n;U res=r;
 while(e){if(e&1)res=red((W)res*base,n,inv);base=red((W)base*base,n,inv);e>>=1;}
 return res==r;
}

extern "C" U first(U d,U lo,U hi){
  if(hi>=(U(1)<<62)||lo<65001) return 1;
  U step=d*(1+(d&1)); U begin=(lo-2)/step+1,end=(hi-1)/step;
  if(end<begin) return 0;
  if(end-begin<170000) {
    for (U k=begin;k<=end;k++){U p=k*step+1;
      if (p%3 && p%5 && p%7 && p%11 && p%13 && p%17 && p%19 && p%23 && p%29 && p%31 && check(p,d)) return p;
    } return 0;
  }
  static std::vector<U> prime;
  if(prime.empty()){std::vector<bool> v(65001,true);for(U q=2;q<=65000;q++)if(v[q]){prime.push_back(q);if(q<=65000/q)for(U j=q*q;j<=65000;j+=q)v[j]=false;}}
  std::vector<U> primes,ks;
  for(U q:prime)if(step%q){primes.push_back(q);ks.push_back(q-modpow(step%q,q-2,q));}
  const U K=1<<19; std::vector<unsigned char> can(K);
  for(U l=begin;l<=end;l+=K){U h=std::min(end+1,l+K),sz=h-l;std::fill(can.begin(),can.begin()+sz,1);for(size_t j=0;j<primes.size();j++)for(U t=(ks[j]+primes[j]-l%primes[j])%primes[j];t<sz;t+=primes[j])can[t]=0;
    for(U t=0;t<sz;t++)if(can[t]){U p=(l+t)*step+1;if(check(p,d))return p;}
  }
  return 0;
}
