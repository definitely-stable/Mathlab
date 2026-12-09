// Independent support-partition census of saturated pairs and triples.
// No projected sum hash or stored triple sums. GCC C++17.
#include <algorithm>
#include <array>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using U=__uint128_t;using W=std::uint64_t;using Row=std::array<int,4>;
static int pop(U x){return __builtin_popcountll(W(x))+__builtin_popcountll(W(x>>64));}
static int first(U x){return W(x)?__builtin_ctzll(W(x)):64+__builtin_ctzll(W(x>>64));}
static W arg(const char*x){std::string s=x;if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("integer cap");return std::stoull(s);}
struct Col{Row s,p;U pm=0,lm=0;};
struct Stats{
    std::array<W,4> left{};
    W raw=0,disjoint=0,upper=0,raw_exact=0,exact=0,max_raw=0,max_disjoint=0,max_compatible=0;
    std::array<W,51> raw_count{},count{};
};
struct Limit{};
int main(int argc,char**argv){try{
    if(argc!=3)throw std::runtime_error("left and work caps");
    W left_cap=arg(argv[1]),work_cap=arg(argv[2]),visits=0,extension_checks=0;
    int N,d,split;
    if(!(std::cin>>N>>d>>split)||N<1||N>1025||d<4||d>128||split<2||d-split<2)
        throw std::runtime_error("bounded instance required");
    int n=N-1;
    std::vector<Col>C(N);std::set<Row> seen;
    for(auto& c:C){
        for(int& z:c.s)if(!(std::cin>>z)||z<0||z>=d)throw std::runtime_error("coordinate");
        if(c.s[0]>=split||c.s[1]>=split||c.s[2]<split||c.s[3]<split)throw std::runtime_error("typed support order");
        auto a=c.s;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)throw std::runtime_error("distinct supports");
        for(int z:c.s)(z<split?c.pm:c.lm)|=U(1)<<z;
    }
    std::vector<Row>P;std::map<Row,int> pindex;
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int e=1;e<5;e++)
        if((a+b+c+e)%5==4){Row v{a,b,c,e};pindex[v]=int(P.size());P.push_back(v);}
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<std::vector<int>> posting(d*d);
    for(int i=0;i<n;i++){
        int j;if(!(std::cin>>j)||j<0||j>=51)throw std::runtime_error("pattern");
        C[i].p=P[j];int a=C[i].s[0],b=C[i].s[1];if(a>b)std::swap(a,b);
        posting[a*d+b].push_back(i);
    }
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected input");
    W left_total=W(n)+W(n)*W(std::max(0,n-1))/2;
    if(left_total>left_cap){std::cout<<"UNKNOWN\n";return 0;}
    std::array<int,128> slot{};slot.fill(-1);
    for(int j=0;j<4;j++)slot[C[n].s[j]]=j;
    Stats stats[2];std::array<W,51> overlap{};
    auto tick=[&](W&counter){if(visits+extension_checks>=work_cap)throw Limit{};++counter;};
    auto process=[&](int k,int a,int b){
        auto& st=stats[k-2];
        U pm=C[n].pm|C[a].pm,lm=C[n].lm|C[a].lm;
        if(k==3){pm|=C[b].pm;lm|=C[b].lm;}
        int type=(pop(pm)==2*k?1:0)+(pop(lm)==2*k?2:0);
        ++st.left[type];if(type!=3)return;
        // Outside coefficients are literally fixed by the disjoint left owners.
        std::array<int,128> target{};
        for(int i:{a,b})if(i>=0)for(int j=0;j<4;j++)target[C[i].s[j]]=C[i].p[j];
        std::array<int,3> chosen{};
        W raw=0,disjoint=0,compatible=0;
        std::array<bool,51> raw_seen{};
        auto dfs=[&](auto&&self,U pp,U ll,int depth,bool is_disjoint)->void{
            if(!pp){
                if(ll||depth!=k)throw std::runtime_error("partition depth");
                ++raw;if(is_disjoint)++disjoint;
                Row pattern{};bool equal=true;
                for(int h=0;h<depth;h++){
                    const auto& c=C[chosen[h]];
                    for(int j=0;j<4;j++){
                        int z=c.s[j],v=c.p[j];
                        if(slot[z]>=0)pattern[slot[z]]=v;
                        else if(target[z]!=v)equal=false;
                    }
                }
                if(!equal)return;
                auto it=pindex.find(pattern);
                if(it==pindex.end())throw std::runtime_error("saturation checksum");
                int p=it->second;
                if(raw_seen[p])throw std::runtime_error("nonunique compatible prefix sum");
                raw_seen[p]=true;++compatible;++st.raw_exact;++st.raw_count[p];
                if(is_disjoint){
                    ++st.exact;++st.count[p];
                    // Every HH order-2 witness extends to an overlapping HH
                    // order-3 witness precisely via a support-disjoint old owner.
                    if(k==2)for(int i=0;i<n;i++){
                        tick(extension_checks);
                        if(!(C[i].pm&pm)&&!(C[i].lm&lm))++overlap[p];
                    }
                }
                return;
            }
            int u=first(pp);U rest=pp&~(U(1)<<u);
            for(U bits=rest;bits;bits&=bits-1){
                int v=first(bits);U remaining=rest&~(U(1)<<v);
                for(int e:posting[u*d+v]){
                    tick(visits);
                    const auto& c=C[e];
                    if((c.lm&ll)!=c.lm)continue;
                    chosen[depth]=e;
                    self(self,remaining,ll^c.lm,depth+1,is_disjoint&&e!=a&&e!=b);
                }
            }
        };
        dfs(dfs,pm,lm,0,true);
        W generic=k==2?17:1349; // k! times P_k^2, less original new-owner matching.
        if(raw>generic||compatible>51||disjoint>raw)throw std::runtime_error("partition bounds");
        st.raw+=raw;st.disjoint+=disjoint;st.upper+=std::min<W>(51,disjoint);
        st.max_raw=std::max(st.max_raw,raw);st.max_disjoint=std::max(st.max_disjoint,disjoint);
        st.max_compatible=std::max(st.max_compatible,compatible);
    };
    try{
        for(int a=0;a<n;a++)process(2,a,-1);
        for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)process(3,a,b);
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    if(stats[0].raw_exact!=stats[0].exact)throw std::runtime_error("order2 overlap");
    for(int j=0;j<51;j++)if(stats[1].raw_count[j]!=stats[1].count[j]+overlap[j])
        throw std::runtime_error("local saturation overlap identity");
    std::cout<<"COMPLETE "<<n<<' '<<left_total<<' '<<visits<<' '<<extension_checks<<'\n';
    for(int i=0;i<2;i++){
        const auto& s=stats[i];std::cout<<"ORDER "<<i+2;
        for(W z:s.left)std::cout<<' '<<z;
        std::cout<<' '<<s.raw<<' '<<s.disjoint<<' '<<s.upper<<' '<<s.raw_exact<<' '<<s.exact
                 <<' '<<s.max_raw<<' '<<s.max_disjoint<<' '<<s.max_compatible<<'\n';
    }
    for(int j=0;j<51;j++)std::cout<<"PATTERN "<<j<<' '<<stats[0].raw_count[j]<<' '<<stats[0].count[j]
        <<' '<<stats[1].raw_count[j]<<' '<<stats[1].count[j]<<' '<<overlap[j]<<'\n';
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
