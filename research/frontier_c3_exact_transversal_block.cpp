// Bounded exact signed-motif constraint compiler for <=4 mutable owners.
// Literal nibble GF5 arithmetic; target deduplication and 2+2 MITM.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using U=std::uint64_t;
using Row=std::array<int,4>;
struct Limit{};
struct Budget{
    U cap,used=0;
    void tick(U n=1){if(n>cap-used)throw Limit{};used+=n;}
};
static U arg(const char*x){std::string s=x;if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("cap");return std::stoull(s);}
static int pc(U x){return __builtin_popcountll(x);}
static int first(U x){return __builtin_ctzll(x);}
struct GF{
    U full=0,three=0,five=0,high=0;
    explicit GF(int d){for(int c=0;c<d;c++){full|=15ull<<(4*c);three|=3ull<<(4*c);five|=5ull<<(4*c);high|=8ull<<(4*c);}}
    U add(U a,U b)const{U z=a+b;return z-5*((((z+three)&high)>>3));}
    U neg(U a)const{return add(five-a,0);}
    U sub(U a,U b)const{return add(a,neg(b));}
};
struct Event{U owners,positive,residual;bool anchor;};
struct Block{std::vector<int> owners;std::vector<std::vector<int>> domain;};
struct Result{
    int block=0,found=0;U scanned=0,targets=0,joins=0,matched=0,nodes=0;
    std::array<U,16> forbidden{};std::vector<int> values;
};
struct Half{U value,index;};
int main(int argc,char**argv){try{
    if(argc!=5)throw std::runtime_error("subset, event, compilation, search caps required");
    Budget subsets{arg(argv[1])},work{arg(argv[3])},search{arg(argv[4])};
    U event_cap=arg(argv[2]);
    int N,d,split,B;
    if(!(std::cin>>N>>d>>split>>B)||N<1||N>49||d<4||d>15||split<2||d-split<2||B<1||B>200)
        throw std::runtime_error("bounded instance");
    int n=N-1;GF gf(d);
    std::vector<Row>S(N);std::vector<U> sm(N),slots(N);std::set<Row> unique;
    for(int i=0;i<N;i++){
        auto&s=S[i];for(int&c:s)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coord");
        if(s[0]>=split||s[1]>=split||s[2]<split||s[3]<split)throw std::runtime_error("type");
        auto a=s;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!unique.insert(a).second)throw std::runtime_error("distinct");
        for(int c:s){sm[i]|=1ull<<c;slots[i]|=15ull<<(4*c);}
    }
    std::vector<Row>P;
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int e=1;e<5;e++)if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<std::array<U,51>> V(N),negV(N);
    for(int i=0;i<N;i++)for(int p=0;p<51;p++){
        U z=0;for(int j=0;j<4;j++)z|=U(P[p][j])<<(4*S[i][j]);V[i][p]=z;negV[i][p]=gf.neg(z);
    }
    std::vector<int>I(n);for(int&v:I)if(!(std::cin>>v)||v<0||v>=51)throw std::runtime_error("baseline");
    std::vector<Block> blocks;
    for(int b=0;b<B;b++){
        Block q;int k;if(!(std::cin>>k)||k<0||k>4)throw std::runtime_error("block size");
        for(int j=0;j<k;j++){
            int i,m;if(!(std::cin>>i>>m)||i<0||i>=n||m<1||m>50||(!q.owners.empty()&&i<=q.owners.back()))throw std::runtime_error("block domain");
            q.owners.push_back(i);std::vector<int>D;
            for(int t=0;t<m;t++){
                int v;if(!(std::cin>>v)||v<0||v>=51||v==I[i]||(!D.empty()&&v<=D.back()))throw std::runtime_error("replacement");
                D.push_back(v);
            }
            q.domain.push_back(std::move(D));
        }
        blocks.push_back(std::move(q));
    }
    std::string extra;if(std::cin>>extra)throw std::runtime_error("trailing input");
    std::vector<Event>E;U motif4=0,motif6=0,old_events=0,anchor_events=0;std::vector<Result> results;
    try{
        // Enumerate all literal connected 4/6-owner subsets with no singleton.
        // Distinct supports force each closed component to have >=3 owners;
        // disconnected size six would be 3+3, impossible by signed checksum.
        std::vector<int> path;
        for(int m:{4,6}){
            auto visit=[&](auto&&self,int start,U u,U rep,U ids)->void{
                subsets.tick();
                if(int(path.size())==m){
                    if(u!=rep)return;
                    U connected=sm[path[0]];
                    for(int t=0;t<m;t++)for(int i:path)if(connected&sm[i])connected|=sm[i];
                    if(connected!=u)return;
                    (m==4?motif4:motif6)++;
                    bool anchor=ids&(1ull<<n);
                    for(unsigned s=1;s<(1u<<m);s+=2)if(__builtin_popcount(s)==m/2){
                        if(E.size()>=event_cap)throw Limit{};
                        U plus=0,res=0;
                        for(int j=0;j<m;j++){
                            int i=path[j];bool pos=s&(1u<<j);if(pos)plus|=1ull<<i;
                            if(i<n)res=gf.add(res,pos?V[i][I[i]]:negV[i][I[i]]);
                        }
                        E.push_back({ids,plus,res,anchor});(anchor?anchor_events:old_events)++;
                    }
                    return;
                }
                // no singleton can be eliminated by more than four slots per remaining owner
                int rem=m-int(path.size());if(pc(u^rep)>4*rem)return;
                for(int i=start;i<=N-rem;i++){
                    path.push_back(i);self(self,i+1,u|sm[i],rep|(u&sm[i]),ids|(1ull<<i));path.pop_back();
                }
            };
            visit(visit,0,0,0,0);
        }
        for(int bi=0;bi<B;bi++){
            const auto&b=blocks[bi];int k=int(b.owners.size()),lim=1<<k;
            Result out;out.block=bi;
            U bm=0;for(int i:b.owners)bm|=1ull<<i;
            std::array<U,16> unions{},sizes{};
            std::array<std::array<U,4>,16> stride{};
            for(int m=0;m<lim;m++){
                sizes[m]=1;
                for(int j=0;j<k;j++)if(m&(1<<j)){unions[m]|=slots[b.owners[j]];stride[m][j]=sizes[m];sizes[m]*=b.domain[j].size();}
            }
            // Group by exact active variable set and signed direction.
            using Key=std::pair<int,int>;
            std::map<Key,std::unordered_set<U>> targets;
            std::array<std::array<std::unordered_map<U,std::vector<U>>,16>,2> anchor;
            for(int m=0;m<lim;m++)for(int p=0;p<51;p++){
                U outside=gf.full^unions[m];
                anchor[0][m][V[n][p]&outside].push_back(V[n][p]);
                anchor[1][m][negV[n][p]&outside].push_back(negV[n][p]);
            }
            bool constant=false;
            for(const auto&e:E){
                work.tick();++out.scanned;
                int m=0,s=0;U fixed=e.residual;
                for(int j=0;j<k;j++)if(e.owners&(1ull<<b.owners[j])){
                    int i=b.owners[j];m|=1<<j;bool pos=e.positive&(1ull<<i);
                    if(pos)s|=1<<j;
                    fixed=gf.sub(fixed,pos?V[i][I[i]]:negV[i][I[i]]);
                }
                U outside=gf.full^unions[m],need=gf.neg(fixed);
                auto insert=[&](U x){
                    work.tick();if(!m){constant=true;return;}
                    if(targets[{m,s}].insert(x).second)++out.targets;
                };
                if(!e.anchor){if(!(need&outside))insert(need);}
                else{
                    // Need signed anchor + signed block = -fixed.
                    int sign=(e.positive&(1ull<<n))?0:1;
                    auto it=anchor[sign][m].find(need&outside);
                    if(it!=anchor[sign][m].end())for(U z:it->second)insert(gf.sub(need,z));
                }
                if(constant)break;
            }
            if(constant){out.forbidden[0]=1;results.push_back(out);continue;}
            std::array<std::vector<unsigned char>,16> bad;
            for(int m=1;m<lim;m++)bad[m].resize(sizes[m]);
            for(const auto& item:targets){
                int m=item.first.first,s=item.first.second;
                std::vector<int> active;for(int j=0;j<k;j++)if(m&(1<<j))active.push_back(j);
                // Smaller half iterated, other half indexed by full GF5 sum.
                int cut=int(active.size()/2);
                auto half=[&](int a,int z){
                    std::vector<Half> H{{0,0}};
                    for(int t=a;t<z;t++){
                        int j=active[t],i=b.owners[j];std::vector<Half> next;
                        for(auto h:H)for(std::size_t p=0;p<b.domain[j].size();p++){
                            work.tick();int v=b.domain[j][p];
                            next.push_back({gf.add(h.value,(s&(1<<j))?V[i][v]:negV[i][v]),h.index+p*stride[m][j]});
                        }
                        H=std::move(next);
                    }
                    return H;
                };
                auto L=half(0,cut),R=half(cut,int(active.size()));
                if(L.size()>R.size())std::swap(L,R);
                std::unordered_map<U,std::vector<U>> index;
                for(auto h:R)index[h.value].push_back(h.index);
                for(U t:item.second)for(auto h:L){
                    work.tick();++out.joins;auto it=index.find(gf.sub(t,h.value));if(it==index.end())continue;
                    for(U j:it->second){
                        work.tick();++out.matched;U pos=h.index+j;
                        if(pos>=sizes[m])throw std::runtime_error("tuple index");
                        if(!bad[m][pos]){bad[m][pos]=1;++out.forbidden[m];}
                    }
                }
            }
            // Search the exact forbidden subtuple relations, not full GF5 sums.
            // Check each relation when its greatest variable is assigned.
            std::array<int,4> chosen{};
            auto dfs=[&](auto&&self,int j)->bool{
                search.tick();++out.nodes;
                if(j==k){for(int i=0;i<k;i++)out.values.push_back(b.domain[i][chosen[i]]);return true;}
                for(std::size_t a=0;a<b.domain[j].size();a++){
                    search.tick();++out.nodes;chosen[j]=int(a);bool ok=true;
                    for(int m=1<<j;m<(1<<(j+1));m++){
                        U p=0;for(int h=0;h<=j;h++)if(m&(1<<h))p+=chosen[h]*stride[m][h];
                        if(bad[m][p]){ok=false;break;}
                    }
                    if(ok&&self(self,j+1))return true;
                }
                return false;
            };
            out.found=dfs(dfs,0);results.push_back(out);
            if(out.found)break;
        }
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    std::cout<<"COMPLETE "<<subsets.used<<' '<<motif4<<' '<<motif6<<' '<<old_events<<' '<<anchor_events<<' '<<work.used<<' '<<search.used<<' '<<results.size()<<'\n';
    for(auto&q:results){
        std::cout<<q.block<<' '<<q.found<<' '<<q.scanned<<' '<<q.targets<<' '<<q.joins<<' '<<q.matched<<' '<<q.nodes;
        for(U x:q.forbidden)std::cout<<' '<<x;
        for(int v:q.values)std::cout<<' '<<v;
        std::cout<<'\n';
    }
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
