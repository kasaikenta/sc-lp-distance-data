// Independent physical-matrix search for the period-199 member.
// Row types are reconstructed from the saved time-major sparse row lists.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int P=199, N=20*P, R=8*P, W=44, T=75;
void ensure(bool b){ if(!b) throw runtime_error("inconsistent physical search"); }
array<array<int,10>,R> row;
array<array<int,4>,N> incident, opposite;
int ni[N],no[N];
int start_at[N], end_at[N], capacity[N], deadline[R], prior[R], frequency[R];
bool blocked[N];
int support[W+1];
uint64_t nodes=0;
int deepest=0;
void setup(){
    int e[8][10], b[8][10], max_e[8], h[4]={0,-6,-13,-24};
    ifstream f("coeff.txt");
    for(auto &r:e) for(int &x:r) f>>x;
    for(auto &r:b) for(int &x:r) f>>x;
    ensure(bool(f));
    for(int i=0;i<8;i++) max_e[i]=*max_element(e[i],e[i]+10);
    for(int q=0;q<N;q++){
        int c=q%20/2, lo=99, hi=-99;
        for(int i=0;i<4;i++){
            lo=min(lo,e[i][c]+h[i]);
            hi=max(hi,e[i][c]+h[i]);
        }
        start_at[q]=(q/20+lo+P)%P;
        end_at[q]=start_at[q]+hi-lo;
        capacity[q]=W*(start_at[q]+1)/P;
        blocked[q]=capacity[q]==0;
    }
    // Retain every check, including those straddling the periodic seam.
    for(int sector=0;sector<2;sector++){
        ifstream g(sector?"HZ-199.txt":"HX-199.txt");
        for(int r=0;r<R;r++){
            int i=r%8/2+sector*4;
            for(int j=0;j<10;j++){
                int q;
                ensure(bool(g>>q) && q>=0 && q<N);
                int c=q%20/2;
                ensure((q/20+e[i][c]+P)%P==(r/8+max_e[i])%P);
                ensure(((q%2)^b[i][c])==r%2);
                if(sector) {ensure(no[q]<4);opposite[q][no[q]++]=r;}
                else {
                    row[r][j]=q;
                    deadline[r]=max(deadline[r],capacity[q]);
                }
            }
            if(!sector) for(int q:row[r]) {ensure(ni[q]<4);incident[q][ni[q]++]=r;}
        }
        int extra;
        ensure(!(g>>extra));
    }
    for(int q=0;q<N;q++)ensure(ni[q]==4 && no[q]==4);
}
// A bit for each odd check, in static deadline order.
int idx[R],by_rank[R],odd_count=0;
uint64_t masks[(R+63)/64], occupied=0;
static_assert(R<=4096);
void order_checks(){
    for(int r=0;r<R;r++) by_rank[r]=r;
    sort(by_rank,by_rank+R,[](int x,int y){
        return deadline[x]!=deadline[y]?deadline[x]<deadline[y]:x<y;
    });
    for(int j=0;j<R;j++) idx[by_rank[j]]=j;
}
void toggle(int q,int sign){
    for(int r:incident[q]){
        int b=idx[r]/64;
        uint64_t flag=1ULL<<(idx[r]%64);
        odd_count+=(masks[b]&flag)?-1:1;
        masks[b]^=flag;
        if(masks[b])occupied|=1ULL<<b;
        else occupied&=~(1ULL<<b);
    }
    for(int r:opposite[q])frequency[r]+=sign;

}
uint64_t freebits=(1ULL<<W)-1;
int stamp=0;
uint64_t between=0, leaves=0, accepted=0; int child, nsplit; int shard,nshard; long long fr=0; uint64_t prefix=0;
void visit(int d);
inline void descend(int d,int q){
    uint64_t old=freebits;
    uint64_t slots=old & ((1ULL<<capacity[q])-1);
    ensure(slots!=0);
    freebits=old^(1ULL<<(63-__builtin_clzll(slots)));
    toggle(q,1);visit(d);toggle(q,-1);
    freebits=old;
}
void visit(int d){
    if(d==7 && (fr++%nshard)!=shard)return;
    if(d<7)++prefix;
    else if(d<14)++between;
    else if(d==14){
        auto id=leaves++;
        if(child<0){
            if(child==-1){
                char buf[28];
                for(int i=0;i<14;i++){buf[2*i]=char(support[i]&255);buf[2*i+1]=char(support[i]>>8);}
                cout.write(buf,sizeof buf);
            }
            return;
        }
        if(id%nsplit!=uint64_t(child))return;
        ++accepted;
    }
    ++nodes;
    deepest=max(deepest,d);
    if(odd_count>4*(W-d))return;
    if(!occupied){
        cerr<<"CLOSURE";for(int j=0;j<d;j++)cerr<<' '<<support[j];
        cerr<<endl;throw runtime_error("zero syndrome");
    }
    int saturated=__builtin_ctzll(freebits);
    if(++stamp==1000000000){fill_n(prior,R,0);stamp=1;}
    int need=0, first=-1;
    for(uint64_t groups=occupied;groups;groups&=groups-1){
        int g=__builtin_ctzll(groups);
        for(uint64_t bits=masks[g];bits;bits&=bits-1){
            int r=by_rank[g*64+__builtin_ctzll(bits)];
            if(prior[r]==stamp)continue;
            if(++need>__builtin_popcountll(freebits&((1ULL<<deadline[r])-1)))return;
            if(first<0)first=r;
            bool found=false;
            for(int q:row[r])if(!blocked[q] && capacity[q]>saturated){
                found=true;
                for(int x:incident[q])prior[x]=stamp;
            }
            if(!found)return;
        }
    }
    // If the active odd rows all have very late deadlines, require
    // another crossing before searching the far side of the seam.
    if(deadline[first]>=W-5 && d<26){
        int cut=T+1;
        for(int j=0;j<d;j++){
            if(start_at[support[j]]<145)cut=max(cut,end_at[support[j]]+1);
        }
        if(cut<145){
            int saved_cross[2*10*54],n_cross=0;
            for(int q=0;q<N;q++){
                if(start_at[q]>=cut || end_at[q]<cut)continue;
                if(blocked[q] || capacity[q]<=saturated)continue;
                bool legal=true;
                for(int r:opposite[q])if(frequency[r]>=5)legal=false;
                if(!legal)continue;
                ensure(n_cross<2*10*54);
                saved_cross[n_cross++]=q;
                blocked[q]=true;
                support[d]=q;
                descend(d+1,q);
            }
            for(int j=0;j<n_cross;j++)blocked[saved_cross[j]]=false;
            return;
        }
    }
    int saved[10], n=0;
    for(int q:row[first]){
        if(blocked[q] || capacity[q]<=saturated)continue;
        bool legal=true;
        for(int r:opposite[q])if(frequency[r]>=5)legal=false;
        if(!legal)continue;
        ensure(d<W);
        support[d]=q;
        blocked[q]=true;
        saved[n++]=q;
        descend(d+1,q);
    }
    for(int j=0;j<n;j++)blocked[saved[j]]=false;
}
int main(int argc,char**argv){
    ensure(argc==8);child=stoi(argv[6]);nsplit=stoi(argv[7]);ensure(nsplit>0&&child>=-2&&child<nsplit);shard=stoi(argv[3]);nshard=stoi(argv[4]);ensure(nshard>0 && shard>=0 && shard<nshard);ensure(stoi(argv[5])==W);
    int part=stoi(argv[1]),parts=stoi(argv[2]);
    ensure(part>=0 && part<parts);
    setup();order_checks();
    int roots=0;
    // Sheet exchange preserves (start, column). Use the first such pair.
    for(int t=0;t<T;t++)for(int c=0;c<10;c++){
        for(int q=2*c;q<N;q+=20)if(start_at[q]==t && end_at[q]>=T){
            if(blocked[q])continue;
            blocked[q]=true;
            if((10*t+c)%parts==part){
                ++roots;
                support[0]=q;descend(1,q);
            }
            blocked[q+1]=true;
        }
    }
    (child<0?cerr:cout)<<child<<" "<<nsplit<<" "<<between<<" "<<leaves<<" "<<accepted<<" "<<shard<<" "<<fr<<" "<<part<<" "<<parts<<" "<<roots<<" "<<nodes<<" "<<deepest<<" "<<prefix<<" excluded\n";
}
