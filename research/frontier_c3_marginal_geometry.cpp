// Typed projected target join; exact marginal census without streaming all triples.
// Derived from #890 marginal emitter, with canonical eligible pivot.
// GCC C++17; old prefix through order three must be separately certified.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using W=std::uint64_t;
using Row=std::array<int,4>;
constexpr int B=26,L=5;
struct Key {
    std::array<W,L> w{};
    bool operator==(const Key& o)const{return w==o.w;}
};
static W mix(W x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
struct Hash{std::size_t operator()(const Key& k)const{
    W h=0x9e3779b97f4a7c15ULL;
    for(W x:k.w)h=mix(h^x);
    return h;
}};
struct Term{int block;W power;int value;};
struct Column{
    std::vector<Term> outside;
    Row inside{};
    Key key;
};
struct Pair{Key key;int code,i,j;};
static Key add(Key x,const Column& c,bool subtract=false){
    for(auto t:c.outside){
        W a=(x.w[t.block]/t.power)%5, b=(a+(subtract?5-t.value:t.value))%5;
        if(b>=a)x.w[t.block]+=(b-a)*t.power;
        else x.w[t.block]-=(a-b)*t.power;
    }
    return x;
}
static Row decode(int x){Row a{};for(int& v:a){v=x%5;x/=5;}return a;}
static int encode(const Row& a){int p=1,z=0;for(int v:a){z+=p*v;p*=5;}return z;}
static int inside_add(int x,const Row& b){
    auto a=decode(x);for(int i=0;i<4;i++)a[i]=(a[i]+b[i])%5;return encode(a);
}
static int difference(int x,int y){
    auto a=decode(x),b=decode(y);for(int i=0;i<4;i++)a[i]=(a[i]+5-b[i])%5;return encode(a);
}
static int checksum(int x){auto a=decode(x);int s=0;for(int v:a)s+=v;return s%5;}
static W c2(W n){return n<2?0:n*(n-1)/2;}
static W c3(W n){return n<3?0:n*(n-1)*(n-2)/6;}
static W budget_arg(const char* x){
    std::string a=x;if(a.empty()||a.find_first_not_of("0123456789")!=std::string::npos)
        throw std::runtime_error("unsigned integer budget required");
    return std::stoull(a);
}
int main(int argc,char** argv){try{
    if(argc!=4)throw std::runtime_error("pair, work and matched-row budgets required");
    W pair_cap=budget_arg(argv[1]),work_cap=budget_arg(argv[2]),join_cap=budget_arg(argv[3]);
    int N,d,split;
    if(!(std::cin>>N>>d>>split)||N<1||N>1025||d<4||d>128||split<2||d-split<2)
        throw std::runtime_error("bounded instance required");
    int n=N-1;
    std::vector<Row>S(N),P;
    std::set<Row> seen;
    for(auto& row:S){
        for(int& c:row)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        if(row[0]>=split||row[1]>=split||row[2]<split||row[3]<split)throw std::runtime_error("typed support order");
        auto a=row;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!seen.insert(a).second)
            throw std::runtime_error("distinct supports");
    }
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int e=1;e<5;e++)
        if((a+b+c+e)%5==4)P.push_back({a,b,c,e});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::array<W,B> power{};power[0]=1;for(int i=1;i<B;i++)power[i]=5*power[i-1];
    std::vector<int> slot(d,-1);
    for(int j=0;j<4;j++)slot[S.back()[j]]=j;
    std::vector<Column>C(n);
    for(int i=0;i<n;i++){
        int j;if(!(std::cin>>j)||j<0||j>=51)throw std::runtime_error("pattern");
        for(int k=0;k<4;k++){
            int c=S[i][k],v=P[j][k];
            if(slot[c]>=0)C[i].inside[slot[c]]=v;
            else C[i].outside.push_back({c/B,power[c%B],v});
        }
        C[i].key=add({},C[i]);
    }
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected input");
    if(c2(n)>pair_cap){std::cout<<"UNKNOWN\n";return 0;}
    std::vector<Pair> pairs;pairs.reserve(c2(n));
    std::unordered_map<Key,std::vector<int>,Hash> groups;groups.reserve(c2(n));
    int max_fibre=0;
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
        Key k=add(C[i].key,C[j]);int code=inside_add(encode(C[i].inside),C[j].inside);
        auto& f=groups[k];
        for(int at:f)if(pairs[at].code==code)throw std::runtime_error("nonunique prefix pair");
        f.push_back(int(pairs.size()));max_fibre=std::max(max_fibre,int(f.size()));
        if(max_fibre>125)throw std::runtime_error("checksum fibre");
        pairs.push_back({k,code,i,j});
    }
    std::vector<std::vector<int>> posting(d),double_post(d*d);
    W D=0,K=0;
    for(int i=0;i<n;i++){
        for(int c:S[i]){
            posting[c].push_back(i);D=std::max(D,W(posting[c].size()));
        }
        for(int t=0;t<2;t++){
            int u=S[i][2*t],v=S[i][2*t+1];if(u>v)std::swap(u,v);
            auto& f=double_post[u*d+v];f.push_back(i);K=std::max(K,W(f.size()));
        }
    }
    std::unordered_map<Key,std::vector<int>,Hash> singles,thirds;
    W hits=0,visits=0,lookups=0,join_rows=0,high=0,low=0,zero=0;
    struct Limit{};
    auto charge=[&](W& counter){
        if(visits+join_rows>=work_cap)throw Limit{};
        ++counter;
    };
    try{
        for(int i=0;i<n;i++){
            if(groups.find(C[i].key)==groups.end())continue;
            if(hits>=join_cap)throw Limit{};
            ++hits;singles[C[i].key].push_back(encode(C[i].inside));
        }
        // Every target is a DISTINCT pair projection. Get its nonzero slots
        // from one representative pair, not by scanning the ambient alphabet.
        std::vector<int> mark(n,0);int epoch=0;
        for(const auto& item:groups){
            const Key& target=item.first;
            const auto& p=pairs[item.second.front()];
            std::vector<int> req[2];
            for(int i:{p.i,p.j})for(int c:S[i])
                if((target.w[c/B]/power[c%B])%5)req[c>=split].push_back(c);
            for(auto& v:req){std::sort(v.begin(),v.end());v.erase(std::unique(v.begin(),v.end()),v.end());
                if(v.size()>4)throw std::runtime_error("typed target weight");}
            ++epoch;
            std::vector<int> candidates;
            auto append=[&](int i){
                charge(visits);
                if(mark[i]!=epoch){mark[i]=epoch;candidates.push_back(i);}
            };
            if(req[0].size()==4||req[1].size()==4){
                ++high;const auto& v=req[req[0].size()==4?0:1];
                for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)
                    for(int e:double_post[v[i]*d+v[j]])append(e);
            }else if(!req[0].empty()||!req[1].empty()){
                ++low;const std::vector<int>* best=nullptr;
                for(const auto& v:req)for(int c:v)
                    if(!best||posting[c].size()<best->size())best=&posting[c];
                for(int e:*best)append(e);
            }else{
                ++zero;
                if(zero!=1)throw std::runtime_error("duplicate zero projection");
                for(int e=0;e<n;e++)append(e);
            }
            // Canonical least ELIGIBLE pivot. Marking is complete before joins.
            for(int e:candidates){
                ++lookups;
                auto it=groups.find(add(target,C[e],true));
                if(it==groups.end())continue;
                for(int at:it->second){
                    charge(join_rows);
                    const auto& q=pairs[at];
                    if(q.i==e||q.j==e)continue;
                    if((q.i<e&&mark[q.i]==epoch)||(q.j<e&&mark[q.j]==epoch))continue;
                    if(hits>=join_cap)throw Limit{};
                    ++hits;auto& f=thirds[target];
                    f.push_back(inside_add(q.code,C[e].inside));
                    if(f.size()>125)throw std::runtime_error("triple checksum fibre");
                }
            }
        }
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    if(high+low+zero!=groups.size()||low>3*W(n)*D||
        visits>6*K*high+D*low+W(n)*zero||lookups>visits||join_rows>125*lookups)
        throw std::runtime_error("typed work ledger");
    // Histograms for restrictions to nonempty proper subsets of four slots.
    // Equal four-slot values are impossible across different checksums.
    auto emit=[&](int order,const std::vector<int>& A,const std::vector<int>& Bv){
        if(A.empty()||Bv.empty()||A.size()>125||Bv.size()>125)
            throw std::runtime_error("fibre size");
        if(std::set<int>(A.begin(),A.end()).size()!=A.size()||
           std::set<int>(Bv.begin(),Bv.end()).size()!=Bv.size())
            throw std::runtime_error("nonunique matched fibre");
        int shift=(checksum(Bv[0])-checksum(A[0])+5)%5;
        if(shift!=4)throw std::runtime_error("cross checksum");
        for(int x:A)if(checksum(x)!=checksum(A[0]))throw std::runtime_error("left checksum");
        for(int x:Bv)if(checksum(x)!=checksum(Bv[0]))throw std::runtime_error("right checksum");
        std::array<W,4> totals{};W max1=0;
        for(int m=1;m<15;m++){
            int k=__builtin_popcount(unsigned(m)),size=1;
            for(int j=0;j<k;j++)size*=5;
            std::array<W,125> u{},v{};
            auto code=[&](int x){
                auto a=decode(x);int q=0,p=1;
                for(int j=0;j<4;j++)if(m&(1<<j)){q+=p*a[j];p*=5;}
                return q;
            };
            for(int x:A)++u[code(x)];
            for(int x:Bv)++v[code(x)];
            W z=0;for(int j=0;j<size;j++)z+=u[j]*v[j];
            totals[k]+=z;if(k==1)max1=std::max(max1,z);
        }
        std::cout<<order<<' '<<A.size()<<' '<<Bv.size()<<' '<<totals[1]<<' '
                 <<totals[2]<<' '<<totals[3]<<' '<<max1<<'\n';
    };
    std::cout<<"COMPLETE "<<n<<' '<<pairs.size()<<' '<<c3(n)<<' '
             <<groups.size()<<' '<<max_fibre<<' '<<hits<<' '
             <<singles.size()<<' '<<thirds.size()<<' '
             <<D<<' '<<K<<' '<<high<<' '<<low<<' '<<zero<<' '
             <<visits<<' '<<lookups<<' '<<join_rows<<'\n';
    for(const auto& item:singles){
        std::vector<int> Bv;for(int i:groups.at(item.first))Bv.push_back(pairs[i].code);
        emit(2,item.second,Bv);
    }
    for(const auto& item:thirds){
        std::vector<int> A;for(int i:groups.at(item.first))A.push_back(pairs[i].code);
        emit(3,A,item.second);
    }
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
