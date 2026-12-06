// Exact quadratic-memory prefix extension, GCC C++17.
// Full three-plane keys; no triple-sum table or probabilistic fingerprints.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using U=__uint128_t;
using W=std::uint64_t;
using Row=std::array<int,4>;
struct Key {
    U a=0,b=0,c=0;
    bool operator==(const Key& x)const{return a==x.a&&b==x.b&&c==x.c;}
    U support()const{return a|b|c;}
    unsigned digit(int i)const{return unsigned((a>>i)&1)+2*unsigned((b>>i)&1)+4*unsigned((c>>i)&1);}
};
static W mix(W x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Hash { std::size_t operator()(const Key& x)const{
    W h=0x9e3779b97f4a7c15ULL;
    for(U v:{x.a,x.b,x.c}){h=mix(h^W(v));h=mix(h^W(v>>64));}return h;
}};
static int pop(U x){return __builtin_popcountll(W(x))+__builtin_popcountll(W(x>>64));}
static int first(U x){return W(x)?__builtin_ctzll(W(x)):64+__builtin_ctzll(W(x>>64));}
static Key update(Key x,const Row& s,const Row& p,bool minus=false){
    for(int j=0;j<4;j++){
        int i=s[j];unsigned a=x.digit(i),b=(a+(minus?5-p[j]:p[j]))%5;
        unsigned z=a^b;U mask=U(1)<<i;
        if(z&1)x.a^=mask;
        if(z&2)x.b^=mask;
        if(z&4)x.c^=mask;
    }return x;
}
struct Pair {Key key;int i,j;};
struct Column{Key key;Row s,p;int owner;};
struct Limit{};
struct Index {
    std::vector<Column> cols;
    std::vector<Pair> pairs;
    std::unordered_map<Key,std::pair<int,int>,Hash> index;
    std::vector<std::vector<int>> posting;
    std::vector<std::array<std::vector<int>,5>> value_posting;
    W queries=0,probes=0,limit;
    explicit Index(int d,int n,W budget):posting(d),value_posting(d),limit(budget){
        // Bounded initial reserve, including when a large input has a small probe budget.
        auto count=std::min<std::size_t>(std::size_t(n)*(n-1)/2,100000);
        index.reserve(count);pairs.reserve(count);cols.reserve(n);
    }
    void tick(){if(probes>=limit)throw Limit{};++probes;}
    bool triple(const Key& t,int i,int j){
        ++queries;U mask=t.support();int w=pop(mask);
        if(w<1||w>12)throw std::runtime_error("invalid triple target weight");
        // w=12 forces all twelve incidences distinct, hence a value match.
        const std::vector<int>* best=nullptr;
        for(U left=mask;left;left&=left-1){int c=first(left);
            auto& p=w==12?value_posting[c][t.digit(c)]:posting[c];
            if(!best||p.size()<best->size())best=&p;
        }
        for(int e:*best){
            tick();if(e==i||e==j)continue; // pair gate already excluded common-ID trades
            const auto& col=cols[e];U s=col.key.support();
            int overlap=pop(mask&s),matches=pop(s&~((t.a^col.key.a)|(t.b^col.key.b)|(t.c^col.key.c)));
            if(w+4-overlap-matches>8)continue;
            auto it=index.find(update(t,col.s,col.p,true));
            if(it!=index.end()&&it->second.first!=e&&it->second.second!=e)return true;
        }return false;
    }
    bool accepts(const Row&s,const Row&p){
        for(const auto& col:cols){tick();if(index.count(update(col.key,s,p)))return false;}
        for(const auto& pair:pairs)if(triple(update(pair.key,s,p),pair.i,pair.j))return false;
        return true;
    }
    void append(const Row&s,const Row&p,int owner){
        int j=int(cols.size());Key v=update({},s,p);
        for(int i=0;i<j;i++){
            auto key=update(cols[i].key,s,p);
            if(!index.emplace(key,std::make_pair(i,j)).second)throw std::runtime_error("duplicate pair");
            pairs.push_back({key,i,j});
        }
        cols.push_back({v,s,p,owner});
        for(int k=0;k<4;k++){posting[s[k]].push_back(j);value_posting[s[k]][p[k]].push_back(j);}
    }
};
int main(int argc,char**argv){try{
    if(argc!=2)throw std::runtime_error("probe budget required");
    std::string arg=argv[1];if(arg.empty()||arg.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("integer budget required");
    W budget=std::stoull(arg);int n,d;
    if(!(std::cin>>n>>d)||n<1||n>5265||d<4||d>128)throw std::runtime_error("bounded geometry required");
    std::vector<Row>S(n),P;std::set<Row> seen;
    for(auto& row:S){for(int& c:row)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        auto a=row;std::sort(a.begin(),a.end());if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)throw std::runtime_error("distinct supports required");}
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected geometry data");
    for(int a=1;a<=4;a++)for(int b=1;b<=4;b++)for(int c=1;c<=4;c++)for(int e=1;e<=4;e++)if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    if(P.size()!=51)throw std::runtime_error("palette");
    Index I(d,n,budget);std::vector<int> answer(n,-1);std::mt19937 rng(0);int processed=0;std::string status="COMPLETE";
    try{for(int i=0;i<n;i++){
        std::vector<int> order(51);std::iota(order.begin(),order.end(),0);std::shuffle(order.begin(),order.end(),rng);
        for(int j:order)if(I.accepts(S[i],P[j])){I.append(S[i],P[j],i);answer[i]=j;break;}
        ++processed;
    }}catch(const Limit&){status="BUDGET_EXCEEDED";}
    std::cerr<<status<<" processed "<<processed<<" accepted "<<I.cols.size()<<" pair_keys "<<I.index.size()<<" triple_queries "<<I.queries<<" probes "<<I.probes<<'\n';
    for(int a:answer)std::cout<<a<<' ';
    std::cout<<'\n';return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
