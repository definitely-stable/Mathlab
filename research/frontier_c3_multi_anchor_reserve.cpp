// Two-anchor exact disjoint trade counts via fixed-sum projection joins.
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
struct Rec{K v;std::array<int,3> ids;};
int main(int argc,char**argv){try{
    if(argc!=4)throw std::runtime_error("sum, work, join caps required");
    U sum_cap=arg(argv[1]);Budget work{arg(argv[2])},joins{arg(argv[3])};
    int N,d,split;
    if(!(std::cin>>N>>d>>split)||N<2||N>162||d<4||d>84||split<2||d-split<2)
        throw std::runtime_error("bounded instance");
    int n=N-2;GF gf(d);std::vector<Row>S(N);std::vector<K> slots(N);std::set<Row> seen;
    for(int i=0;i<N;i++){
        auto&s=S[i];for(int&c:s)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        if(s[0]>=split||s[1]>=split||s[2]<split||s[3]<split)throw std::runtime_error("type");
        auto a=s;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)throw std::runtime_error("distinct supports");
        for(int c:s)slots[i][c/16]|=15ull<<(4*(c%16));
    }
    std::vector<Row>P;
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int e=1;e<5;e++)
        if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    auto vec=[&](int i,int p){K z{};for(int j=0;j<4;j++)z[S[i][j]/16]|=U(P[p][j])<<(4*(S[i][j]%16));return z;};
    std::vector<K> V(n);for(int i=0;i<n;i++){int p;if(!(std::cin>>p)||p<0||p>=51)throw std::runtime_error("index");V[i]=vec(i,p);}
    std::string extra;if(std::cin>>extra)throw std::runtime_error("trailing input");
    try{
        U h=n,total=1+h+(h>=2?h*(h-1)/2:0)+(h>=3?h*(h-1)*(h-2)/6:0);
        if(total>sum_cap)throw Limit{};
        work.tick(total);
        std::array<std::vector<Rec>,4> F;
        F[0].push_back({K{}, {-1,-1,-1}});
        for(int i=0;i<n;i++){
            F[1].push_back({V[i],{i,-1,-1}});
            for(int j=i+1;j<n;j++){
                K v=gf.add(V[i],V[j]);F[2].push_back({v,{i,j,-1}});
                for(int l=j+1;l<n;l++)F[3].push_back({gf.add(v,V[l]),{i,j,l}});
            }
        }
        // Public wrapper independently verifies B; reject invalid raw inputs too.
        for(int k=1;k<=3;k++){
            std::sort(F[k].begin(),F[k].end(),[](const Rec&a,const Rec&b){return a.v<b.v;});
            if(std::adjacent_find(F[k].begin(),F[k].end(),[](const Rec&a,const Rec&b){return a.v==b.v;})!=F[k].end())
                throw std::runtime_error("uncertified fixed complement");
        }
        std::array<std::vector<U>,8> rows;U projections=0,disjoint=0,matched=0;
        for(int kind=0;kind<4;kind++){
            K outside=gf.outside(kind<2?slots[n+kind]:mask_or(slots[n],slots[n+1]));
            std::unordered_map<K,std::vector<int>,Hash> keys;
            int width=kind<2?51:2601;
            for(int p=0;p<51;p++){
                if(kind<2){work.tick();keys[vec(n+kind,p)].push_back(p);}
                else for(int q=0;q<51;q++){
                    work.tick();keys[kind==2?gf.add(vec(n,p),vec(n+1,q)):gf.sub(vec(n,p),vec(n+1,q))].push_back(51*p+q);
                }
            }
            for(int t=2;t<=3;t++){
                auto&row=rows[2*kind+t-2];row.resize(width);
                int a=t-(kind==2?2:1),b=t-(kind==3?1:0);
                bool rev=F[a].size()>F[b].size();
                const auto&L=F[rev?b:a];const auto&R=F[rev?a:b];
                std::unordered_map<K,std::vector<const Rec*>,Hash> index;
                for(const auto&x:L){work.tick();++projections;index[project(x.v,outside)].push_back(&x);}
                for(const auto&y:R){
                    work.tick();++projections;auto it=index.find(project(y.v,outside));if(it==index.end())continue;
                    for(const Rec*x:it->second){
                        joins.tick();work.tick();bool ok=true;
                        for(int i:x->ids)if(i>=0)for(int j:y.ids)if(i==j)ok=false;
                        if(!ok)continue;
                        ++disjoint;
                        auto h=keys.find(rev?gf.sub(x->v,y.v):gf.sub(y.v,x->v));
                        if(h==keys.end())continue;
                        for(int z:h->second){work.tick();++matched;++row[z];}
                    }
                }
            }
        }
        std::cout<<"COMPLETE "<<total<<' '<<work.used<<' '<<joins.used<<' '<<projections<<' '<<disjoint<<' '<<matched<<'\n';
        for(const auto&row:rows){for(U v:row)std::cout<<v<<' ';std::cout<<'\n';}
    }catch(const Limit&){std::cout<<"UNKNOWN\n";}
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
