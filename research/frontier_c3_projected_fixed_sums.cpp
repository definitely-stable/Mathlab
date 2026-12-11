// Exact projected fixed-subset compiler; no global motif enumeration.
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
using K=std::array<U,6>;
struct Hash{
    std::size_t operator()(const K&a)const noexcept{
        U h=0x9e3779b97f4a7c15ull;
        for(U x:a){x^=x>>30;x*=0xbf58476d1ce4e5b9ull;x^=x>>27;x*=0x94d049bb133111ebull;x^=x>>31;h^=x+0x9e3779b97f4a7c15ull+(h<<6)+(h>>2);}
        return h;
    }
};
static K mask_or(K a,const K&b){for(int j=0;j<6;j++)a[j]|=b[j];return a;}
static K project(K a,const K&m){for(int j=0;j<6;j++)a[j]&=m[j];return a;}
struct GF{
    K full{},three{},five{},high{};
    explicit GF(int d){for(int c=0;c<d;c++){int w=c/16,s=4*(c%16);full[w]|=15ull<<s;three[w]|=3ull<<s;five[w]|=5ull<<s;high[w]|=8ull<<s;}}
    K add(K a,const K&b)const{for(int j=0;j<6;j++){U z=a[j]+b[j];a[j]=z-5*((((z+three[j])&high[j])>>3));}return a;}
    K neg(K a)const{for(int j=0;j<6;j++)a[j]=five[j]-a[j];return add(a,K{});}
    K sub(K a,const K&b)const{return add(a,neg(b));}
    K outside(K a)const{for(int j=0;j<6;j++)a[j]=full[j]^a[j];return a;}
};
struct Block{std::vector<int> owners;std::vector<std::vector<int>> domain;};
struct Result{
    int block=0,found=0;U fixed=0,projection=0,joins=0,targets=0,probes=0,matched=0,nodes=0,work=0,peak=0,rejected=0;
    std::array<U,16> forbidden{};std::vector<int> values;
};
struct Half{K value;U index;};
using Groups=std::unordered_map<K,std::vector<const K*>,Hash>;
using Set=std::unordered_set<K,Hash>;
int main(int argc,char**argv){try{
    if(argc!=6)throw std::runtime_error("fixed sum, projection join, work, search, distinct key caps required");
    U sum_cap=arg(argv[1]),key_cap=arg(argv[5]);Budget join{arg(argv[2])},work{arg(argv[3])},search{arg(argv[4])};
    int N,d,split,B,T;
    if(!(std::cin>>N>>d>>split>>B>>T)||N<1||N>161||d<4||d>84||split<2||d-split<2||B<1||B>200||T<0||T>51)
        throw std::runtime_error("bounded instance");
    int n=N-1;GF gf(d);
    std::vector<Row>S(N);std::vector<K> slots(N);std::set<Row> unique;
    for(int i=0;i<N;i++){
        auto&s=S[i];for(int&c:s)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coord");
        if(s[0]>=split||s[1]>=split||s[2]<split||s[3]<split)throw std::runtime_error("type");
        auto a=s;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!unique.insert(a).second)throw std::runtime_error("distinct");
        for(int c:s)slots[i][c/16]|=15ull<<(4*(c%16));
    }
    std::vector<Row>P;
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int e=1;e<5;e++)if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<std::array<K,51>> V(N),negV(N);
    for(int i=0;i<N;i++)for(int p=0;p<51;p++){
        K z{};for(int j=0;j<4;j++)z[S[i][j]/16]|=U(P[p][j])<<(4*(S[i][j]%16));V[i][p]=z;negV[i][p]=gf.neg(z);
    }
    std::vector<int>I(n);for(int&v:I)if(!(std::cin>>v)||v<0||v>=51)throw std::runtime_error("baseline");
    std::vector<int> target;
    for(int j=0;j<T;j++){int p;if(!(std::cin>>p)||p<0||p>=51||(!target.empty()&&p<=target.back()))throw std::runtime_error("target");target.push_back(p);}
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
    std::vector<Result> results;
    try{
        for(int bi=0;bi<B;bi++){
            const auto&b=blocks[bi];int k=int(b.owners.size()),lim=1<<k;
            Result out;out.block=bi;U before=work.used;
            std::vector<K> fixed;
            for(int i=0;i<n;i++)if(!std::binary_search(b.owners.begin(),b.owners.end(),i))fixed.push_back(V[i][I[i]]);
            U h=fixed.size(),total=1+h+(h>=2?h*(h-1)/2:0)+(h>=3?h*(h-1)*(h-2)/6:0);
            if(total>sum_cap)throw Limit{};
            std::array<std::vector<K>,4> sums;
            sums[0].push_back(K{});sums[1]=fixed;
            sums[2].reserve(h>=2?h*(h-1)/2:0);sums[3].reserve(h>=3?h*(h-1)*(h-2)/6:0);
            work.tick(total);out.fixed=total;
            for(std::size_t i=0;i<h;i++)for(std::size_t j=i+1;j<h;j++){
                K x=gf.add(fixed[i],fixed[j]);sums[2].push_back(x);
                for(std::size_t l=j+1;l<h;l++)sums[3].push_back(gf.add(x,fixed[l]));
            }
            bool constant=false;
            for(int t=1;t<=3;t++){
                std::sort(sums[t].begin(),sums[t].end());
                if(std::adjacent_find(sums[t].begin(),sums[t].end())!=sums[t].end()){constant=true;break;}
            }
            std::array<K,16> unions{};
            std::array<U,16> sizes{};
            std::array<std::array<U,4>,16> stride{};
            for(int m=0;m<lim;m++){
                sizes[m]=1;
                for(int j=0;j<k;j++)if(m&(1<<j)){unions[m]=mask_or(unions[m],slots[b.owners[j]]);stride[m][j]=sizes[m];sizes[m]*=b.domain[j].size();}
            }
            using Key=std::pair<int,int>;
            std::map<Key,Set> targets;
            // Marginal GF5 feasibility of each coordinate. This ignores
            // within-owner correlations, so it is only a necessary filter.
            std::array<std::array<std::vector<std::pair<int,unsigned>>,16>,16> possible;
            for(int m=1;m<lim;m++)for(int s=0;s<lim;s++)
                if((s&m)==s&&(s&(m&-m))){
                    std::array<unsigned,84> bits{};bits.fill(1);
                    for(int j=0;j<k;j++)if(m&(1<<j)){
                        for(int h=0;h<4;h++){
                            int c=S[b.owners[j]][h];unsigned choices=0,next=0;
                            for(int p:b.domain[j]){
                                int x=P[p][h];
                                choices|=1u<<((s&(1<<j))?x:(5-x)%5);
                            }
                            for(int a=0;a<5;a++)if(bits[c]&(1u<<a))
                                for(int v=0;v<5;v++)if(choices&(1u<<v))next|=1u<<((a+v)%5);
                            bits[c]=next;
                        }
                    }
                    for(int c=0;c<d;c++)if((unions[m][c/16]>>(4*(c%16)))&15u){
                        work.tick();possible[m][s].push_back({c,bits[c]});
                    }
                }
            // Each active signed set determines fixed subset sizes.
            // Global reversal: least active variable positive for old events;
            // anchor positive for anchor-containing events.
            for(int m=0;m<lim&&!constant;m++)for(int anc=0;anc<=1&&!constant;anc++){
                if((!anc&&!m)||(anc&&target.empty()))continue;
                int arity=pc(m);
                std::map<Key,std::vector<int>> cases;
                for(int s=0;s<lim;s++)if((s&m)==s&&(anc||(s&(m&-m)))){
                    for(int t:{2,3}){
                        int a=t-pc(s)-anc,z=t-(arity-pc(s));
                        if(a>=0&&z>=0&&a<=3&&z<=3)cases[{a,z}].push_back(s);
                    }
                }
                K outside=gf.outside(anc?mask_or(unions[m],slots[n]):unions[m]);
                K outside_block=gf.outside(unions[m]);
                std::unordered_map<K,std::vector<K>,Hash> anchors;
                if(anc)for(int p:target){work.tick();anchors[project(V[n][p],outside_block)].push_back(V[n][p]);}
                for(const auto& item:cases){
                    int a=item.first.first,z=item.first.second;
                    bool reverse=sums[a].size()>sums[z].size();
                    const auto&L=sums[reverse?z:a];const auto&R=sums[reverse?a:z];
                    Groups index;
                    for(const auto&x:L){work.tick();++out.projection;index[project(x,outside)].push_back(&x);}
                    Set differences;
                    for(const auto&y:R){
                        work.tick();++out.projection;
                        auto it=index.find(project(y,outside));if(it==index.end())continue;
                        for(const K*x:it->second){
                            join.tick();work.tick();++out.joins;
                            K diff=reverse?gf.sub(*x,y):gf.sub(y,*x);
                            if(differences.find(diff)==differences.end()){
                                if(differences.size()>=key_cap)throw Limit{};
                                differences.insert(diff);out.peak=std::max(out.peak,U(differences.size()));
                            }
                        }
                    }
                    for(const K& need:differences){
                        // Count each deduplicated difference visit as work.
                        work.tick();
                        auto insert=[&](int s,K x){
                            work.tick();
                            if(!m){constant=true;return;}
                            // Canonicalize signed equation on active owners,
                            // independent of original fixed/anchor sign.
                            if(!(s&(m&-m))){s^=m;x=gf.neg(x);}
                            for(auto [c,bits]:possible[m][s]){
                                unsigned v=(x[c/16]>>(4*(c%16)))&15u;
                                if(v>=5||!(bits&(1u<<v))){++out.rejected;return;}
                            }
                            auto& group=targets[{m,s}];
                            if(group.find(x)==group.end()){
                                if(out.targets>=key_cap)throw Limit{};
                                group.insert(x);++out.targets;
                            }
                        };
                        if(!anc){for(int s:item.second)insert(s,need);}
                        else{
                            auto it=anchors.find(project(need,outside_block));
                            if(it!=anchors.end())for(const auto& x:it->second)for(int s:item.second)insert(s,gf.sub(need,x));
                        }
                        if(constant)break;
                    }
                    if(constant)break;
                }
            }
            if(constant){out.forbidden[0]=1;out.work=work.used-before;results.push_back(out);continue;}
            std::array<std::vector<unsigned char>,16> bad;
            for(int m=1;m<lim;m++){work.tick(sizes[m]);bad[m].resize(sizes[m]);}
            for(const auto& item:targets){
                int m=item.first.first,s=item.first.second;
                std::vector<int> active;for(int j=0;j<k;j++)if(m&(1<<j))active.push_back(j);
                // Smaller half iterated, other half indexed by full GF5 sum.
                int cut=int(active.size()/2);
                auto half=[&](int a,int z){
                    std::vector<Half> H{{K{},0}};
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
                std::unordered_map<K,std::vector<U>,Hash> index;
                for(auto h:R){work.tick();index[h.value].push_back(h.index);}
                for(const K& t:item.second)for(auto h:L){
                    work.tick();++out.probes;auto it=index.find(gf.sub(t,h.value));if(it==index.end())continue;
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
            out.found=dfs(dfs,0);out.work=work.used-before;results.push_back(out);
            if(out.found)break;
        }
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    std::cout<<"COMPLETE "<<join.used<<' '<<work.used<<' '<<search.used<<' '<<results.size()<<'\n';
    for(auto&q:results){
        std::cout<<q.block<<' '<<q.found<<' '<<q.fixed<<' '<<q.projection<<' '<<q.joins<<' '<<q.targets<<' '<<q.probes<<' '<<q.matched<<' '<<q.nodes<<' '<<q.work<<' '<<q.peak<<' '<<q.rejected;
        for(U x:q.forbidden)std::cout<<' '<<x;
        for(int v:q.values)std::cout<<' '<<v;
        std::cout<<'\n';
    }
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
