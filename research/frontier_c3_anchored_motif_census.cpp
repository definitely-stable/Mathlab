// Exact anchored connected no-singleton support census, optionally weighted.
// Canonical exclusion branching; equality-partition Fourier compression.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using U=__uint128_t;using W=std::uint64_t;using Z=std::int64_t;
using Row=std::array<int,4>;
static int pop(U x){return __builtin_popcountll(W(x))+__builtin_popcountll(W(x>>64));}
static int first(U x){return W(x)?__builtin_ctzll(W(x)):64+__builtin_ctzll(W(x>>64));}
static W arg(const char*x){std::string s=x;if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("integer cap");return std::stoull(s);}
static Z power(int a,int b){Z v=1;while(b--)v*=a;return v;}
struct Limit{};
struct Orbit{
    std::array<Z,64> local{};
    std::array<Z,10> diff{};
};
struct RawOrbit{
    std::array<int,6> groups{};
    std::array<std::array<Z,5>,10> hist{};
};
struct Fourier{
    int m;
    std::vector<unsigned> signs;
    std::vector<Orbit> rows;
    explicit Fourier(int n):m(n){
        for(unsigned s=1;s<(1u<<m);s+=2)if(__builtin_popcount(s)==m/2)signs.push_back(s);
        // Same order as lexicographic combinations containing owner 0.
        std::sort(signs.begin(),signs.end(),[](unsigned a,unsigned b){
            for(int i=0;i<6;i++)if(((a^b)>>i)&1u)return ((a>>i)&1u)!=0;
            return false;
        });
        std::map<std::array<int,6>,RawOrbit> table;
        int total=int(power(5,m-1));
        for(int t=0;t<total;t++){
            int q=t;std::array<int,6> a{},g{};std::array<int,5> labels{};labels.fill(-1);
            for(int i=0;i<m-1;i++){a[i]=q%5;q/=5;}
            int next=0;
            for(int i=0;i<m;i++){if(labels[a[i]]<0)labels[a[i]]=next++;g[i]=labels[a[i]];}
            auto& o=table[g];o.groups=g;
            for(std::size_t j=0;j<signs.size();j++){
                int phase=0;for(int i=0;i<m;i++)phase+=a[i]*((signs[j]&(1u<<i))?1:4);
                ++o.hist[j][phase%5];
            }
        }
        if(table.size()!=(m==4?15u:202u))throw std::runtime_error("partition orbit count");
        for(const auto& item:table){
            const auto&o=item.second;Orbit z;
            for(unsigned s=1;s<(1u<<m);s++){
                int h=__builtin_popcount(s);std::array<int,5> counts{};
                for(int i=0;i<m;i++)if(s&(1u<<i))++counts[o.groups[i]];
                Z v=0;for(int c:counts)v+=power(4,c)*((h-c)%2?-1:1);
                if(v%5)throw std::runtime_error("local transform");
                z.local[s]=v/5;
            }
            for(std::size_t j=0;j<signs.size();j++){
                const auto&h=o.hist[j];
                if(h[1]!=h[2]||h[1]!=h[3]||h[1]!=h[4])throw std::runtime_error("orbit scalar symmetry");
                z.diff[j]=h[0]-h[1];
            }
            rows.push_back(z);
        }
    }
    std::vector<Z> weight(const std::vector<unsigned>& masks)const{
        std::array<Z,10> totals{};
        for(const auto&o:rows){
            Z w=1;for(unsigned s:masks){w*=o.local[s];if(!w)break;}
            if(w)for(std::size_t j=0;j<signs.size();j++)totals[j]+=w*o.diff[j];
        }
        Z den=power(5,m-1);
        Z upper=power(4,3*m-int(masks.size())+1);
        std::vector<Z> out;
        for(std::size_t j=0;j<signs.size();j++){
            if(totals[j]%den||totals[j]<0||totals[j]/den>upper)throw std::runtime_error("flow weight");
            out.push_back(totals[j]/den);
        }
        return out;
    }
};
struct Motif{std::vector<int> ids;std::vector<Z> weights;};
int main(int argc,char**argv){try{
    if(argc!=5)throw std::runtime_error("work, motif, orbit caps and weight mode required");
    W cap=arg(argv[1]),motif_cap=arg(argv[2]),orbit_cap=arg(argv[3]),mode=arg(argv[4]);
    if(mode>1)throw std::runtime_error("mode");
    int N,d,split;
    if(!(std::cin>>N>>d>>split)||N<1||N>1025||d<4||d>128||split<2||d-split<2)
        throw std::runtime_error("bounded instance required");
    int n=N-1;
    std::vector<Row>S(N);std::vector<U> masks(N);std::set<Row> seen;
    std::vector<std::vector<int>> posting(d);
    for(int i=0;i<N;i++){
        auto&s=S[i];for(int& c:s)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        if(s[0]>=split||s[1]>=split||s[2]<split||s[3]<split)throw std::runtime_error("typed support order");
        auto a=s;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)
            throw std::runtime_error("distinct supports");
        for(int c:s){masks[i]|=U(1)<<c;if(i<n)posting[c].push_back(i);}
    }
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected input");
    U pm=(U(1)<<split)-1;
    W nodes=0,scans=0,orbits=0,pruned=0,closed=0;
    auto tick=[&](W& x){if(nodes+scans>=cap)throw Limit{};++x;};
    std::vector<Motif> result;
    std::vector<unsigned char> state(n); // 0 available, 1 selected, 2 excluded.
    std::vector<int> chosen;
    Fourier f4(4),f6(6);
    try{
        for(int m:{4,6}){
            const auto& f=m==4?f4:f6;
            if(n<m-1)continue;
            auto dfs=[&](auto&&self,U uni,U repeat)->void{
                tick(nodes);
                int remain=m-1-int(chosen.size());U singles=uni^repeat;
                if(pop(uni&pm)>m||pop(uni&~pm)>m||
                   pop(singles&pm)>2*remain||pop(singles&~pm)>2*remain){
                    ++pruned;return;
                }
                if(!remain){
                    if(singles)throw std::runtime_error("unclosed leaf");
                    if(result.size()>=motif_cap)throw Limit{};
                    auto ids=chosen;std::sort(ids.begin(),ids.end());ids.push_back(n);
                    std::vector<Z> weights;
                    if(mode){
                        if(f.rows.size()>orbit_cap-orbits)throw Limit{};
                        orbits+=f.rows.size();
                        std::array<unsigned,128> occ{};
                        for(int j=0;j<m;j++)for(int c:S[ids[j]])occ[c]|=1u<<j;
                        std::vector<unsigned> a;for(unsigned v:occ)if(v)a.push_back(v);
                        if(int(a.size())!=pop(uni))throw std::runtime_error("motif occupancy");
                        weights=f.weight(a);
                    }
                    result.push_back({std::move(ids),std::move(weights)});return;
                }
                std::vector<int> candidates;
                if(singles){
                    bool initial=true;
                    for(U b=singles;b;b&=b-1){
                        int c=first(b);std::vector<int> v;
                        for(int i:posting[c]){tick(scans);if(!state[i])v.push_back(i);}
                        if(initial||v.size()<candidates.size()){candidates=std::move(v);initial=false;}
                        if(candidates.empty())break;
                    }
                }else{
                    // Closed partial motif: connected final motif must cross its frontier.
                    ++closed;std::vector<unsigned char> mark(n);
                    for(U b=uni;b;b&=b-1)for(int i:posting[first(b)]){
                        tick(scans);if(!state[i]&&!mark[i]){mark[i]=1;candidates.push_back(i);}
                    }
                    std::sort(candidates.begin(),candidates.end());
                }
                if(candidates.empty()){++pruned;return;}
                for(int i:candidates){
                    if(state[i])throw std::runtime_error("branch state");
                    state[i]=1;chosen.push_back(i);
                    self(self,uni|masks[i],repeat|(uni&masks[i]));
                    chosen.pop_back();state[i]=2; // exclude earlier branch representatives
                }
                for(int i:candidates)state[i]=0;
            };
            dfs(dfs,masks[n],0);
            if(!chosen.empty()||std::any_of(state.begin(),state.end(),[](int i){return i!=0;}))
                throw std::runtime_error("rollback state");
        }
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    std::cout<<"COMPLETE "<<n<<' '<<result.size()<<' '<<nodes<<' '<<scans<<' '<<orbits<<' '<<pruned<<' '<<closed<<' '<<mode<<'\n';
    for(const auto& a:result){
        std::cout<<a.ids.size();for(int i:a.ids)std::cout<<' '<<i;
        for(Z w:a.weights)std::cout<<' '<<w;
        std::cout<<'\n';
    }
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
