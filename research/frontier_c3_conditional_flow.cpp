// Exact conditional GF5 currents via free-incidence spanning forest.
// All 51 pivot counts in one traversal; no floating point.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using W=std::uint64_t;
using Row=std::array<int,4>;
using Hist=std::array<W,51>;
static int mod(int x){x%=5;return x<0?x+5:x;}
static W arg(const char*x){std::string s=x;if(s.empty()||s.find_first_not_of("0123456789")!=std::string::npos)throw std::runtime_error("integer cap");return std::stoull(s);}
static W power(int a,int b){W x=1;while(b--)x*=a;return x;}
static int code(const Row&p){int x=0;for(int a:p)x=5*x+a;return x;}
struct Limit{};
struct Budget{
    W node_cap,solve_cap,nodes=0,solves=0,checks=0;
    void node(){if(nodes>=node_cap)throw Limit{};++nodes;}
    void solve(){if(solves>=solve_cap)throw Limit{};++solves;}
};
struct Event{
    std::vector<int> ids;
    unsigned sign;
    W unconditional,count=0;
    int free=0;
};
struct Edge{int u,v,owner,slot;bool tree=false;};
using Expr=std::array<int,25>; // constant, followed by chord coefficients
static W total(const Hist&h){return std::accumulate(h.begin(),h.end(),W(0));}
struct Engine{
    int dim;
    const std::vector<Row>& S;
    const std::vector<Row>& P;
    const std::array<int,625>& pindex;
    Budget& budget;
    Hist histogram(const Event&e,const std::vector<int>& fixed,int pivot){
        budget.solve();
        Hist out{};
        int m=int(e.ids.size()),f=0,V=m;
        std::array<int,128> coords{};coords.fill(-1);
        for(int i:e.ids)for(int c:S[i])if(coords[c]<0)coords[c]=V++;
        std::vector<int> d(V),parent(V),rank(V);
        std::iota(parent.begin(),parent.end(),0);
        auto root=[&](int v){while(parent[v]!=v)v=parent[v];return v;};
        std::vector<Edge> edges;std::array<int,4> pe{};pe.fill(-1);
        for(int j=0;j<m;j++){
            int i=e.ids[j],sig=(e.sign&(1u<<j))?1:-1;
            if(fixed[i]>=0){
                for(int s=0;s<4;s++)d[coords[S[i][s]]]+=sig*P[fixed[i]][s];
                continue;
            }
            ++f;d[j]=4*sig;
            for(int s=0;s<4;s++){
                int v=coords[S[i][s]],a=root(j),b=root(v);
                bool tree=a!=b;
                if(tree){if(rank[a]<rank[b])std::swap(a,b);parent[b]=a;if(rank[a]==rank[b])++rank[a];}
                if(i==pivot)pe[s]=int(edges.size());
                edges.push_back({j,v,i,s,tree});
            }
        }
        if(pivot>=0&&std::any_of(pe.begin(),pe.end(),[](int j){return j<0;}))
            throw std::runtime_error("pivot not free in event");
        std::vector<int> sums(V);
        for(int i=0;i<V;i++)sums[root(i)]+=d[i];
        for(int z:sums)if(mod(z))return out; // includes isolated residual coordinates
        int E=int(edges.size()),chords=0;
        std::vector<Expr> residual(V),expr(E);
        std::vector<std::vector<std::pair<int,int>>> adj(V);
        std::vector<int> chord_ids;
        for(int i=0;i<V;i++)residual[i][0]=mod(d[i]);
        for(int j=0;j<E;j++){
            auto a=edges[j];
            if(a.tree){adj[a.u].push_back({a.v,j});adj[a.v].push_back({a.u,j});}
            else{
                ++chords;chord_ids.push_back(j);expr[j][chords]=1;
                residual[a.u][chords]=4;residual[a.v][chords]=1;
            }
        }
        std::vector<int> par(V,-1),par_edge(V,-1),order;
        for(int i=0;i<V;i++)if(par[i]<0){
            par[i]=i;std::size_t start=order.size();order.push_back(i);
            for(std::size_t h=start;h<order.size();h++){
                int u=order[h];for(auto [v,j]:adj[u])if(par[v]<0){par[v]=u;par_edge[v]=j;order.push_back(v);}
            }
        }
        for(auto it=order.rbegin();it!=order.rend();++it){
            int u=*it,p=par[u];
            if(u==p){
                for(int t=0;t<=chords;t++)if(residual[u][t])throw std::runtime_error("unbalanced symbolic root");
                continue;
            }
            int j=par_edge[u],sig=edges[j].u==u?1:-1;
            for(int t=0;t<=chords;t++){
                expr[j][t]=mod(sig*residual[u][t]);
                residual[p][t]=mod(residual[p][t]+residual[u][t]);
            }
        }
        // Each tree equation becomes testable when its last chord is fixed.
        struct Constraint{int edge,constant;std::vector<std::pair<int,int>> terms;};
        std::vector<std::vector<Constraint>> ready(chords+1);
        std::vector<int> currents(E),values(chords+1);
        for(int j=0;j<E;j++)if(edges[j].tree){
            Constraint c{j,expr[j][0],{}};int last=0;
            for(int t=1;t<=chords;t++)if(expr[j][t]){last=t;c.terms.push_back({t,expr[j][t]});}
            ready[last].push_back(std::move(c));
        }
        auto valid=[&](int t){
            for(const auto& c:ready[t]){
                ++budget.checks;
                int x=c.constant;for(auto [j,a]:c.terms)x+=a*values[j];
                x%=5;if(!x)return false;currents[c.edge]=x;
            }
            return true;
        };
        if(!valid(0))return out;
        int ps=0;
        if(pivot>=0){
            auto it=std::find(e.ids.begin(),e.ids.end(),pivot);
            ps=(e.sign&(1u<<int(it-e.ids.begin())))?1:-1;
        }
        auto dfs=[&](auto&&self,int t)->void{
            budget.node();
            if(t>chords){
                if(pivot<0)++out[0];
                else{
                    Row a{};for(int s=0;s<4;s++)a[s]=mod(ps*currents[pe[s]]);
                    int j=pindex[code(a)];if(j<0)throw std::runtime_error("pivot palette");
                    ++out[j];
                }
                return;
            }
            for(int x=1;x<5;x++){
                values[t]=x;currents[chord_ids[t-1]]=x;
                if(valid(t))self(self,t+1);
            }
        };
        dfs(dfs,1);
        if(total(out)>std::min(power(4,chords),power(51,f)))throw std::runtime_error("conditional count bound");
        return out;
    }
};
static W scaled(W count,int f){return count*power(51,6-f);}
int main(int argc,char**argv){try{
    if(argc!=4)throw std::runtime_error("node, solve and event caps required");
    Budget budget{arg(argv[1]),arg(argv[2])};W event_cap=arg(argv[3]);
    int N,d,split,mode,pivot;
    W ne;
    if(!(std::cin>>N>>d>>split>>mode>>pivot>>ne)||N<1||N>1025||d<4||d>128||split<2||d-split<2||
       mode<0||mode>1||pivot< -1||pivot>=N||ne>event_cap||ne>200000){
        if(std::cin&&ne>event_cap){std::cout<<"UNKNOWN\n";return 0;}
        throw std::runtime_error("bounded instance");
    }
    if(mode==0&&(ne!=1||pivot<0))throw std::runtime_error("exactly one event and free pivot required");
    std::vector<Row>S(N);std::set<Row> supports;
    for(auto&s:S){
        for(int&c:s)if(!(std::cin>>c)||c<0||c>=d)throw std::runtime_error("coordinate");
        if(s[0]>=split||s[1]>=split||s[2]<split||s[3]<split)throw std::runtime_error("typed support");
        auto a=s;std::sort(a.begin(),a.end());
        if(std::adjacent_find(a.begin(),a.end())!=a.end()||!supports.insert(a).second)throw std::runtime_error("distinct supports");
    }
    std::vector<Row>P;std::array<int,625> pindex{};pindex.fill(-1);
    for(int a=1;a<5;a++)for(int b=1;b<5;b++)for(int c=1;c<5;c++)for(int z=1;z<5;z++)
        if((a+b+c+z)%5==4){Row x{a,b,c,z};pindex[code(x)]=int(P.size());P.push_back(x);}
    std::vector<int> fixed(N),prefer(N);
    for(int&x:fixed)if(!(std::cin>>x)||x< -1||x>=51)throw std::runtime_error("fixed");
    for(int&x:prefer)if(!(std::cin>>x)||x<0||x>=51)throw std::runtime_error("preference");
    if(pivot>=0&&fixed[pivot]>=0)throw std::runtime_error("fixed pivot");
    std::vector<Event> ev;std::set<std::pair<std::vector<int>,unsigned>> seen;
    std::vector<std::vector<int>> incident(N);
    for(W i=0;i<ne;i++){
        int m;Event e;
        if(!(std::cin>>m>>e.sign>>e.unconditional)||(m!=4&&m!=6)||e.sign>=(1u<<m)||!(e.sign&1)||
           __builtin_popcount(e.sign)!=m/2||e.unconditional>power(51,m))
            throw std::runtime_error("event header");
        for(int j=0;j<m;j++){
            int x;if(!(std::cin>>x)||x<0||x>=N||(!e.ids.empty()&&x<=e.ids.back()))throw std::runtime_error("event ids");
            e.ids.push_back(x);incident[x].push_back(int(i));e.free+=fixed[x]<0;
        }
        if(!seen.insert({e.ids,e.sign}).second)throw std::runtime_error("duplicate event");
        if(mode==0&&(ne!=1||pivot<0||!std::binary_search(e.ids.begin(),e.ids.end(),pivot)))throw std::runtime_error("hist scope");
        if(mode==1&&pivot>=0&&!std::binary_search(e.ids.begin(),e.ids.end(),pivot))throw std::runtime_error("leave-free scope");
        ev.push_back(std::move(e));
    }
    std::string extra;if(std::cin>>extra)throw std::runtime_error("unexpected input");
    Engine engine{d,S,P,pindex,budget};
    try{
        if(mode==0){
            auto h=engine.histogram(ev[0],fixed,pivot);
            if(ev[0].free==int(ev[0].ids.size())&&total(h)!=ev[0].unconditional)throw std::runtime_error("unconditional mismatch");
            std::cout<<"HIST "<<budget.nodes<<' '<<budget.solves<<' '<<budget.checks;
            for(W x:h)std::cout<<' '<<x;std::cout<<'\n';return 0;
        }
        W phi=0;
        for(auto&e:ev){
            if(e.free==int(e.ids.size()))e.count=e.unconditional;
            else e.count=total(engine.histogram(e,fixed,-1));
            if(e.count>power(51,e.free))throw std::runtime_error("initial count");
            phi+=scaled(e.count,e.free);
        }
        W initial=phi;
        struct Step{int owner,chosen;W before,after;Hist scores;};
        std::vector<Step> steps;
        for(;;){
            // Most positive-count incident events; ties by original owner ID.
            int v=-1;W best=0;
            for(int i=0;i<N;i++)if(fixed[i]<0&&i!=pivot){
                W z=0;for(int j:incident[i])z+=ev[j].count>0;
                if(v<0||z>best){v=i;best=z;}
            }
            if(v<0)break;
            if(!best){
                // Zero-count events stay zero for all future assignments.
                // Still decrement free counters; arbitrary preferences are safe.
                for(int i=0;i<N;i++)if(fixed[i]<0&&i!=pivot){
                    fixed[i]=prefer[i];for(int j:incident[i]){if(ev[j].count)throw std::runtime_error("positive skipped");--ev[j].free;}
                }
                break;
            }
            W affected=0;Hist scores{};std::vector<std::pair<int,Hist>> hs;
            for(int j:incident[v]){
                auto&e=ev[j];if(e.free<1)throw std::runtime_error("free ledger");
                if(!e.count)continue;
                auto h=engine.histogram(e,fixed,v);
                if(total(h)!=e.count)throw std::runtime_error("conditional conservation");
                affected+=scaled(e.count,e.free);
                for(int p=0;p<51;p++)scores[p]+=scaled(h[p],e.free-1);
                hs.push_back({j,h});
            }
            for(W&x:scores)x+=phi-affected;
            if(total(scores)!=51*phi)throw std::runtime_error("global conservation");
            W least=*std::min_element(scores.begin(),scores.end());
            int choice=int(std::find(scores.begin(),scores.end(),least)-scores.begin());
            if(scores[prefer[v]]==least)choice=prefer[v];
            if(least>phi)throw std::runtime_error("nonmonotone");
            steps.push_back({v,choice,phi,least,scores});
            fixed[v]=choice;phi=least;
            for(int j:incident[v])--ev[j].free;
            for(auto& h:hs)ev[h.first].count=h.second[choice];
        }
        W check=0;
        for(auto&e:ev){if(e.free!=(pivot>=0?1:0))throw std::runtime_error("final free count");check+=scaled(e.count,e.free);}
        if(check!=phi)throw std::runtime_error("final potential");
        std::cout<<"COMPLETE "<<initial<<' '<<phi<<' '<<budget.nodes<<' '<<budget.solves<<' '<<budget.checks<<' '<<steps.size()<<'\n';
        std::cout<<"ASSIGN";for(int x:fixed)std::cout<<' '<<x;std::cout<<'\n';
        for(const auto&s:steps){
            std::cout<<"STEP "<<s.owner<<' '<<s.chosen<<' '<<s.before<<' '<<s.after;
            for(W x:s.scores)std::cout<<' '<<x;std::cout<<'\n';
        }
    }catch(const Limit&){std::cout<<"UNKNOWN\n";return 0;}
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 2;}}
