// Independent full-instance verifier: dense residues, radix 5, exact sorting.
// Does not use search code, 3-bit encoding, or hash-table equality.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using Key=__uint128_t;
using Row=std::array<int,4>;
int main(int argc,char** argv) {
    try {
        if(argc!=3) throw std::runtime_error("geometry and assignment paths required");
        std::ifstream g(argv[1]),a(argv[2]);
        int n,d;
        if(!(g>>n>>d)||n<1||n>425||d<4||d>42)
            throw std::runtime_error("bounded instance required");
        std::vector<Row> S(n),P;
        std::set<Row> seen;
        for(auto& x:S) {
            for(int& c:x)
                if(!(g>>c)||c<0||c>=d) throw std::runtime_error("bad coordinate");
            auto sorted=x;
            std::sort(sorted.begin(),sorted.end());
            if(std::adjacent_find(sorted.begin(),sorted.end())!=sorted.end()
                    || !seen.insert(sorted).second)
                throw std::runtime_error("distinct supports required");
        }
        std::string extra;
        if(g>>extra) throw std::runtime_error("unexpected geometry data");
        for(int i=1;i<=4;i++) for(int j=1;j<=4;j++)
        for(int k=1;k<=4;k++) for(int l=1;l<=4;l++)
            if((i+j+k+l)%5==4) P.push_back({i,j,k,l});
        if(P.size()!=51) throw std::runtime_error("palette");
        std::vector<std::vector<unsigned char>> cols(n,std::vector<unsigned char>(d));
        for(int i=0;i<n;i++) {
            int p;
            if(!(a>>p)||p<0||p>=51) throw std::runtime_error("invalid full assignment");
            for(int j=0;j<4;j++) cols[i][S[i][j]]=P[p][j];
            int checksum=0;for(auto v:cols[i]) checksum+=v;
            if(checksum%5!=4) throw std::runtime_error("checksum");
        }
        if(a>>extra) throw std::runtime_error("unexpected assignment data");
        std::vector<Key> power(d,1);
        for(int j=1;j<d;j++) power[j]=power[j-1]*5;
        auto pack=[&](const std::vector<unsigned char>& v) {
            Key out=0;
            for(int j=0;j<d;j++) out+=Key(v[j])*power[j];
            return out;
        };
        std::vector<Key> sums;
        auto check=[&](int k,std::size_t count) {
            if(sums.size()!=count) throw std::runtime_error("sum count mismatch");
            std::sort(sums.begin(),sums.end());
            if(std::adjacent_find(sums.begin(),sums.end())!=sums.end())
                throw std::runtime_error("duplicate sum at order "+std::to_string(k));
            std::cout<<k<<" "<<count<<" unique\n";
            sums.clear();
        };
        for(auto& c:cols) sums.push_back(pack(c));
        check(1,n);
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) {
            auto v=cols[i];
            for(int c=0;c<d;c++) v[c]=(v[c]+cols[j][c])%5;
            sums.push_back(pack(v));
        }
        check(2,std::size_t(n)*(n-1)/2);
        const auto count3=n>=3?std::size_t(n)*(n-1)*(n-2)/6:0;
        sums.reserve(count3);
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) {
            std::vector<unsigned char> pair(d);
            for(int c=0;c<d;c++) pair[c]=(cols[i][c]+cols[j][c])%5;
            const auto p=pack(pair);
            for(int k=j+1;k<n;k++) {
                Key x=p;
                for(int c:S[k]) {
                    int z=(pair[c]+cols[k][c])%5;
                    if(z>=pair[c]) x+=Key(z-pair[c])*power[c];
                    else x-=Key(pair[c]-z)*power[c];
                }
                sums.push_back(x);
            }
        }
        check(3,count3);
        std::cout<<"ALL VERIFIED\n";
        return 0;
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n';return 2;
    }
}
