// Exact literal signed trade ledger for exceptional multiplicity profiles.
// Derived from frontier_c3_batched_palette.cpp at frozen #882; canonical eligible pivot.
// Prefix uniqueness through order 3 is an external precondition.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using U=__uint128_t;
using W=std::uint64_t;
using Row=std::array<int,4>;
struct Key{
    U a=0,b=0,c=0;
    bool operator==(const Key& x)const{return a==x.a&&b==x.b&&c==x.c;}
    U support()const{return a|b|c;}
    unsigned digit(int i)const{return unsigned((a>>i)&1)+2*unsigned((b>>i)&1)+4*unsigned((c>>i)&1);}
    Key project(U keep)const{return {a&keep,b&keep,c&keep};}
};
static W mix(W x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Hash{std::size_t operator()(const Key& x)const{
    W h=0x9e3779b97f4a7c15ULL;
    for(U v:{x.a,x.b,x.c}){h=mix(h^W(v));h=mix(h^W(v>>64));}return h;
}};
static int pop(U x){return __builtin_popcountll(W(x))+__builtin_popcountll(W(x>>64));}
static int first(U x){return W(x)?__builtin_ctzll(W(x)):64+__builtin_ctzll(W(x>>64));}
static Key add(Key x,const Row&s,const Row&p,bool minus=false,U keep=~U(0)){
    for(int j=0;j<4;j++){int i=s[j];U m=U(1)<<i;if(!(keep&m))continue;
        unsigned a=x.digit(i),b=(a+(minus?5-p[j]:p[j]))%5,z=a^b;
        if(z&1)x.a^=m;
        if(z&2)x.b^=m;
        if(z&4)x.c^=m;
    }return x;
}
struct Col{Key key;Row s,p;};
struct Pair{Key key;int i,j;};
struct Witness{int order;std::vector<int> pos,neg;};
struct Limit{};
int main(int argc,char**argv){try{
    if(argc!=3)throw std::runtime_error("work and event budgets required");
    std::string evarg=argv[2];if(evarg.empty()||evarg.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("event budget");
    W event_cap=std::stoull(evarg);
    std::string arg=argv[1];if(arg.empty()||arg.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("integer budget");
    W budget=std::stoull(arg),visits=0,lookups=0,fibres=0;
    auto tick=[&](){if(visits>=budget||fibres>=budget-visits)throw Limit{};};
    int N,d,split;if(!(std::cin>>N>>d>>split)||N<1||N>1025||d<4||d>128||split<2||d-split<2)throw std::runtime_error("bounded instance required");
    int n=N-1;
    std::vector<Row>S(N),P;std::set<Row> seen;
    for(auto& row:S){for(int& c:row)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        if(row[0]>=split||row[1]>=split||row[2]<split||row[3]<split)throw std::runtime_error("typed support order");
        auto a=row;std::sort(a.begin(),a.end());if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)throw std::runtime_error("distinct supports");}
    std::map<Row,int> pindex;
    for(int a=1;a<=4;a++)for(int b=1;b<=4;b++)for(int c=1;c<=4;c++)for(int e=1;e<=4;e++)if((a+b+c+e)%5==4){
        Row p={a,b,c,e};pindex[p]=int(P.size());P.push_back(p);}
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<Col>C;std::vector<std::vector<int>> posting(d);std::vector<int> all;
    for(int i=0;i<n;i++){int j;if(!(std::cin>>j)||j<0||j>=51)throw std::runtime_error("invalid prefix pattern");
        C.push_back({add({},S[i],P[j]),S[i],P[j]});all.push_back(i);for(int c:S[i])posting[c].push_back(i);}
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected input");
    U mask=0;for(int c:S.back())mask|=U(1)<<c;U keep=~mask;
    std::vector<Pair> pairs;
    std::unordered_map<Key,std::vector<int>,Hash> groups;
    std::unordered_map<Key,bool,Hash> unique;
    int max_fibre=0;
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
        Key k=add(C[i].key,C[j].s,C[j].p);
        if(!unique.emplace(k,true).second)throw std::runtime_error("nonunique prefix pair");
        auto& f=groups[k.project(keep)];f.push_back(int(pairs.size()));
        max_fibre=std::max(max_fibre,int(f.size()));if(max_fibre>125)throw std::runtime_error("fibre bound");
        pairs.push_back({k,i,j});
    }
    unique.clear();unique.rehash(0);
    std::map<int,Witness> bad;
    struct Event{int pattern,order;std::vector<int> pos,neg;};
    std::vector<Event> events;
    std::array<W,51> m2{},m3{};
    std::array<std::array<std::array<W,51>,4>,2> classes{};
    auto record=[&](Key q,Key e,Key p,std::vector<int> pos,std::vector<int> neg){
        Row a{};for(int i=0;i<4;i++){int c=S.back()[i];a[i]=(q.digit(c)+e.digit(c)+5-p.digit(c))%5;}
        auto it=pindex.find(a);if(it!=pindex.end()){
            int k=int(pos.size());
            ++(k==2?m2:m3)[it->second];
            U pm=0,lm=0;for(int z:S.back())(z<split?pm:lm)|=U(1)<<z;
            for(int j:neg)for(int z:S[j])(z<split?pm:lm)|=U(1)<<z;
            int type=(pop(pm)==2*k?1:0)+(pop(lm)==2*k?2:0);
            ++classes[k-2][type][it->second];
            if(events.size()>=event_cap)throw Limit{};
            std::sort(pos.begin(),pos.end());std::sort(neg.begin(),neg.end());
            events.push_back({it->second,k,pos,neg});
            bad.emplace(it->second,Witness{k,std::move(pos),std::move(neg)});
        }
    };
    try{
        for(int i=0;i<n;i++){auto it=groups.find(C[i].key.project(keep));if(it==groups.end())continue;
            for(int j:it->second){tick();++fibres;const auto&q=pairs[j];if(q.i==i||q.j==i)continue;
                record(q.key,{},C[i].key,{q.i,q.j},{i});}}
        for(const auto&p:pairs){
            U req=(p.key.support()&keep)|(mask&~p.key.support());
            const std::vector<int>* best=nullptr;int anchor=-1;
            for(;req;req&=req-1){int k=first(req);const auto& a=posting[k];if(!best||a.size()<best->size()){best=&a;anchor=k;}}
            if(!best)best=&all;
            Key projected=p.key.project(keep);
            for(int e:*best){tick();++visits;if(e==p.i||e==p.j)continue;
                const auto& c=C[e];Key residual=add(projected,c.s,c.p,true,keep);++lookups;
                if(pop(residual.support())>8)continue;
                auto it=groups.find(residual);if(it==groups.end())continue;
                for(int j:it->second){tick();++fibres;const auto&q=pairs[j];
                    if(q.i==e||q.j==e||q.i==p.i||q.i==p.j||q.j==p.i||q.j==p.j)continue;
                    // A triple hits the chosen required coordinate. Count only its least
                    // eligible owner (not necessarily its least owner overall).
                    auto eligible=[&](int i){return anchor<0 || C[i].key.digit(anchor)!=0;};
                    if((q.i<e&&eligible(q.i))||(q.j<e&&eligible(q.j)))continue;
                    record(q.key,c.key,p.key,{q.i,q.j,e},{p.i,p.j});
                }
            }
        }
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    for(int j=0;j<51;j++){
        if(m2[j]>4 || m3[j]+W(std::max(0,n-3))*m2[j]>W(n)*W(std::max(0,n-1))/2)
            throw std::runtime_error("prefix spectrum bound failed");
    }
    std::cout<<"COMPLETE "<<events.size()<<' '<<bad.size()<<' '<<groups.size()<<' '<<max_fibre<<' '<<visits<<' '<<lookups<<' '<<fibres<<'\n';
    for(const auto& e:events){
        std::cout<<e.pattern<<' '<<e.order;
        for(int i:e.neg)std::cout<<' '<<i;
        for(int i:e.pos)std::cout<<' '<<i;
        std::cout<<'\n';
    }
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
