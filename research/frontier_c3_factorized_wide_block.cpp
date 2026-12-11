// Exact wide-block sparse relations; private-coordinate filtering and component search.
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
struct Result{U scanned=0,targets=0,joins=0,matched=0,nodes=0;std::array<U,256> forbidden{};std::vector<int> values,components;bool found=false;U private_probes=0,private_rejects=0,half_rows=0,relation_checks=0,forward_prunes=0,tuples=0,peak_half=0;};
struct Half{Key value;U index;};
int main(int argc,char**argv){try{
    if(argc!=7)throw std::runtime_error("census, event, compilation, search, target, tuple caps required");
    Budget enumeration{arg(argv[1])},work{arg(argv[3])},search{arg(argv[4])};
    U event_cap=arg(argv[2]),target_cap=arg(argv[5]),tuple_cap=arg(argv[6]);
    int N,d,split,k,nt;
    if(!(std::cin>>N>>d>>split>>k>>nt)||N<1||N>769||d<4||d>128||split<2||d-split<2||k<0||k>8||nt<0||nt>51)throw std::runtime_error("bounded instance");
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
    std::array<Key,256> unions{};std::array<U,256> sizes{};
    std::array<std::array<U,8>,256> stride{};
    for(int m=0;m<lim;m++){sizes[m]=1;for(int j=0;j<k;j++)if(m&(1<<j)){unions[m]|=slots[b.owners[j]];stride[m][j]=sizes[m];sizes[m]*=b.domain[j].size();}}
    using Group=std::pair<int,int>;
    std::map<Group,std::unordered_set<Key,Hash>> targets;
    std::array<std::array<std::unordered_map<Key,std::vector<Key>,Hash>,256>,2> anchor;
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
                auto insert=[&](Key x){
                    work.tick();if(!active){constant=true;return;}
                    if(pc(M(active))>(is_anchor?5:6))throw std::runtime_error("active arity");
                    int s=signed_active;
                    if(!(s&(active&-active))){s^=active;x=gf.neg(x);}
                    auto& group=targets[{active,s}];
                    if(group.find(x)==group.end()){
                        if(out.targets>=target_cap)throw Limit{};
                        group.insert(x);++out.targets;
                    }
                };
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
            // Sparse mixed-radix relation per active owner mask. No 50^k arrays.
            std::array<std::unordered_set<U>,256> bad;
            for(const auto& item:targets){
                int m=item.first.first,s=item.first.second;
                std::vector<int> active;for(int j=0;j<k;j++)if(m&(1<<j))active.push_back(j);
                // Each coordinate private to one active variable fixes its
                // signed digit. Build exact domain posting keys once per group.
                std::array<Key,8> private_mask{};
                std::array<std::unordered_map<Key,std::vector<int>,Hash>,8> posting;
                for(int j:active){
                    private_mask[j]=slots[b.owners[j]]&(gf.full^unions[m^(1<<j)]);
                    int i=b.owners[j];
                    for(int p=0;p<int(b.domain[j].size());p++){
                        work.tick();int v=b.domain[j][p];
                        Key x=(s&(1<<j))?V[i][v]:negV[i][v];
                        posting[j][x&private_mask[j]].push_back(p);
                    }
                }
                for(const Key& target:item.second){
                    std::array<const std::vector<int>*,8> domains{};
                    bool ok=true;
                    for(int j:active){
                        work.tick();++out.private_probes;
                        auto it=posting[j].find(target&private_mask[j]);
                        if(it==posting[j].end()){ok=false;break;}
                        domains[j]=&it->second;
                    }
                    if(!ok){++out.private_rejects;continue;}
                    // Exact minimum maximum half product, tie minimum sum
                    // then mask. Both halves limited to at most three owners.
                    int cut=-1;U best=~U(0),best_sum=~U(0);
                    for(int x=m;;x=(x-1)&m){
                        work.tick();
                        if((x&(m&-m))&&pc(M(x))<=3&&pc(M(m^x))<=3){
                            U l=1,r=1;for(int j:active)(x&(1<<j)?l:r)*=domains[j]->size();
                            U v=std::max(l,r),z=l+r;
                            if(v<best||(v==best&&(z<best_sum||(z==best_sum&&x<cut)))){best=v;best_sum=z;cut=x;}
                        }
                        if(!x)break;
                    }
                    if(cut<0||best>125000)throw std::runtime_error("half envelope");
                    out.peak_half=std::max(out.peak_half,best);
                    auto half=[&](int mask){
                        std::vector<Half> H{{Key{},0}};
                        for(int j:active)if(mask&(1<<j)){
                            int i=b.owners[j];std::vector<Half> next;
                            for(auto h:H)for(int p:*domains[j]){
                                work.tick();++out.half_rows;int v=b.domain[j][p];
                                next.push_back({gf.add(h.value,(s&(1<<j))?V[i][v]:negV[i][v]),h.index+U(p)*stride[m][j]});
                            }
                            H=std::move(next);
                        }
                        return H;
                    };
                    auto L=half(cut),R=half(m^cut);
                    if(L.size()>R.size())std::swap(L,R);
                    std::unordered_map<Key,std::vector<U>,Hash> index;
                    for(auto h:R){work.tick();index[h.value].push_back(h.index);}
                    for(auto h:L){
                        work.tick();++out.joins;auto it=index.find(gf.sub(target,h.value));if(it==index.end())continue;
                        for(U j:it->second){
                            work.tick();++out.matched;U pos=h.index+j;
                            if(pos>=sizes[m])throw std::runtime_error("tuple index");
                            if(bad[m].find(pos)==bad[m].end()){
                                if(out.tuples>=tuple_cap)throw Limit{};
                                bad[m].insert(pos);++out.forbidden[m];++out.tuples;
                            }
                        }
                    }
                }
            }
            // Components of actual nonempty relation scopes, NOT baseline
            // witness graph. No constraint can cross the resulting partition.
            std::array<std::vector<int>,8> incident;
            for(int m=1;m<lim;m++)if(!bad[m].empty())
                for(int j=0;j<k;j++)if(m&(1<<j))incident[j].push_back(m);
            int remaining=lim-1;
            while(remaining){
                int C=remaining&-remaining;
                for(;;){
                    int next=C;
                    for(int j=0;j<k;j++)if(C&(1<<j))for(int m:incident[j]){work.tick();next|=m;}
                    if(next==C)break;C=next;
                }
                if(C&~remaining)throw std::runtime_error("component partition");
                out.components.push_back(C);remaining^=C;
            }
            std::array<int,8> chosen{};chosen.fill(-1);
            // Exact forward checking: a scope is checked when all other
            // variables assigned. Empty residual domain proves no extension.
            auto candidates=[&](int j,int assigned){
                std::vector<int> A;
                for(int p=0;p<int(b.domain[j].size());p++){
                    search.tick();bool ok=true;
                    for(int m:incident[j])if((m&~assigned)==(1<<j)){
                        search.tick();++out.relation_checks;
                        U x=U(p)*stride[m][j];
                        for(int t=0;t<k;t++)if(t!=j&&(m&(1<<t))){
                            if(chosen[t]<0)throw std::runtime_error("partial index");
                            x+=U(chosen[t])*stride[m][t];
                        }
                        if(bad[m].count(x)){ok=false;break;}
                    }
                    if(ok)A.push_back(p);
                }
                return A;
            };
            auto dfs=[&](auto&&self,int C,int assigned)->bool{
                search.tick();++out.nodes;
                if((C&~assigned)==0)return true;
                int j=__builtin_ctz(unsigned(C&~assigned));
                auto A=candidates(j,assigned);
                for(int p:A){
                    search.tick();chosen[j]=p;int next=assigned|(1<<j);bool ok=true;
                    for(int h=0;h<k;h++)if((C&~next)&(1<<h)){
                        if(candidates(h,next).empty()){++out.forward_prunes;ok=false;break;}
                    }
                    if(ok&&self(self,C,next))return true;
                    chosen[j]=-1;
                }
                return false;
            };
            out.found=true;
            for(int C:out.components)if(!dfs(dfs,C,0)){out.found=false;break;}
            if(out.found)for(int j=0;j<k;j++){
                if(chosen[j]<0)throw std::runtime_error("missing solution");
                out.values.push_back(b.domain[j][chosen[j]]);
            }
        }else out.forbidden[0]=1;
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    std::cout<<"COMPLETE "<<nodes<<' '<<scans<<' '<<old4<<' '<<old6<<' '<<anchor4<<' '<<anchor6<<' '<<affected4<<' '<<affected6<<' '<<old_signs<<' '<<anchor_signs<<' '<<work.used<<' '<<search.used<<' '<<out.found<<' '<<out.targets<<' '<<out.joins<<' '<<out.matched<<' '<<out.private_probes<<' '<<out.private_rejects<<' '<<out.half_rows<<' '<<out.relation_checks<<' '<<out.forward_prunes<<' '<<out.tuples<<' '<<out.peak_half<<' '<<out.nodes<<'\n';
    for(U x:out.forbidden)std::cout<<x<<' ';std::cout<<'\n';
    for(int v:out.values)std::cout<<v<<' ';std::cout<<'\n';
    for(auto c:root_counts)std::cout<<c[0]<<' '<<c[1]<<'\n';
    for(int C:out.components)std::cout<<C<<' ';std::cout<<'\n';
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
