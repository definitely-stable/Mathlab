// Range-sharded adaptation of the independent #880 exact verifier. GCC C++17.
// Linear signatures route equal sums to the same bucket; never decide equality.
// Pair-ID routing index only, one bucket of full radix-five keys at a time.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using U=__uint128_t;
using W=std::uint64_t;
using Key=std::array<U,2>;
using Row=std::array<int,4>;
using IDs=std::array<int,3>;
static W parse(const char* x){
    std::string a=x;if(a.empty()||a.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("unsigned integer");
    return std::stoull(a);
}
static unsigned coefficient(unsigned c,unsigned j){
    std::uint32_t x=(c+1)^(std::uint32_t(0x9e3779b9u)*(j+1));
    x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;
    return x%5;
}
static int add_sig(int a,int b,int h,bool minus=false){
    int z=0,p=1;
    for(int j=0;j<h;j++){int x=a%5,y=b%5;z+=p*((x+(minus?5-y:y))%5);a/=5;b/=5;p*=5;}
    return z;
}
static W c2(W n){return n*(n-1)/2;}
static W c3(W n){return n<3?0:n*(n-1)*(n-2)/6;}
static void status(const std::string& state,const std::string& reason,const std::array<W,3>& checked){
    std::cout<<"STATUS "<<state<<' '<<reason;for(W x:checked)std::cout<<' '<<x;std::cout<<'\n';
}
int main(int argc,char**argv){try{
    if(argc!=11)throw std::runtime_error("geometry assignment h bucket_cap sum_cap pair_cap plan_cap mode begin end required");
    W hv=parse(argv[3]),bucket_cap=parse(argv[4]),sum_cap=parse(argv[5]),pair_cap=parse(argv[6]),plan_cap=parse(argv[7]);
    std::string mode=argv[8];if(hv>6||mode!="verify")throw std::runtime_error("bounded signature/mode");
    int h=int(hv),B=1;for(int j=0;j<h;j++)B*=5;
    W begin=parse(argv[9]),end=parse(argv[10]);
    if(begin>=end||end>W(B))throw std::runtime_error("invalid half-open bucket interval");
    int lo=int(begin),hi=int(end);
    std::ifstream g(argv[1]),a(argv[2]);int n,d;
    if(!(g>>n>>d)||n<1||n>5265||d<4||d>84)throw std::runtime_error("bounded geometry");
    std::vector<Row>S(n),P;std::set<Row> seen;
    for(auto& row:S){for(int& c:row)if(!(g>>c)||c<0||c>=d)throw std::runtime_error("coordinate");auto z=row;std::sort(z.begin(),z.end());if(std::adjacent_find(z.begin(),z.end())!=z.end()||!seen.insert(z).second)throw std::runtime_error("distinct supports required");}
    std::string extra;if(g>>extra)throw std::runtime_error("unexpected geometry data");
    for(int i=1;i<=4;i++)for(int j=1;j<=4;j++)for(int k=1;k<=4;k++)for(int l=1;l<=4;l++)if((i+j+k+l)%5==4)P.push_back({i,j,k,l});
    if(P.size()!=51)throw std::runtime_error("palette");
    std::vector<std::vector<unsigned char>> cols(n,std::vector<unsigned char>(d));
    std::vector<int> sig(n);
    for(int i=0;i<n;i++){
        int p;if(!(a>>p)||p<0||p>=51)throw std::runtime_error("invalid full assignment");
        for(int j=0;j<4;j++)cols[i][S[i][j]]=P[p][j];
        int scale=1;
        for(int j=0;j<h;j++){unsigned v=0;for(int c:S[i])v+=coefficient(c,j)*cols[i][c];sig[i]+=scale*(v%5);scale*=5;}
    }
    if(a>>extra)throw std::runtime_error("unexpected assignment data");
    const std::array<W,3> total={W(n),c2(n),c3(n)};
    std::array<W,3> checked{};
    if(total[1]>pair_cap){status("UNKNOWN","PAIR_CAP",checked);return 0;}
    if(W(B)*n>plan_cap){status("UNKNOWN","PLAN_CAP",checked);return 0;}
    // Packed original local IDs j*n+i, i<j, strictly increasing in each group.
    // Two-pass reserve avoids a geometric growth factor in the routing payload.
    std::vector<std::array<W,3>> counts(B);
    for(int i=0;i<n;i++)++counts[sig[i]][0];
    for(int j=0;j<n;j++)for(int i=0;i<j;i++)++counts[add_sig(sig[i],sig[j],h)][1];
    std::vector<std::vector<std::uint32_t>> pairs(B);
    for(int b=0;b<B;b++)pairs[b].reserve(counts[b][1]);
    for(int j=0;j<n;j++)for(int i=0;i<j;i++)pairs[add_sig(sig[i],sig[j],h)].push_back(std::uint32_t(j*n+i));
    auto limit=[&](const std::vector<std::uint32_t>& v,int k){return std::lower_bound(v.begin(),v.end(),std::uint32_t(k*n));};
    for(int b=0;b<B;b++)for(int k=0;k<n;k++){
        const auto& v=pairs[add_sig(b,sig[k],h,true)];
        counts[b][2]+=W(limit(v,k)-v.begin());
    }
    std::array<W,3> tally{},maximum{},selected{};
    for(int b=0;b<B;b++)for(int j=0;j<3;j++){
        tally[j]+=counts[b][j];
        if(lo<=b&&b<hi){selected[j]+=counts[b][j];maximum[j]=std::max(maximum[j],counts[b][j]);}
    }
    if(tally!=total)throw std::runtime_error("routing count invariant");
    std::cout<<"SHARD_PLAN "<<n<<' '<<d<<' '<<h<<' '<<B<<' '<<lo<<' '<<hi<<'\n';
    for(int b=lo;b<hi;b++){std::cout<<b;for(W v:counts[b])std::cout<<' '<<v;std::cout<<'\n';}
    if(*std::max_element(maximum.begin(),maximum.end())>bucket_cap){status("UNKNOWN","BUCKET_CAP",checked);return 0;}
    if(selected[0]+selected[1]+selected[2]>sum_cap){status("UNKNOWN","SUM_CAP",checked);return 0;}
    std::array<U,42> power{};power[0]=1;for(int j=1;j<42;j++)power[j]=power[j-1]*5;
    std::vector<Key> singles(n);
    for(int i=0;i<n;i++)for(int c:S[i])singles[i][c/42]+=U(cols[i][c])*power[c%42];
    auto replace_digit=[&](Key& x,int c,int old,int next){
        if(next>=old)x[c/42]+=U(next-old)*power[c%42];
        else x[c/42]-=U(old-next)*power[c%42];
    };
    auto key=[&](int order,const IDs& ids){
        int i=ids[0];Key x=singles[i];if(order==1)return x;
        int j=ids[1];for(int c:S[j]){int old=cols[i][c];replace_digit(x,c,old,(old+cols[j][c])%5);}
        if(order==2)return x;
        int k=ids[2];for(int c:S[k]){int old=(cols[i][c]+cols[j][c])%5;replace_digit(x,c,old,(old+cols[k][c])%5);}
        return x;
    };
    // Each subset is routed by its additive signature and largest original ID.
    // Pair vectors contain every i<j exactly once, so i<j<k is unique.
    auto enumerate=[&](int order,int b,auto visit){
        if(order==1){for(int i=0;i<n;i++)if(sig[i]==b)visit(IDs{i,-1,-1});return;}
        if(order==2){for(auto p:pairs[b])visit(IDs{int(p%n),int(p/n),-1});return;}
        for(int k=0;k<n;k++){
            const auto& v=pairs[add_sig(b,sig[k],h,true)];auto stop=limit(v,k);
            for(auto p=v.begin();p!=stop;++p)visit(IDs{int(*p%n),int(*p/n),k});
        }
    };
    for(int order=1;order<=3;order++)for(int b=lo;b<hi;b++){
        if(!counts[b][order-1])continue;
        // Lifetime is one bucket only: no retained capacity across buckets.
        std::vector<Key> keys;keys.reserve(counts[b][order-1]);
        enumerate(order,b,[&](const IDs& ids){keys.push_back(key(order,ids));});
        if(keys.size()!=counts[b][order-1])throw std::runtime_error("bucket enumeration count");
        std::sort(keys.begin(),keys.end());
        auto duplicate=std::adjacent_find(keys.begin(),keys.end());
        if(duplicate!=keys.end()){
            const Key target=*duplicate;std::vector<IDs> witnesses;
            enumerate(order,b,[&](const IDs& ids){if(witnesses.size()<2&&key(order,ids)==target)witnesses.push_back(ids);});
            if(witnesses.size()!=2||witnesses[0]==witnesses[1])throw std::runtime_error("collision witness");
            status("COLLISION","DUPLICATE",checked);
            std::cout<<"WITNESS "<<order<<' '<<b;
            for(const auto& ids:witnesses)for(int j=0;j<order;j++)std::cout<<' '<<ids[j];
            std::cout<<'\n';return 0;
        }
        checked[order-1]+=keys.size();
    }
    if(checked!=selected)throw std::runtime_error("shard verification coverage");
    status("SHARD_VERIFIED","NONE",checked);return 0;
}catch(const std::bad_alloc&){std::cerr<<"allocation failed; no certificate\n";return 3;}
catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
