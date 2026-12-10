// Exact conditional signed motif weights, bounded meet-in-the-middle.
// Keys encode literal shared GF(5) coordinates in base five, never fingerprints.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using W=std::uint64_t;
using Row=std::array<int,4>;
struct Limit{};
static W number(const char* x){
    std::string s=x;
    if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)
        throw std::runtime_error("unsigned integer");
    return std::stoull(s);
}
static W pow51(int n){W z=1;while(n--)z*=51;return z;}
struct Result{W count=0;std::array<W,51> hist{};};
struct Ledger{
    W cap, trials=0, leaves=0, peak=0;
    void tick(){if(trials==cap)throw Limit{};++trials;}
};
static Result solve(int m,unsigned sign,int pivot,const std::vector<Row>& S,
                    const std::vector<int>& fixed,const std::vector<Row>& P,Ledger& ledger){
    std::array<int,128> target{},occ{};
    std::vector<int> free;
    unsigned fm=0;
    auto factor=[&](int i){return (sign&(1u<<i))?1:4;};
    for(int i=0;i<m;i++){
        if(fixed[i]<0){
            free.push_back(i);fm|=1u<<i;
            for(int c:S[i])occ[c]|=1u<<i;
        }else for(int j=0;j<4;j++){
            int c=S[i][j];target[c]=(target[c]+5-(factor(i)*P[fixed[i]][j])%5)%5;
        }
    }
    Result out;
    for(int c=0;c<128;c++)if(!occ[c]&&target[c])return out;
    int f=int(free.size()),a_size=f/2;
    unsigned am=0;int best=-1;
    // Deterministic balanced split; maximize exclusive free coordinates.
    for(unsigned a=0;a<(1u<<m);a++){
        if((a&fm)!=a||__builtin_popcount(a)!=a_size||
                (pivot>=0&&(a&(1u<<pivot))))continue;
        unsigned b=fm^a;int cost=0;
        for(int mask:occ)if(mask&&(!(unsigned(mask)&a)||!(unsigned(mask)&b)))++cost;
        if(cost>best){best=cost;am=a;}
    }
    if(best<0)throw std::runtime_error("split");
    unsigned bm=fm^am;
    std::vector<int> shared;
    for(int c=0;c<128;c++)if((unsigned(occ[c])&am)&&(unsigned(occ[c])&bm))shared.push_back(c);
    // At most 24 distinct coordinates; 5^24 < 2^64.
    if(shared.size()>24)throw std::runtime_error("key size");
    struct Group{
        std::vector<int> ids;
        std::vector<std::vector<int>> close;
    };
    auto group=[&](unsigned mask,unsigned other){
        Group g;
        for(int i:free)if(mask&(1u<<i))g.ids.push_back(i);
        // Prefer orders closing exclusive coordinates at earlier levels.
        auto order=g.ids;auto chosen=order;int score=-1;
        do{
            int s=0;unsigned seen=0;
            for(int i:order){
                unsigned next=seen|(1u<<i);
                for(int v:occ)if(v&&!(unsigned(v)&other)&&
                         (unsigned(v)&next)==unsigned(v)&&(unsigned(v)&seen)!=unsigned(v))
                    s+=int(order.size())-__builtin_popcount(seen);
                seen=next;
            }
            if(s>score){score=s;chosen=order;}
        }while(std::next_permutation(order.begin(),order.end()));
        g.ids=chosen;g.close.resize(chosen.size());
        for(int c=0;c<128;c++)if(occ[c]&&!(unsigned(occ[c])&other)&&
                                    (unsigned(occ[c])&mask)){
            for(int j=int(chosen.size())-1;j>=0;j--)if(unsigned(occ[c])&(1u<<chosen[j])){
                g.close[j].push_back(c);break;
            }
        }
        return g;
    };
    Group a=group(am,bm),b=group(bm,am);
    std::unordered_map<W,W> left;
    // Avoid allocating a worst-case hash table for heavily pruned motifs.
    left.reserve(std::size_t(std::min<W>(pow51(a_size),4096)));
    auto enumerate=[&](const Group& g,bool store){
        std::array<int,128> sum{};
        auto dfs=[&](auto&& self,int depth,int choice)->void{
            if(depth==int(g.ids.size())){
                ++ledger.leaves;
                W key=0;
                for(int c:shared)key=5*key+W(store?sum[c]:(target[c]+5-sum[c])%5);
                if(store){
                    ++left[key];ledger.peak=std::max(ledger.peak,W(left.size()));
                }else{
                    auto it=left.find(key);
                    if(it!=left.end()){
                        out.count+=it->second;
                        if(pivot>=0){
                            if(choice<0)throw std::runtime_error("missing pivot choice");
                            out.hist[choice]+=it->second;
                        }
                    }
                }
                return;
            }
            int i=g.ids[depth],fct=factor(i);
            for(int p=0;p<51;p++){
                ledger.tick();
                for(int j=0;j<4;j++){
                    int c=S[i][j];sum[c]=(sum[c]+fct*P[p][j])%5;
                }
                bool valid=true;
                for(int c:g.close[depth])if(sum[c]!=target[c]){valid=false;break;}
                if(valid)self(self,depth+1,i==pivot?p:choice);
                for(int j=0;j<4;j++){
                    int c=S[i][j];sum[c]=(sum[c]+(5-fct)*P[p][j])%5;
                }
            }
        };
        dfs(dfs,0,-1);
    };
    enumerate(a,true);
    if(!left.empty())enumerate(b,false);
    if(out.count>pow51(f))throw std::runtime_error("count bound");
    if(pivot>=0){
        W z=0;for(W v:out.hist){if(v>pow51(f-1))throw std::runtime_error("conditional bound");z+=v;}
        if(z!=out.count)throw std::runtime_error("histogram sum");
    }
    return out;
}
int main(int argc,char**argv){try{
    if(argc!=3)throw std::runtime_error("trial cap and event cap required");
    Ledger ledger{number(argv[1])};
    W event_cap=number(argv[2]),n;
    if(!(std::cin>>n)||n>event_cap||event_cap>200000)throw std::runtime_error("bounded events");
    std::vector<Row>P;
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int d=1;d<5;d++)
        if((a+b+c+d)%5==4)P.push_back({a,b,c,d});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<Result> results;results.reserve(n);std::vector<int> pivots;
    try{
        for(W e=0;e<n;e++){
            int m,pivot;unsigned sign;
            if(!(std::cin>>m>>sign>>pivot)||(m!=4&&m!=6)||sign>=(1u<<m)||
                !(sign&1)||__builtin_popcount(sign)!=m/2||pivot< -1||pivot>=m)
                throw std::runtime_error("signed event");
            std::vector<Row>S(m);std::vector<int> fixed(m);
            for(int i=0;i<m;i++){
                for(int& c:S[i])if(!(std::cin>>c)||c<0||c>=128)throw std::runtime_error("coordinate");
                auto z=S[i];std::sort(z.begin(),z.end());
                if(std::adjacent_find(z.begin(),z.end())!=z.end())throw std::runtime_error("support");
                if(!(std::cin>>fixed[i])||fixed[i]< -1||fixed[i]>=51||(i==pivot&&fixed[i]>=0))
                    throw std::runtime_error("fixed pattern");
            }
            results.push_back(solve(m,sign,pivot,S,fixed,P,ledger));pivots.push_back(pivot);
        }
    }catch(const Limit&){std::cout<<"UNKNOWN "<<ledger.trials<<"\n";return 0;}
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected input");
    std::cout<<"COMPLETE "<<n<<' '<<ledger.trials<<' '<<ledger.leaves<<' '<<ledger.peak<<"\n";
    for(W i=0;i<n;i++){
        std::cout<<i<<' '<<results[i].count;
        if(pivots[i]>=0)for(W v:results[i].hist)std::cout<<' '<<v;
        std::cout<<'\n';
    }
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
