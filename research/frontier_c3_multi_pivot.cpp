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
    std::unordered_map<int,std::vector<int>> pp,vp;
    int split,dim; bool multi;
    W queries=0,probes=0,limit,visits=0,lookups=0,typed_reject=0,pair_pivot=0,pair_gate=0;
    const std::vector<int> empty;
    explicit Index(int d,int n,W budget,int cut,bool use_multi):posting(d),value_posting(d),split(cut),dim(d),multi(use_multi),limit(budget){
        // Bounded initial reserve, including when a large input has a small probe budget.
        auto count=std::min<std::size_t>(std::size_t(n)*(n-1)/2,100000);
        index.reserve(count);pairs.reserve(count);cols.reserve(n);
    }
    void tick(){if(probes>=limit)throw Limit{};++probes;}
    int pk(int a,int b)const{return a*dim+b;}
    int vk(int a,int b,int x,int y)const{return 25*pk(a,b)+5*x+y;}
    const std::vector<int>& get(const std::unordered_map<int,std::vector<int>>& m,int k)const{
        auto i=m.find(k);return i==m.end()?empty:i->second;
    }
    bool triple(const Key& t,int i,int j){
        tick();++queries;U mask=t.support();int w=pop(mask);
        if(w<1||w>12)throw std::runtime_error("invalid triple target weight");
        U types[2]={(U(1)<<split)-1,~((U(1)<<split)-1)};
        int weights[2]={pop(mask&types[0]),pop(mask&types[1])};
        if(weights[0]>6||weights[1]>6)throw std::runtime_error("invalid typed target");
        const std::vector<int>* best=nullptr;
        auto single=[&](int c)->const std::vector<int>&{
            bool sat=multi?weights[c>=split]==6:w==12;
            return sat?value_posting[c][t.digit(c)]:posting[c];
        };
        for(U left=mask;left;left&=left-1){int c=first(left);auto& p=single(c);
            if(!best||p.size()<best->size())best=&p;
        }
        // Six disjoint lists: each original owner has exactly two coordinates
        // of a given type, hence cannot appear in two of these lists.
        std::array<const std::vector<int>*,6> selected{};
        bool use_pair=false;std::size_t best_size=best->size();
        if(multi&&best_size)for(int type=0;type<2;type++){
            if(weights[type]<4)continue;
            std::array<int,6> cs{};int size=0;
            for(U left=mask&types[type];left;left&=left-1)cs[size++]=first(left);
            // At most six coordinates. Stable tie-break by coordinate.
            for(int x=1;x<size;x++){int c=cs[x],y=x;
                while(y>0&&(single(c).size()<single(cs[y-1]).size()||
                        (single(c).size()==single(cs[y-1]).size()&&c<cs[y-1]))){cs[y]=cs[y-1];--y;}
                cs[y]=c;
            }
            std::sort(cs.begin(),cs.begin()+4);
            std::array<const std::vector<int>*,6> lists{};int z=0;std::size_t count=0;
            for(int x=0;x<4;x++)for(int y=x+1;y<4;y++){
                int a=cs[x],b=cs[y];
                auto& p=weights[type]==6?get(vp,vk(a,b,t.digit(a),t.digit(b))):get(pp,pk(a,b));
                lists[z++]=&p;count+=p.size();
            }
            if(count<best_size){best_size=count;selected=lists;use_pair=true;}
        }
        if(use_pair)++pair_pivot;
        auto scan=[&](const std::vector<int>& list){
            for(int e:list){
                tick();++visits;if(e==i||e==j)continue;
                const auto& col=cols[e];U s=col.key.support();
                U matches=s&~((t.a^col.key.a)|(t.b^col.key.b)|(t.c^col.key.c));
                if(w+4-pop(mask&s)-pop(matches)>8)continue;
                if(multi&&(weights[0]+2-pop(mask&s&types[0])-pop(matches&types[0])>4||
                           weights[1]+2-pop(mask&s&types[1])-pop(matches&types[1])>4)){
                    ++typed_reject;continue;
                }
                ++lookups;auto it=index.find(update(t,col.s,col.p,true));
                if(it!=index.end()&&it->second.first!=e&&it->second.second!=e)return true;
            }return false;
        };
        if(use_pair){for(auto p:selected)if(scan(*p))return true;return false;}
        return scan(*best);
    }
    bool accepts(const Row&s,const Row&p){
        for(const auto& col:cols){tick();++pair_gate;if(index.count(update(col.key,s,p)))return false;}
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
        if(multi)for(int k:{0,2}){int a=s[k],b=s[k+1],x=p[k],y=p[k+1];if(a>b){std::swap(a,b);std::swap(x,y);}pp[pk(a,b)].push_back(j);vp[vk(a,b,x,y)].push_back(j);}
    }
};
int main(int argc,char**argv){try{
    if(argc!=4)throw std::runtime_error("scope mode budget required");
    std::string scope=argv[1],mode=argv[2],arg=argv[3];
    if((scope!="query"&&scope!="construct"&&scope!="extend")||(mode!="base"&&mode!="multi")||arg.empty()||arg.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("invalid arguments");
    W budget=std::stoull(arg);int n,d,cut;
    if(!(std::cin>>n>>d>>cut)||n<1||n>5265||d<4||d>128||cut<2||cut>d-2)throw std::runtime_error("bounded typed geometry required");
    std::vector<Row>S(n),P;std::set<Row> seen;
    for(auto& row:S){for(int& c:row)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        if(row[0]>=cut||row[1]>=cut||row[2]<cut||row[3]<cut)throw std::runtime_error("two coordinates per type required");
        auto a=row;std::sort(a.begin(),a.end());if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)throw std::runtime_error("distinct supports required");}
    for(int a=1;a<=4;a++)for(int b=1;b<=4;b++)for(int c=1;c<=4;c++)for(int e=1;e<=4;e++)if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    if(P.size()!=51)throw std::runtime_error("palette");
    Index I(d,n,budget,cut,mode=="multi");std::vector<int> answer(n,-1);int processed=0;std::string status="COMPLETE";
    if(scope=="extend"){
        // The supplied frozen prefix must already have been independently verified.
        // Never skip an owner: returned coefficients are a contiguous prefix.
        int m;if(!(std::cin>>m)||m<0||m>n)throw std::runtime_error("prefix length");
        std::mt19937 rng(0);
        auto priority=[&](){std::vector<int> order(51);std::iota(order.begin(),order.end(),0);
            std::shuffle(order.begin(),order.end(),rng);return order;};
        for(int i=0;i<m;i++){
            int j;if(!(std::cin>>j)||j<0||j>=51)throw std::runtime_error("prefix pattern");
            I.append(S[i],P[j],i);answer[i]=j;++processed;
            (void)priority(); // absolute owner position, including frozen rows
        }
        std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected data");
        try{for(int i=m;i<n;i++){
            int chosen=-1;for(int j:priority())if(I.accepts(S[i],P[j])){chosen=j;break;}
            if(chosen<0){status="BLOCKED";break;}
            I.append(S[i],P[chosen],i);answer[i]=chosen;++processed;
        }}catch(const Limit&){status="UNKNOWN";}
    }else if(scope=="query"){
        for(int i=0;i<n-1;i++){int j;if(!(std::cin>>j)||j<0||j>=51)throw std::runtime_error("prefix pattern");
            I.append(S[i],P[j],i);answer[i]=j;++processed;}
        int pattern;if(!(std::cin>>pattern)||pattern<0||pattern>=51)throw std::runtime_error("query pattern");
        std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected data");
        try{bool ok=I.accepts(S.back(),P[pattern]);if(ok)answer.back()=pattern;++processed;}catch(const Limit&){status="UNKNOWN";}
    }else{
        std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected data");
        std::mt19937 rng(0);
        try{for(int i=0;i<n;i++){std::vector<int> order(51);std::iota(order.begin(),order.end(),0);std::shuffle(order.begin(),order.end(),rng);
            for(int j:order)if(I.accepts(S[i],P[j])){I.append(S[i],P[j],i);answer[i]=j;break;}++processed;}}
        catch(const Limit&){status="UNKNOWN";}
    }
    std::cout<<status<<' '<<processed<<' '<<I.probes<<' '<<I.queries<<' '<<I.visits<<' '<<I.lookups<<' '<<I.typed_reject<<' '<<I.pair_pivot<<' '<<I.pair_gate<<'\n';
    for(int a:answer)std::cout<<a<<' ';std::cout<<'\n';return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
