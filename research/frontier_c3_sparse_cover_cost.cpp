// Sparse same-type pencils for exact weighted star cost; no absent triple probes.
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
    if(argc!=6)throw std::runtime_error("pair, work, matched-row budgets, policy and selection cap required");
    W selection_cap=budget_arg(argv[5]);
    W policy=budget_arg(argv[4]);if(policy>1)throw std::runtime_error("policy");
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
    W M=0;
    for(int i=0;i<n;i++)for(int u:{S[i][0],S[i][1]})for(int v:{S[i][2],S[i][3]}){
        auto& f=double_post[u*d+v];f.push_back(i);M=std::max(M,W(f.size()));
    }
    std::map<std::array<int,3>,std::vector<int>> triple_post;
    for(int i=0;i<n;i++)for(int omit=0;omit<4;omit++){
        std::array<int,3> t{};int k=0;
        for(int j=0;j<4;j++)if(j!=omit)t[k++]=S[i][j];
        std::sort(t.begin(),t.end());triple_post[t].push_back(i);
    }
    // Each mixed triple belongs to exactly one same-type pair pencil.
    // Map iteration is increasing in the opposite coordinate for each pencil.
    struct Pencil{
        std::array<W,2> mask{};
        std::vector<const std::vector<int>*> rows;
        int last=-1;
    };
    std::vector<Pencil> pencils(d*d);
    W T2=0,nonempty_keys=0;
    for(const auto& item:triple_post){
        const auto& t=item.first;bool point=t[1]<split;
        int a=point?t[0]:t[1],b=point?t[1]:t[2],c=point?t[2]:t[0];
        auto& p=pencils[a*d+b];
        if(c<=p.last)throw std::runtime_error("pencil order");
        p.last=c;p.mask[c/64]|=W(1)<<(c%64);
        p.rows.push_back(&item.second);++nonempty_keys;
        T2+=W(item.second.size())*item.second.size();
    }
    if(nonempty_keys!=triple_post.size()||nonempty_keys>4*W(n))
        throw std::runtime_error("pencil key coverage");
    std::unordered_map<Key,std::vector<int>,Hash> singles,thirds;
    W hits=0,visits=0,lookups=0,join_rows=0,high=0,low=0,zero=0;
    W baseline=0,low_visits=0,mixed=0,improved=0;
    W parent_visits=0,hh=0,hh_visits=0,hh_parent=0,triple_visits=0,triple_chosen=0;
    W old_adaptive=0,star_visits=0,star_chosen=0,selection_probes=0,selection_adds=0;
    W selection_nonzero=0,mask_ands=0,rank_queries=0,selected_nonempty=0;
    struct Limit{};
    auto charge_selection=[&](W& counter){
        if(selection_probes+selection_nonzero>=selection_cap)throw Limit{};
        ++counter;
    };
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
        std::array<int,128> local{};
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
            const bool is_high=req[0].size()==4||req[1].size()==4;
            std::vector<int> required=req[0];
            required.insert(required.end(),req[1].begin(),req[1].end());
            if(required.empty()){
                ++zero;baseline+=n;parent_visits+=n;old_adaptive+=n;
                if(zero!=1)throw std::runtime_error("duplicate zero projection");
                for(int e=0;e<n;e++)append(e);
            }else{
                if(is_high)++high;else ++low;
                using Cover=std::vector<const std::vector<int>*>;
                Cover best;W best_cost=std::numeric_limits<W>::max();bool best_mixed=false;
                auto cost=[](const Cover& cover){W z=0;for(auto f:cover)z+=f->size();return z;};
                auto consider=[&](Cover c,bool cross){
                    W z=cost(c);
                    if(z<best_cost){best_cost=z;best=std::move(c);best_mixed=cross;}
                };
                auto doubles=[&](const std::vector<int>& v){
                    Cover z;
                    for(std::size_t i=0;i<v.size();i++)for(std::size_t j=i+1;j<v.size();j++)
                        z.push_back(&double_post[std::min(v[i],v[j])*d+std::max(v[i],v[j])]);
                    return z;
                };
                // Start with exact #891 baseline policy, preserve ties.
                if(is_high)consider(doubles(req[req[0].size()==4?0:1]),false);
                else for(int c:required)consider({&posting[c]},false);
                W old_cost=best_cost;baseline+=old_cost;
                for(int c:required)consider({&posting[c]},false);
                for(const auto& v:req)if(v.size()==4)consider(doubles(v),false);
                // Every representing triple covers these four required slots.
                if(!is_high)for(std::size_t i=0;i<required.size();i++)
                    for(std::size_t j=i+1;j<required.size();j++)
                    for(std::size_t k=j+1;k<required.size();k++)
                    for(std::size_t l=k+1;l<required.size();l++)
                        consider(doubles({required[i],required[j],required[k],required[l]}),true);
                parent_visits+=best_cost;
                if(best_cost<old_cost)++improved;
                if(best_mixed)++mixed;
                if(!is_high)low_visits+=best_cost;
                if(req[0].size()==4&&req[1].size()==4){
                    ++hh;hh_parent+=best_cost;
                    std::array<const std::vector<int>*,48> cover{};
                    std::array<unsigned,48> masks{};
                    std::array<W,8> removed{};
                    std::array<std::array<W,2>,2> reqmask{};
                    for(int i=0;i<8;i++){
                        int c=required[i];local[c]=i;
                        reqmask[i/4][c/64]|=W(1)<<(c%64);
                    }
                    W tc=0;std::size_t z=0;
                    for(int side=0;side<2;side++){
                        int begin=4*side,end=begin+4;
                        for(int i=begin;i<end;i++)for(int j=i+1;j<end;j++){
                            charge_selection(selection_probes);
                            const auto& p=pencils[required[i]*d+required[j]];
                            for(int word=0;word<2;word++){
                                W bits=p.mask[word]&reqmask[1-side][word];++mask_ands;
                                while(bits){
                                    charge_selection(selection_nonzero);
                                    int off=__builtin_ctzll(bits);W bit=W(1)<<off;
                                    bits^=bit;int k=local[64*word+off];
                                    std::size_t rank=__builtin_popcountll(p.mask[word]&(bit-1));
                                    if(word)rank+=__builtin_popcountll(p.mask[0]);
                                    ++rank_queries;
                                    if(rank>=p.rows.size()||k/4==side||z>=48)
                                        throw std::runtime_error("pencil rank");
                                    auto f=p.rows[rank];W w=f->size();
                                    if(!w)throw std::runtime_error("empty indexed posting");
                                    tc+=w;removed[i]+=w;removed[j]+=w;removed[k]+=w;
                                    selection_adds+=4;
                                    cover[z]=f;masks[z++]=(1u<<i)|(1u<<j)|(1u<<k);
                                }
                            }
                        }
                    }
                    triple_visits+=tc;old_adaptive+=std::min(tc,best_cost);
                    auto omit=std::max_element(removed.begin(),removed.end())-removed.begin();
                    W sc=tc-removed[omit];star_visits+=sc;
                    if(8*sc>5*tc)throw std::runtime_error("star averaging");
                    if(policy==1||sc<best_cost){
                        ++triple_chosen;++star_chosen;best_cost=sc;best.clear();
                        for(std::size_t j=0;j<z;j++)
                            if(!(masks[j]&(1u<<omit)))best.push_back(cover[j]);
                        selected_nonempty+=best.size();
                        if(best.size()>30||cost(best)!=sc)throw std::runtime_error("star cover");
                    }
                    hh_visits+=best_cost;
                }else old_adaptive+=best_cost;
                for(auto f:best)for(int e:*f)append(e);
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
        (policy==0&&visits>parent_visits)||parent_visits>baseline||
        baseline>6*K*high+D*low+W(n)*zero||low_visits>D*low||
        hh>high||triple_chosen>hh||star_chosen!=triple_chosen||hh_visits>star_visits||
        8*star_visits>5*triple_visits||selection_probes!=12*hh||mask_ands!=24*hh||
        selection_nonzero>48*hh||selection_nonzero>triple_visits||
        rank_queries!=selection_nonzero||selection_adds!=4*selection_nonzero||
        selection_probes+selection_nonzero>selection_cap||selected_nonempty>30*star_chosen||
        (policy==0&&visits>old_adaptive)||
        triple_visits>W(n)*T2+4*W(n)*D*(K+2*M)||hh_parent>parent_visits||
        visits+hh_parent!=parent_visits+hh_visits||
        mixed>low||improved>high+low||lookups>visits||join_rows>125*lookups)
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
             <<visits<<' '<<lookups<<' '<<join_rows<<' '
             <<M<<' '<<baseline<<' '<<low_visits<<' '<<mixed<<' '<<improved<<' '
             <<parent_visits<<' '<<hh<<' '<<hh_visits<<' '<<hh_parent<<' '
             <<triple_visits<<' '<<triple_chosen<<' '<<T2<<' '
             <<old_adaptive<<' '<<star_visits<<' '<<star_chosen<<' '
             <<selection_probes<<' '<<selection_adds<<' '
             <<selection_nonzero<<' '<<mask_ands<<' '<<rank_queries<<' '
             <<selected_nonempty<<' '<<nonempty_keys<<'\n';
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
