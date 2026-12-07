// C3-hybrid: common exact direct engine derived from #877; independent resumable batch cursor below.
// Full three-plane keys; no triple-sum table or probabilistic fingerprints.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <limits>
#include <map>
#include <memory>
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
    Key project(U keep)const{return {a&keep,b&keep,c&keep};}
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
        tick();++queries;U mask=t.support();int w=pop(mask);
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

// Each work step consumes exactly one charged unit: projected pair build,
// singleton target, pair target, pivot visit or fibre visit. Zero-cost state
// transitions merely advance exhausted cursors. No index rebuilding on resume.
class Batch {
    const Index& I; const Row& s; const std::map<Row,int>& palette;
    U mask=0,keep=0;
    std::unordered_map<Key,std::vector<int>,Hash> groups;
    std::vector<int> all;
    std::size_t build=0,single=0,pair=0,pivot=0,fibre=0;
    const std::vector<int>* pivots=nullptr;
    const std::vector<int>* hits=nullptr;
    Key projected{};int active=-1;
    enum Phase{BUILD,SINGLE,SINGLE_ROWS,PAIR_TARGET,PIVOT,PAIR_ROWS,DONE};
    Phase phase=BUILD;
    W blocked=0;
    void record(const Key& q,const Key& e,const Key& p){
        Row x{};for(int j=0;j<4;j++){int c=s[j];x[j]=(q.digit(c)+e.digit(c)+5-p.digit(c))%5;}
        auto it=palette.find(x);if(it!=palette.end())blocked|=W(1)<<it->second;
    }
    const std::vector<int>* find(const Key& q)const{
        auto i=groups.find(q);return i==groups.end()?nullptr:&i->second;
    }
    // Normalize only exhausted cursors; no uncharged scan of input rows.
    void normalize(){
        for(;;){
            if(blocked==((W(1)<<51)-1)){phase=DONE;return;}
            if(phase==BUILD&&build==I.pairs.size()){phase=SINGLE;continue;}
            if(phase==SINGLE&&single==I.cols.size()){phase=PAIR_TARGET;continue;}
            if(phase==SINGLE_ROWS&&(!hits||fibre==hits->size())){++single;phase=SINGLE;continue;}
            if(phase==PAIR_TARGET&&pair==I.pairs.size()){phase=DONE;continue;}
            if(phase==PIVOT&&pivot==pivots->size()){++pair;phase=PAIR_TARGET;continue;}
            if(phase==PAIR_ROWS&&(!hits||fibre==hits->size())){phase=PIVOT;continue;}
            return;
        }
    }
public:
    W work=0;
    Batch(const Index& i,const Row& support,const std::map<Row,int>& p):I(i),s(support),palette(p){
        for(int c:s)mask|=U(1)<<c;
        keep=~mask;
        all.resize(I.cols.size());std::iota(all.begin(),all.end(),0);
    }
    bool done(){normalize();return phase==DONE;}
    W result(){if(!done())throw std::runtime_error("incomplete batch");return blocked;}
    void step(){
        if(done())throw std::runtime_error("step after completion");
        ++work;
        switch(phase){
        case BUILD:{
            auto& g=groups[I.pairs[build].key.project(keep)];
            g.push_back(int(build++));if(g.size()>125)throw std::runtime_error("projection fibre cap");
            break;}
        case SINGLE:{
            hits=find(I.cols[single].key.project(keep));fibre=0;phase=SINGLE_ROWS;break;}
        case SINGLE_ROWS:{
            const auto& q=I.pairs[(*hits)[fibre++]];
            if(q.i!=int(single)&&q.j!=int(single))record(q.key,{},I.cols[single].key);
            break;}
        case PAIR_TARGET:{
            const auto& p=I.pairs[pair];U req=(p.key.support()&keep)|(mask&~p.key.support());
            pivots=nullptr;
            for(;req;req&=req-1){const auto& a=I.posting[first(req)];if(!pivots||a.size()<pivots->size())pivots=&a;}
            if(!pivots)pivots=&all;
            projected=p.key.project(keep);pivot=0;phase=PIVOT;break;}
        case PIVOT:{
            const auto& p=I.pairs[pair];active=(*pivots)[pivot++];
            if(active==p.i||active==p.j)break;
            const auto& c=I.cols[active];Key residual=update(projected,c.s,c.p,true).project(keep);
            if(pop(residual.support())>8)break;
            hits=find(residual);fibre=0;phase=PAIR_ROWS;break;}
        case PAIR_ROWS:{
            const auto& p=I.pairs[pair];const auto& q=I.pairs[(*hits)[fibre++]];
            if(q.i==active||q.j==active||q.i==p.i||q.i==p.j||q.j==p.i||q.j==p.j)break;
            record(q.key,I.cols[active].key,p.key);break;}
        case DONE:throw std::runtime_error("unreachable");
        }
    }
};
struct Ledger{
    W direct=0,batch=0,trials=0,started=0,completed=0,resumes=0;
    W total()const{return direct+batch;}
};
struct Decision{int selected=-1;bool known=false;};
static Decision choose(Index& I,const Row& s,const std::vector<Row>& P,const std::map<Row,int>& pm,
                       const std::vector<int>& order,const std::string& mode,int threshold,W budget,Ledger& L){
    const W d0=L.direct,b0=L.batch;
    auto remaining=[&](){return budget-L.total();};
    // Heap allocation delays batch setup until switching; it persists until
    // this candidate support is resolved. No mutation of I during a query.
    std::unique_ptr<Batch> batch;
    auto start=[&](){if(!batch){batch=std::make_unique<Batch>(I,s,pm);++L.started;}};
    auto run_batch=[&](W credit){
        ++L.resumes;
        while(!batch->done()&&credit&&remaining()){batch->step();++L.batch;--credit;}
        if(!batch->done())return false;
        ++L.completed;return true;
    };
    auto by_mask=[&](){
        W mask=batch->result();
        for(int j:order)if(!(mask&(W(1)<<j)))return Decision{j,true};
        return Decision{-1,true};
    };
    if(mode=="batch"){
        start();return run_batch(remaining())?by_mask():Decision{};
    }
    int failures=0;
    for(int j:order){
        ++L.trials;W old=I.probes;
        I.limit=old+remaining(); // old <= L.direct <= L.total, so no overflow
        bool ok=false;
        try{ok=I.accepts(s,P[j]);}
        catch(const Limit&){L.direct+=I.probes-old;return {};}
        L.direct+=I.probes-old;
        if(ok)return {j,true};
        ++failures;
        if(mode=="hybrid"&&failures>=threshold&&failures<51){
            start();
            W credit=(L.direct-d0)-(L.batch-b0); // never borrow future direct work
            if(run_batch(credit))return by_mask();
        }
    }
    return {-1,true};
}
static W parse(const char* x){
    std::string a=x;if(a.empty()||a.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("unsigned integer");
    return std::stoull(a);
}
int main(int argc,char**argv){try{
    if(argc!=5)throw std::runtime_error("scope mode threshold budget required");
    std::string scope=argv[1],mode=argv[2];
    W k=parse(argv[3]),budget=parse(argv[4]);
    if((scope!="query"&&scope!="construct")||(mode!="direct"&&mode!="batch"&&mode!="hybrid")||k<1||k>51)
        throw std::runtime_error("invalid mode or threshold");
    int n,d;if(!(std::cin>>n>>d)||n<1||n>5265||d<4||d>128)throw std::runtime_error("bounded instance required");
    std::vector<Row>S(n),P;std::set<Row> seen;
    for(auto& row:S){for(int& c:row)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        auto a=row;std::sort(a.begin(),a.end());if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)throw std::runtime_error("distinct supports");}
    std::map<Row,int> pm;
    for(int a=1;a<=4;a++)for(int b=1;b<=4;b++)for(int c=1;c<=4;c++)for(int e=1;e<=4;e++)if((a+b+c+e)%5==4){
        Row p={a,b,c,e};pm[p]=int(P.size());P.push_back(p);}
    if(P.size()!=51)throw std::runtime_error("palette");
    Index I(d,n,budget);Ledger L;std::vector<int> answer(n,-1);int processed=0;
    std::vector<int> explicit_order;
    if(scope=="query"){
        // Prefix through order three must be certified externally.
        for(int i=0;i<n-1;i++){int j;if(!(std::cin>>j)||j<0||j>=51)throw std::runtime_error("invalid prefix");
            I.append(S[i],P[j],i);answer[i]=j;++processed;}
        std::set<int> order_seen;
        for(int i=0;i<51;i++){int j;if(!(std::cin>>j)||j<0||j>=51||!order_seen.insert(j).second)throw std::runtime_error("invalid priority");
            explicit_order.push_back(j);}
    }
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected input");
    std::mt19937 rng(0);std::string status="COMPLETE";
    for(int i=processed;i<n;i++){
        std::vector<int> order(51);std::iota(order.begin(),order.end(),0);
        if(scope=="query")order=explicit_order;else std::shuffle(order.begin(),order.end(),rng);
        auto z=choose(I,S[i],P,pm,order,mode,int(k),budget,L);
        if(!z.known){status="UNKNOWN";break;}
        if(z.selected>=0){I.append(S[i],P[z.selected],i);answer[i]=z.selected;}
        ++processed;
    }
    if(L.total()>budget||(mode=="hybrid"&&L.batch>L.direct))throw std::runtime_error("credit ledger");
    std::cout<<status<<' '<<processed<<' '<<I.cols.size()<<' '<<L.direct<<' '<<L.batch<<' '<<L.trials<<' '<<L.started<<' '<<L.completed<<' '<<L.resumes<<'\n';
    for(int a:answer)std::cout<<a<<' ';
    std::cout<<'\n';return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
