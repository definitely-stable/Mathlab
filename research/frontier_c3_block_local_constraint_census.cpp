// Exact localized old + anchor constraints, canonical least-block-owner roots.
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
using M=__uint128_t;
using Row=std::array<int,4>;
struct Limit{};
struct Budget{U cap,used=0;void tick(U n=1){if(n>cap-used)throw Limit{};used+=n;}};
static U arg(const char*x){std::string s=x;if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("cap");return std::stoull(s);}
static int pc(M x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
static int first(M x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}
struct Key{
    std::array<U,8> a{};
    bool operator==(const Key&b)const{return a==b.a;}
    explicit operator bool()const{for(U x:a)if(x)return true;return false;}
    void put(int c,int v){a[c/16]|=U(v)<<(4*(c%16));}
};
static Key operator&(const Key&a,const Key&b){Key z;for(int j=0;j<8;j++)z.a[j]=a.a[j]&b.a[j];return z;}
static Key operator^(const Key&a,const Key&b){Key z;for(int j=0;j<8;j++)z.a[j]=a.a[j]^b.a[j];return z;}
static Key& operator|=(Key&a,const Key&b){for(int j=0;j<8;j++)a.a[j]|=b.a[j];return a;}
struct Hash{std::size_t operator()(const Key&k)const{U h=0x9e3779b97f4a7c15ull;for(U x:k.a)h^=x+0x9e3779b97f4a7c15ull+(h<<6)+(h>>2);return h;}};
struct GF{
    Key full,three,five,high;int words;
    explicit GF(int d):words((d+15)/16){for(int c=0;c<d;c++){full.put(c,15);three.put(c,3);five.put(c,5);high.put(c,8);}}
    Key add(const Key&a,const Key&b)const{Key z;for(int j=0;j<words;j++){U x=a.a[j]+b.a[j];z.a[j]=x-5*((((x+three.a[j])&high.a[j])>>3));}return z;}
    Key neg(const Key&a)const{Key z;for(int j=0;j<words;j++)z.a[j]=five.a[j]-a.a[j];return add(z,Key{});}
    Key sub(const Key&a,const Key&b)const{return add(a,neg(b));}
};
struct Block{std::vector<int> owners;std::vector<std::vector<int>> domain;};
struct Result{U scanned=0,targets=0,joins=0,matched=0,nodes=0;std::array<U,16> forbidden{};std::vector<int> values;bool found=false;};
struct Half{Key value;U index;};
int main(int argc,char**argv){try{
    if(argc!=5)throw std::runtime_error("census, event, compilation, search caps required");
    Budget enumeration{arg(argv[1])},work{arg(argv[3])},search{arg(argv[4])};
    U event_cap=arg(argv[2]);
    int N,d,split,k,nt;
    if(!(std::cin>>N>>d>>split>>k>>nt)||N<1||N>769||d<4||d>128||split<2||d-split<2||k<0||k>4||nt<0||nt>51)throw std::runtime_error("bounded instance");
    int n=N-1,lim=1<<k;GF gf(d);
    std::vector<Row>S(N);std::vector<M> sm(N);std::vector<Key> slots(N);std::set<Row> unique;
    std::vector<std::vector<int>> posting(d);
    for(int i=0;i<N;i++){
        auto&s=S[i];for(int&c:s)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coord");
        if(s[0]>=split||s[1]>=split||s[2]<split||s[3]<split)throw std::runtime_error("type");
        auto a=s;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!unique.insert(a).second)throw std::runtime_error("distinct");
        for(int c:s){sm[i]|=M(1)<<c;slots[i].put(c,15);if(i<n)posting[c].push_back(i);}
    }
    std::vector<Row>P;
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int e=1;e<5;e++)if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<std::array<Key,51>> V(N),negV(N);
    for(int i=0;i<N;i++)for(int p=0;p<51;p++){
        Key z;for(int j=0;j<4;j++)z.put(S[i][j],P[p][j]);V[i][p]=z;negV[i][p]=gf.neg(z);
    }
    std::vector<int>I(n);for(int&v:I)if(!(std::cin>>v)||v<0||v>=51)throw std::runtime_error("baseline");
    Block b;std::vector<int> position(N,-1);
    for(int j=0;j<k;j++){
        int i,m;if(!(std::cin>>i>>m)||i<0||i>=n||m<1||m>50||(!b.owners.empty()&&i<=b.owners.back()))throw std::runtime_error("block domain");
        b.owners.push_back(i);position[i]=j;std::vector<int>D;
        for(int t=0;t<m;t++){int v;if(!(std::cin>>v)||v<0||v>=51||v==I[i]||(!D.empty()&&v<=D.back()))throw std::runtime_error("replacement");D.push_back(v);}
        b.domain.push_back(std::move(D));
    }
    std::vector<int>T;
    for(int j=0;j<nt;j++){int p;if(!(std::cin>>p)||p<0||p>=51||(!T.empty()&&p<=T.back()))throw std::runtime_error("target");T.push_back(p);}
    std::string extra;if(std::cin>>extra)throw std::runtime_error("trailing input");
    Result out;U nodes=0,scans=0,old4=0,old6=0,anchor4=0,anchor6=0,affected4=0,affected6=0,old_signs=0,anchor_signs=0;
    std::vector<std::array<U,2>> root_counts(k);
    std::array<Key,16> unions{};std::array<U,16> sizes{};
    std::array<std::array<U,4>,16> stride{};
    for(int m=0;m<lim;m++){sizes[m]=1;for(int j=0;j<k;j++)if(m&(1<<j)){unions[m]|=slots[b.owners[j]];stride[m][j]=sizes[m];sizes[m]*=b.domain[j].size();}}
    using Group=std::pair<int,int>;
    std::map<Group,std::unordered_set<Key,Hash>> targets;
    std::array<std::array<std::unordered_map<Key,std::vector<Key>,Hash>,16>,2> anchor;
    for(int m=0;m<lim;m++)for(int p:T){
        Key outside=gf.full^unions[m];
        anchor[0][m][V[n][p]&outside].push_back(V[n][p]);
        anchor[1][m][negV[n][p]&outside].push_back(negV[n][p]);
    }
    bool constant=false;
    try{
        auto emit=[&](std::vector<int> ids,bool is_anchor,int root){
            std::sort(ids.begin(),ids.end());int m=int(ids.size()),active=0;
            for(int i:ids)if(position[i]>=0)active|=1<<position[i];
            if(is_anchor){(m==4?anchor4:anchor6)++;if(active)(m==4?affected4:affected6)++;}
            else{if(!active||position[root]<0||b.owners[__builtin_ctz(unsigned(active))]!=root)throw std::runtime_error("canonical root");(m==4?old4:old6)++;++root_counts[position[root]][(m-4)/2];}
            for(unsigned s=1;s<(1u<<m);s+=2)if(__builtin_popcount(s)==m/2){
                if(old_signs+anchor_signs>=event_cap)throw Limit{};
                (is_anchor?anchor_signs:old_signs)++;work.tick();++out.scanned;
                Key fixed;int signed_active=0,anchor_sign=0;
                for(int j=0;j<m;j++){
                    int i=ids[j];bool pos=s&(1u<<j);
                    if(i==n){anchor_sign=pos?0:1;continue;}
                    if(position[i]>=0){if(pos)signed_active|=1<<position[i];}
                    else fixed=gf.add(fixed,pos?V[i][I[i]]:negV[i][I[i]]);
                }
                Key outside=gf.full^unions[active],need=gf.neg(fixed);
                auto insert=[&](const Key&x){work.tick();if(!active){constant=true;return;}if(targets[{active,signed_active}].insert(x).second)++out.targets;};
                if(!is_anchor){if(!(need&outside))insert(need);}
                else{
                    auto it=anchor[anchor_sign][active].find(need&outside);
                    if(it!=anchor[anchor_sign][active].end())for(const auto&z:it->second)insert(gf.sub(need,z));
                }
            }
        };
        // One anchored closure census per block owner, excluding earlier
        // block owners; one additional census at actual new anchor.
        for(int ri=0;ri<=k;ri++){
            bool is_anchor=ri==k;int root=is_anchor?n:b.owners[ri];
            for(int m:{4,6}){
                if(n+(is_anchor?1:0)<m)continue;
                std::vector<unsigned char> state(n);
                if(!is_anchor){for(int j=0;j<ri;j++)state[b.owners[j]]=2;state[root]=1;}
                std::vector<int> chosen{root};M pm=(M(1)<<split)-1;
                auto dfs=[&](auto&&self,M uni,M repeat)->void{
                    enumeration.tick();++nodes;
                    int remain=m-int(chosen.size());M singles=uni^repeat;
                    if(pc(uni&pm)>m||pc(uni&~pm)>m||pc(singles&pm)>2*remain||pc(singles&~pm)>2*remain)return;
                    if(!remain){if(singles)throw std::runtime_error("unclosed leaf");emit(chosen,is_anchor,root);return;}
                    std::vector<int> candidates;
                    if(singles){
                        bool initial=true;
                        for(M x=singles;x;x&=x-1){
                            std::vector<int> tmp;
                            for(int i:posting[first(x)]){enumeration.tick();++scans;if(!state[i])tmp.push_back(i);}
                            if(initial||tmp.size()<candidates.size()){candidates=std::move(tmp);initial=false;}
                            if(candidates.empty())break;
                        }
                    }else{
                        std::vector<unsigned char> mark(n);
                        for(M x=uni;x;x&=x-1)for(int i:posting[first(x)]){enumeration.tick();++scans;if(!state[i]&&!mark[i]){mark[i]=1;candidates.push_back(i);}}
                        std::sort(candidates.begin(),candidates.end());
                    }
                    for(int i:candidates){
                        if(state[i])throw std::runtime_error("branch state");
                        state[i]=1;chosen.push_back(i);self(self,uni|sm[i],repeat|(uni&sm[i]));chosen.pop_back();state[i]=2;
                    }
                    for(int i:candidates)state[i]=0;
                };
                dfs(dfs,sm[root],0);
                if(chosen.size()!=1)throw std::runtime_error("rollback");
            }
        }
        if(!constant){
            std::array<std::vector<unsigned char>,16> bad;
            for(int m=1;m<lim;m++)bad[m].resize(sizes[m]);
            for(const auto& item:targets){
                int m=item.first.first,s=item.first.second;
                std::vector<int> active;for(int j=0;j<k;j++)if(m&(1<<j))active.push_back(j);
                // Smaller half iterated, other half indexed by full GF5 sum.
                int cut=int(active.size()/2);
                auto half=[&](int a,int z){
                    std::vector<Half> H{{Key{},0}};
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
                std::unordered_map<Key,std::vector<U>,Hash> index;
                for(auto h:R)index[h.value].push_back(h.index);
                for(const Key& t:item.second)for(auto h:L){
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

            out.found=dfs(dfs,0);
        }else out.forbidden[0]=1;
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    std::cout<<"COMPLETE "<<nodes<<' '<<scans<<' '<<old4<<' '<<old6<<' '<<anchor4<<' '<<anchor6<<' '<<affected4<<' '<<affected6<<' '<<old_signs<<' '<<anchor_signs<<' '<<work.used<<' '<<search.used<<' '<<out.found<<' '<<out.targets<<' '<<out.joins<<' '<<out.matched<<'\n';
    for(U x:out.forbidden)std::cout<<x<<' ';std::cout<<'\n';
    for(int v:out.values)std::cout<<v<<' ';std::cout<<'\n';
    for(auto c:root_counts)std::cout<<c[0]<<' '<<c[1]<<'\n';
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
