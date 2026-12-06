// Independent bounded sorting verifier, two radix-five blocks (up to 84 coordinates).
// No search hash table, postings or bitplane encoding.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using U=__uint128_t;
using Key=std::array<U,2>;
using Row=std::array<int,4>;
int main(int argc,char**argv){try{
    if(argc!=3)throw std::runtime_error("geometry and assignment required");
    std::ifstream g(argv[1]),a(argv[2]);int n,d;
    if(!(g>>n>>d)||n<1||n>425||d<4||d>84)throw std::runtime_error("bounded sorting verifier");
    std::vector<Row>S(n),P;std::set<Row> seen;
    for(auto& row:S){for(int& c:row)if(!(g>>c)||c<0||c>=d)throw std::runtime_error("coordinate");auto s=row;std::sort(s.begin(),s.end());if(std::adjacent_find(s.begin(),s.end())!=s.end()||!seen.insert(s).second)throw std::runtime_error("distinct supports required");}
    std::string extra;if(g>>extra)throw std::runtime_error("unexpected geometry data");
    for(int i=1;i<=4;i++)for(int j=1;j<=4;j++)for(int k=1;k<=4;k++)for(int l=1;l<=4;l++)if((i+j+k+l)%5==4)P.push_back({i,j,k,l});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<std::vector<unsigned char>> cols(n,std::vector<unsigned char>(d));
    for(int i=0;i<n;i++){int p;if(!(a>>p)||p<0||p>=51)throw std::runtime_error("invalid full assignment");for(int j=0;j<4;j++)cols[i][S[i][j]]=P[p][j];}
    if(a>>extra)throw std::runtime_error("unexpected assignment data");
    std::array<U,42> power{};power[0]=1;for(int j=1;j<42;j++)power[j]=power[j-1]*5;
    auto pack=[&](const std::vector<unsigned char>&v){Key key{};for(int c=0;c<d;c++)key[c/42]+=U(v[c])*power[c%42];return key;};
    std::vector<Key> sums;
    auto check=[&](int k,std::size_t count){if(sums.size()!=count)throw std::runtime_error("count");std::sort(sums.begin(),sums.end());if(std::adjacent_find(sums.begin(),sums.end())!=sums.end())throw std::runtime_error("duplicate sum");std::cout<<k<<' '<<count<<" unique\n";sums.clear();};
    for(auto&v:cols)sums.push_back(pack(v));
    check(1,n);
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){auto v=cols[i];for(int c=0;c<d;c++)v[c]=(v[c]+cols[j][c])%5;sums.push_back(pack(v));}
    check(2,std::size_t(n)*(n-1)/2);
    auto count=n>=3?std::size_t(n)*(n-1)*(n-2)/6:0;sums.reserve(count);
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
        auto pair=cols[i];for(int c=0;c<d;c++)pair[c]=(pair[c]+cols[j][c])%5;
        auto key=pack(pair);
        for(int k=j+1;k<n;k++){auto t=key;for(int c:S[k]){int z=(pair[c]+cols[k][c])%5;auto& slot=t[c/42];if(z>=pair[c])slot+=U(z-pair[c])*power[c%42];else slot-=U(pair[c]-z)*power[c%42];}sums.push_back(t);}
    }
    check(3,count);std::cout<<"ALL VERIFIED\n";return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
