// Independent projected radix-five census of raw 2/3 hits and cancellations.
// Enumerate each OLD triple once, without storing triples or using pivot postings.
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
static Key add(Key x,const Column& c){
    for(auto t:c.outside){
        W a=(x.w[t.block]/t.power)%5, b=(a+t.value)%5;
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
    if(argc!=3)throw std::runtime_error("subset and join budgets required");
    W subset_cap=budget_arg(argv[1]),join_cap=budget_arg(argv[2]);
    int N,d;
    if(!(std::cin>>N>>d)||N<1||N>1025||d<4||d>128)
        throw std::runtime_error("bounded instance required");
    int n=N-1;
    std::vector<Row>S(N),P;
    std::set<Row> seen;
    for(auto& row:S){
        for(int& c:row)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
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
    W planned=W(n)+c2(n)+c3(n);
    if(planned>subset_cap){std::cout<<"UNKNOWN\n";return 0;}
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
    std::array<W,625> h2{},h3{},overlap{};
    W joins=0,triples=0;
    for(int i=0;i<n;i++){
        auto it=groups.find(C[i].key);if(it==groups.end())continue;
        int code=encode(C[i].inside);
        for(int at:it->second){
            if(joins>=join_cap){std::cout<<"UNKNOWN\n";return 0;}++joins;
            const auto& q=pairs[at];
            if(q.i==i||q.j==i)throw std::runtime_error("old column supported on new S");
            ++h2[difference(q.code,code)];
        }
    }
    for(const auto& p:pairs)for(int k=p.j+1;k<n;k++){
        ++triples;
        auto it=groups.find(add(p.key,C[k]));if(it==groups.end())continue;
        int code=inside_add(p.code,C[k].inside);
        for(int at:it->second){
            if(joins>=join_cap){std::cout<<"UNKNOWN\n";return 0;}++joins;
            const auto& q=pairs[at];
            int common=int(q.i==p.i||q.i==p.j||q.i==k)+int(q.j==p.i||q.j==p.j||q.j==k);
            if(common>1)throw std::runtime_error("old column supported on new S");
            int z=difference(code,q.code);
            ++h3[z];if(common)++overlap[z];
        }
    }
    if(triples!=c3(n))throw std::runtime_error("triple coverage");
    int count=0;W total=0;
    for(int z=0;z<625;z++)if(h2[z]||h3[z]||overlap[z]){
        if(checksum(z)!=4||h2[z]>4||h3[z]>c2(n)||overlap[z]>h3[z]
                ||overlap[z]!=W(std::max(0,n-3))*h2[z])
            throw std::runtime_error("prefix overlap or multiplicity ledger");
        ++count;total+=h2[z]+h3[z];
    }
    if(total!=joins)throw std::runtime_error("join coverage");
    std::cout<<"COMPLETE "<<count<<' '<<n<<' '<<pairs.size()<<' '<<triples<<' '
             <<groups.size()<<' '<<max_fibre<<' '<<joins<<'\n';
    for(int z=0;z<625;z++)if(h2[z]||h3[z])
        std::cout<<z<<' '<<h2[z]<<' '<<h3[z]<<' '<<overlap[z]<<'\n';
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
