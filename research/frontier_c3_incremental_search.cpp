// Bounded exact prefix search: full keys, not probabilistic fingerprints.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <vector>

using Key = __uint128_t;
using Word = std::uint64_t;
using Row = std::array<int,4>;

static Word mix(Word x) {
    x ^= x >> 30; x *= 0xbf58476d1ce4e5b9ULL;
    x ^= x >> 27; x *= 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}
static Word hash_key(Key x) {
    return mix(Word(x)) ^ mix(Word(x >> 64) + 0x9e3779b97f4a7c15ULL);
}
class ExactSet {
    std::vector<Key> keys;
    std::size_t mask;
public:
    explicit ExactSet(std::size_t n) {
        std::size_t s=2;
        // Conservative load bound, for the explicit N<=425 limit.
        while (s <= n + n/2) s *= 2;
        keys.resize(s); mask=s-1;
    }
    bool contains(Key x) const {
        if (!x) throw std::runtime_error("zero membership key");
        auto p=hash_key(x)&mask;
        while(keys[p]) {
            if(keys[p]==x) return true;
            p=(p+1)&mask;
        }
        return false;
    }
    void insert(Key x) {
        if (!x) throw std::runtime_error("zero index key");
        auto p=hash_key(x)&mask;
        while(keys[p]) {
            if(keys[p]==x) throw std::runtime_error("duplicate exact key");
            p=(p+1)&mask;
        }
        keys[p]=x;
    }
};
static Key add(Key x, const Row& pos, const Row& val) {
    for(int k=0;k<4;k++) {
        int shift=3*pos[k];
        unsigned a=(x>>shift)&7, b=a+val[k];
        if(b>=5) b-=5;
        x ^= Key(a^b)<<shift;
    }
    return x;
}
int main() {
    try {
        int n,m;
        if(!(std::cin>>n>>m) || n<1 || n>425 || m<4 || m>42)
            throw std::runtime_error("bounded instance required");
        std::vector<Row> S(n);
        std::set<Row> seen;
        for(auto& row:S) {
            for(int& x:row)
                if(!(std::cin>>x) || x<0 || x>=m)
                    throw std::runtime_error("bad coordinate");
            Row sorted=row;
            std::sort(sorted.begin(),sorted.end());
            if(std::adjacent_find(sorted.begin(),sorted.end())!=sorted.end()
                    || !seen.insert(sorted).second)
                throw std::runtime_error("distinct supports required");
        }
        std::string extra;
        if(std::cin>>extra) throw std::runtime_error("unexpected input");
        std::vector<Row> P;
        for(int a=1;a<=4;a++) for(int b=1;b<=4;b++)
        for(int c=1;c<=4;c++) for(int d=1;d<=4;d++)
            if((a+b+c+d)%5==4) P.push_back({a,b,c,d});
        if(P.size()!=51) throw std::runtime_error("palette");
        std::mt19937 rng(0);
        std::vector<int> answer(n,-1);
        std::vector<Key> singles,pairs;
        const auto count2=std::size_t(n)*(n-1)/2;
        const auto count3=n>=3?std::size_t(n)*(n-1)*(n-2)/6:0;
        ExactSet I2(count2),I3(count3);
        std::uint64_t probes=0;
        for(int i=0;i<n;i++) {
            std::vector<int> order(51);
            std::iota(order.begin(),order.end(),0);
            std::shuffle(order.begin(),order.end(),rng);
            int found=-1;
            for(int j:order) {
                bool ok=true;
                for(Key x:singles)
                    if(I2.contains(add(x,S[i],P[j]))) {ok=false;break;}
                if(!ok) continue;
                for(Key x:pairs) {
                    ++probes;
                    if(I3.contains(add(x,S[i],P[j]))) {ok=false;break;}
                }
                if(ok) {found=j;break;}
            }
            if(found<0) continue; // explicit -1, not a full solution
            answer[i]=found;
            const auto& a=P[found];
            for(Key x:pairs) I3.insert(add(x,S[i],a));
            for(Key x:singles) {
                Key y=add(x,S[i],a);
                I2.insert(y);pairs.push_back(y);
            }
            singles.push_back(add(0,S[i],a));
        }
        std::cerr<<"accepted "<<singles.size()<<"/"<<n<<" triple_lookup_probes "<<probes<<"\n";
        for(int a:answer) std::cout<<a<<' ';
        std::cout<<'\n';
        return 0;
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n';return 2;
    }
}
