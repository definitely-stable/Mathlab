// Range-sharded adaptation of #887 conditional delta verifier; exact full keys.
// Old prefix must be separately certified. Sort only new keys, scan old keys
// against them in nonempty delta buckets. Full radix-five equality, not hashes.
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
static void status(const std::string& state,const std::string& reason,
                   const std::array<W,3>& fresh={},const std::array<W,3>& scanned={},
                   const std::array<W,3>& skipped={}){
    std::cout<<"STATUS "<<state<<' '<<reason;
    for(const auto& row:{fresh,scanned,skipped})for(W x:row)std::cout<<' '<<x;
    std::cout<<'\n';
}
int main(int argc,char**argv){try{
    if(argc!=11)throw std::runtime_error("geometry assignment h delta_bucket_cap scan_sum_cap pair_cap plan_cap old_prefix begin end required");
    W hv=parse(argv[3]),bucket_cap=parse(argv[4]),sum_cap=parse(argv[5]),pair_cap=parse(argv[6]),plan_cap=parse(argv[7]);
    W oldv=parse(argv[8]);if(hv>6)throw std::runtime_error("bounded signature");
    int h=int(hv),B=1;for(int j=0;j<h;j++)B*=5;
    W begin=parse(argv[9]),end=parse(argv[10]);
    if(begin>=end||end>W(B))throw std::runtime_error("invalid half-open bucket interval");
    int lo=int(begin),hi=int(end);
    std::ifstream g(argv[1]),a(argv[2]);int n,d;
    if(!(g>>n>>d)||n<1||n>5265||d<4||d>84)throw std::runtime_error("bounded geometry");
    if(oldv<1||oldv>W(n))throw std::runtime_error("invalid old prefix");
    const int old=int(oldv);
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
    const std::array<W,3> oldtotal={oldv,c2(oldv),c3(oldv)};
    std::array<W,3> fresh{},scanned{},skipped{};
    if(total[1]>pair_cap){status("UNKNOWN","PAIR_CAP");return 0;}
    if(W(B)*n>plan_cap){status("UNKNOWN","PLAN_CAP");return 0;}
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
    std::vector<std::array<W,3>> prior(B);
    for(int i=0;i<old;i++)++prior[sig[i]][0];
    for(int b=0;b<B;b++){
        prior[b][1]=W(limit(pairs[b],old)-pairs[b].begin());
        for(int k=0;k<old;k++){
            const auto& v=pairs[add_sig(b,sig[k],h,true)];
            prior[b][2]+=W(limit(v,k)-v.begin());
        }
    }
    std::array<W,3> tally{},oldtally{},selected_new{},selected_old{};
    W delta_max=0,work=0;
    for(int b=0;b<B;b++)for(int j=0;j<3;j++){
        tally[j]+=counts[b][j];oldtally[j]+=prior[b][j];
        if(prior[b][j]>counts[b][j])throw std::runtime_error("negative delta");
        W x=counts[b][j]-prior[b][j];
        if(lo<=b&&b<hi){
            selected_new[j]+=x;selected_old[j]+=prior[b][j];
            delta_max=std::max(delta_max,x);
            if(x)work+=counts[b][j];
        }
    }
    if(tally!=total||oldtally!=oldtotal)throw std::runtime_error("routing count invariant");
    std::cout<<"DELTA_RANGE_PLAN "<<n<<' '<<old<<' '<<d<<' '<<h<<' '<<B<<' '<<lo<<' '<<hi<<'\n';
    for(int b=lo;b<hi;b++){
        std::cout<<b;for(W v:prior[b])std::cout<<' '<<v;
        for(int j=0;j<3;j++)std::cout<<' '<<counts[b][j]-prior[b][j];
        std::cout<<'\n';
    }
    if(delta_max>bucket_cap){status("UNKNOWN","BUCKET_CAP");return 0;}
    if(work>sum_cap){status("UNKNOWN","SUM_CAP");return 0;}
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
    // Largest ID uniquely separates old and new subsets.
    auto enumerate=[&](int order,int b,bool delta,auto visit){
        int lo=delta?old:0,hi=delta?n:old;
        if(order==1){for(int i=lo;i<hi;i++)if(sig[i]==b)visit(IDs{i,-1,-1});return;}
        if(order==2){
            const auto& v=pairs[b];
            for(auto p=limit(v,lo),stop=limit(v,hi);p!=stop;++p)
                visit(IDs{int(*p%n),int(*p/n),-1});
            return;
        }
        for(int k=lo;k<hi;k++){
            const auto& v=pairs[add_sig(b,sig[k],h,true)];auto stop=limit(v,k);
            for(auto p=v.begin();p!=stop;++p)visit(IDs{int(*p%n),int(*p/n),k});
        }
    };
    for(int order=1;order<=3;order++)for(int b=lo;b<hi;b++){
        int j=order-1;W diff=counts[b][j]-prior[b][j];
        if(!diff){skipped[j]+=prior[b][j];continue;}
        std::vector<Key> keys;keys.reserve(diff);
        enumerate(order,b,true,[&](const IDs& ids){keys.push_back(key(order,ids));});
        if(keys.size()!=diff)throw std::runtime_error("delta enumeration count");
        std::sort(keys.begin(),keys.end());
        auto duplicate=std::adjacent_find(keys.begin(),keys.end());
        bool collision=duplicate!=keys.end(),cross=false;
        Key target{};if(collision)target=*duplicate;
        W seen_old=0;
        if(!collision)enumerate(order,b,false,[&](const IDs& ids){
            ++seen_old;
            if(!collision){
                Key x=key(order,ids);
                if(std::binary_search(keys.begin(),keys.end(),x)){target=x;collision=true;cross=true;}
            }
        });
        if(collision){
            std::vector<IDs> witnesses;
            if(cross)enumerate(order,b,false,[&](const IDs& ids){
                if(witnesses.empty()&&key(order,ids)==target)witnesses.push_back(ids);
            });
            enumerate(order,b,true,[&](const IDs& ids){
                if(witnesses.size()<2&&key(order,ids)==target)witnesses.push_back(ids);
            });
            if(witnesses.size()!=2||witnesses[0]==witnesses[1])throw std::runtime_error("delta witness");
            status("COLLISION","DUPLICATE",fresh,scanned,skipped);
            std::cout<<"WITNESS "<<order<<' '<<b;
            for(const auto& ids:witnesses)for(int k=0;k<order;k++)std::cout<<' '<<ids[k];
            std::cout<<'\n';return 0;
        }
        if(seen_old!=prior[b][j])throw std::runtime_error("old scan count");
        fresh[j]+=diff;scanned[j]+=seen_old;
    }
    for(int j=0;j<3;j++)if(fresh[j]!=selected_new[j]||scanned[j]+skipped[j]!=selected_old[j])
        throw std::runtime_error("delta verification coverage");
    status("DELTA_SHARD_VERIFIED","NONE",fresh,scanned,skipped);return 0;
}catch(const std::bad_alloc&){std::cerr<<"allocation failed; no certificate\n";return 3;}
catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
