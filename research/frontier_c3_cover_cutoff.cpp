// Fixed-assignment replay from #904; exact lazy incumbent-cutoff star selection.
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
    int split,dim; bool multi=true,star,cutoff;
    std::vector<const std::vector<int>*> dense_vp;
    W selection_cap,star_probes=0,star_adds=0,star_selected=0,parent_visits=0;
    int witness_order=0;
    std::array<int,3> witness_left{},witness_right{};
    W queries=0,probes=0,limit,visits=0,lookups=0,typed_reject=0,pair_pivot=0,pair_gate=0;
    const std::vector<int> empty;
    explicit Index(int d,int n,W budget,int cut,bool use_star,W select_cap,bool use_cutoff):posting(d),value_posting(d),split(cut),dim(d),star(use_star),cutoff(use_cutoff),dense_vp(use_star?25*d*d:0,nullptr),selection_cap(select_cap),limit(budget){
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
        parent_visits+=best_size;
        bool chose_star=false;
        if(star&&best_size)for(int type=0;type<2;type++){
            if(weights[type]!=6)continue;
            std::array<int,6> cs{};int z=0;
            for(U left=mask&types[type];left;left&=left-1)cs[z++]=first(left);
            if(z!=6)throw std::runtime_error("saturation invariant");
            if(cutoff){
                // One cached pointer per unordered edge. Read only initialized
                // slots. A partial nonnegative cost >= incumbent cannot win
                // the strict comparison; retain the earlier cover on ties.
                constexpr int edge[6][6]={
                    {-1,0,1,2,3,4},{0,-1,5,6,7,8},{1,5,-1,9,10,11},
                    {2,6,9,-1,12,13},{3,7,10,12,-1,14},{4,8,11,13,14,-1}};
                std::array<const std::vector<int>*,15> cache;
                unsigned loaded=0;
                for(int x=0;x<6&&best_size;++x){
                    std::array<const std::vector<int>*,6> candidate;
                    std::size_t cost=0;int slots=0;
                    for(int y=0;y<6;++y){
                        if(y==x)continue;
                        int e=edge[x][y];unsigned bit=1u<<e;
                        if(!(loaded&bit)){
                            if(star_probes>=selection_cap)throw Limit{};
                            ++star_probes;
                            int a=cs[std::min(x,y)],b=cs[std::max(x,y)];
                            auto p=dense_vp[vk(a,b,t.digit(a),t.digit(b))];
                            cache[e]=p?p:&empty;loaded|=bit;
                        }
                        auto p=cache[e];
                        candidate[slots++]=p;cost+=p->size();++star_adds;
                        if(cost>=best_size)break;
                    }
                    if(slots==5&&cost<best_size){
                        candidate[5]=&empty;
                        best_size=cost;selected=candidate;use_pair=true;chose_star=true;
                    }
                }
                if(!best_size)break;
                continue;
            }
            std::array<std::array<const std::vector<int>*,6>,6> lists{};
            std::array<std::size_t,6> costs{};
            std::array<int,6> slots{};
            for(int x=0;x<6;x++)for(int y=x+1;y<6;y++){
                if(star_probes>=selection_cap)throw Limit{};
                ++star_probes;
                int a=cs[x],b=cs[y];
                auto p=dense_vp[vk(a,b,t.digit(a),t.digit(b))];
                if(!p)p=&empty;
                lists[x][slots[x]++]=p;lists[y][slots[y]++]=p;
                costs[x]+=p->size();costs[y]+=p->size();star_adds+=2;
            }
            for(int x=0;x<6;x++){
                if(slots[x]!=5)throw std::runtime_error("star size invariant");
                if(costs[x]<best_size){
                    best_size=costs[x];selected=lists[x];selected[5]=&empty;
                    use_pair=true;chose_star=true;
                }
            }
            if(!best_size)break;
        }
        if(chose_star)++star_selected;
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
                if(it!=index.end()&&it->second.first!=e&&it->second.second!=e){
                    witness_order=3;witness_left={i,j,int(cols.size())};
                    witness_right={e,it->second.first,it->second.second};return true;
                }
            }return false;
        };
        if(use_pair){for(auto p:selected)if(scan(*p))return true;return false;}
        return scan(*best);
    }
    bool accepts(const Row&s,const Row&p){
        for(const auto& col:cols){tick();++pair_gate;auto it=index.find(update(col.key,s,p));
            if(it!=index.end()){witness_order=2;witness_left={col.owner,int(cols.size()),-1};
                witness_right={it->second.first,it->second.second,-1};return false;}}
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
        if(multi)for(int k:{0,2}){int a=s[k],b=s[k+1],x=p[k],y=p[k+1];if(a>b){std::swap(a,b);std::swap(x,y);}pp[pk(a,b)].push_back(j);auto code=vk(a,b,x,y);auto& list=vp[code];list.push_back(j);if(star)dense_vp[code]=&list;}
    }
    std::array<W,11> snapshot()const{
        return {probes,queries,visits,lookups,typed_reject,pair_pivot,pair_gate,
                star_probes,star_adds,star_selected,parent_visits};
    }
};
static W number(const char* x){
    std::string s=x;if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)
        throw std::runtime_error("unsigned integer");
    return std::stoull(s);
}
int main(int argc,char**argv){try{
    if(argc!=5)throw std::runtime_error("mode budget selection_cap pair_cap required");
    std::string mode=argv[1];
    if(mode!="parent"&&mode!="star"&&mode!="cutoff")throw std::runtime_error("invalid cover mode");
    W budget=number(argv[2]),selection_cap=number(argv[3]),pair_cap=number(argv[4]);
    int n,d,cut,m;
    if(!(std::cin>>n>>d>>cut>>m)||n<1||n>1344||m<1||m>n||d<4||d>84||cut<2||cut>d-2)
        throw std::runtime_error("bounded typed anchored instance");
    std::vector<Row>S(n),P;std::set<Row> seen;
    for(auto& row:S){
        for(int& c:row)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        if(row[0]>=cut||row[1]>=cut||row[2]<cut||row[3]<cut)
            throw std::runtime_error("two coordinates per type required");
        auto a=row;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)
            throw std::runtime_error("distinct supports required");
    }
    for(int a=1;a<=4;a++)for(int b=1;b<=4;b++)for(int c=1;c<=4;c++)for(int e=1;e<=4;e++)
        if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<int>A(n);for(int& j:A)if(!(std::cin>>j)||j<0||j>=51)
        throw std::runtime_error("invalid fixed pattern");
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected data");
    if(W(n)*(n-1)/2>pair_cap){
        std::cout<<"STATUS UNKNOWN PAIR_CAP "<<m;
        for(int j=0;j<11;j++)std::cout<<" 0";
        std::cout<<'\n';return 0;
    }
    Index I(d,n,budget,cut,mode!="parent",selection_cap,mode=="cutoff");
    for(int i=0;i<m;i++)I.append(S[i],P[A[i]],i);
    int processed=m;std::string status="COMPLETE",reason="NONE";
    std::vector<std::array<W,11>> steps;
    try{
        for(int i=m;i<n;i++){
            if(!I.accepts(S[i],P[A[i]])){status="COLLISION";reason="DUPLICATE";break;}
            I.append(S[i],P[A[i]],i);++processed;steps.push_back(I.snapshot());
        }
    }catch(const Limit&){status="UNKNOWN";reason="WORK_CAP";}
    if(I.pairs.size()!=W(processed)*(processed-1)/2||I.index.size()!=I.pairs.size())
        throw std::runtime_error("pair index coverage");
    std::cout<<"STATUS "<<status<<' '<<reason<<' '<<processed;
    for(W x:I.snapshot())std::cout<<' '<<x;
    std::cout<<'\n';
    for(std::size_t j=0;j<steps.size();j++){
        std::cout<<"STEP "<<m+j;
        for(W x:steps[j])std::cout<<' '<<x;
        std::cout<<'\n';
    }
    if(status=="COLLISION"){
        if(I.witness_order!=2&&I.witness_order!=3)throw std::runtime_error("witness order");
        std::cout<<"WITNESS "<<I.witness_order;
        for(int j=0;j<I.witness_order;j++)std::cout<<' '<<I.witness_left[j];
        for(int j=0;j<I.witness_order;j++)std::cout<<' '<<I.witness_right[j];
        std::cout<<'\n';
    }
    return 0;
}catch(const std::bad_alloc&){std::cerr<<"allocation failed; no certificate\n";return 3;}
catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
