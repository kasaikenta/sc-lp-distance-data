#ifndef MP_LOCAL
#define MP_LOCAL 6
#endif
// Exact CSS search with a cyclic prefix bound. Column degree 3, row degree 8.
// Input: N P W mode shard count depth trace_size, per-column ranks, two matrices, optional support.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint64_t;
constexpr int NMAX=8192, MMAX=NMAX/8*3;
using Row=array<int,8>;
int n,p,w,mode,shard,parts,depth,nt,m,B;
Row row[MMAX],gen[MMAX]; array<int,3> adj[NMAX],opp[NMAX];
int order0[NMAX],rankQ[NMAX],col[NMAX],deg[NMAX],gdeg[NMAX];
int occ[MMAX],ridx[MMAX],perm[MMAX],lastslot[MMAX],deadline[NMAX];
bool forbid[NMAX],odd[MMAX],target[NMAX];
U words[(MMAX+63)/64],occupied,mask[NMAX];
uint32_t stamp[MMAX],epoch;
uint8_t avail[MMAX],bitAt[NMAX][3];
inline void block(int v){
 forbid[v]=true;
 for(int i=0;i<3;i++)avail[adj[v][i]]^=bitAt[v][i];
}
inline void releasePoint(int v){
 forbid[v]=false;
 for(int i=0;i<3;i++)avail[adj[v][i]]^=bitAt[v][i];
}
int countOdd,chosen[64],answer[64],ans,root;
vector<vector<U>> basis;
U nodes,fr,owned,prBudget,prPacking,prLocal,prCapacity,closures,roots;
void check(bool b){if(!b)throw runtime_error("invalid search data or lost trace");}
U low(int t){return (U(1)<<t)-1;}
int high(U t){return 63-__builtin_clzll(t);}
bool independent(const int *v,int len,bool insert=false){
 vector<U>x((n+63)/64);
 for(int j=0;j<len;j++)x[v[j]/64]^=U(1)<<(v[j]%64);
 for(int i=n-1;i>=0;i--)if((x[i/64]>>(i%64))&1){
  if(basis[i].empty()){if(insert)basis[i]=x;return true;}
  for(int j=0;j<=i/64;j++)x[j]^=basis[i][j];
 }
 return false;
}
// For each incidence store the two checks other than the current one.
// Byte counts track saturation of incident stabilizer generators.
struct Pair { uint16_t a,b; };
Pair other[MMAX][8];
uint8_t saturated[NMAX];
void flip(int v,int sign){
 for(int c:adj[v]){
  countOdd+=odd[c]?-1:1;odd[c]=!odd[c];
  stamp[c]^=0x80000000u;
  int t=ridx[c];U b=U(1)<<(t/64);
  words[t/64]^=U(1)<<(t%64);
  if(words[t/64])occupied|=b;else occupied&=~b;
 }
 for(int c:opp[v]){
  occ[c]+=sign;
  if(occ[c]==(sign>0?4:3))for(int q:gen[c])saturated[q]+=sign;
 }
}
bool legal(int v){
 return !(forbid[v] | saturated[v]);
}
int orbit[NMAX],ord[NMAX];
U forced,reachCuts,phaseCuts,phaseRemoved,geomCuts,geomRemoved;
using Phase=__uint128_t;
Phase qphase[NMAX],zone[MMAX];
int rowType[MMAX];
// stamp == epoch marks a private even check; epoch+1 means
// either an odd check or a check seen at least twice.
inline void mark(int e){
 uint32_t prev=stamp[e];
 stamp[e]=(prev&0x80000000u)|epoch|uint32_t(prev>=epoch);
}
inline int price(int e,int v,int bound){
 // e itself is private. Each eligible repair point thus meets
 // 1 plus the number of private checks at the other two endpoints.
 int tight=0;
 for(unsigned bits=avail[e];bits;bits&=bits-1){
  int j=__builtin_ctz(bits),u=row[e][j];
  auto r=other[e][j];
  int share=1+(stamp[r.a]==epoch)+(stamp[r.b]==epoch);
  tight=max(tight, (u!=v && !saturated[u]) ? share : 0);
 }
 constexpr int charges[]={1000,6,3,2};
 return charges[min(bound,tight)];
}
constexpr int MAXB=(NMAX+63)/64;
U region[MMAX][MAXB];
int options(int d,U slots,int *best){
 int rem=w-d;if(countOdd>3*rem){prBudget++;return 0;}
 int pack[64],k=0,oddRows[192],u=0;
 epoch+=2;
 if(epoch==0x80000000u){for(int i=0;i<m;i++)stamp[i]&=0x80000000u;epoch=2;}
 // Pack odd checks in order of the last phase in their neighborhoods.
 U spare=slots;
 for(U groups=occupied;groups;groups&=groups-1){
  int j=__builtin_ctzll(groups);
  for(U a=words[j];a;a&=a-1){
   int c=perm[64*j+__builtin_ctzll(a)];
   oddRows[u++]=c; if((stamp[c]&0x7fffffffu)>=epoch)continue;
   if(k>=rem){prPacking++;return 0;}
   pack[k++]=c;
   // Mode 5 gives every allowed point the full slot mask.
   if(mode==5){
    unsigned bits=avail[c];
    if(!bits){prBudget++;return 0;}
    for(;bits;bits&=bits-1){
     auto r=other[c][__builtin_ctz(bits)];
     mark(r.a); mark(r.b);
    }
    continue;
   }
   U available=0;
   for(int j=0;j<8;j++){
    int v=row[c][j];
    if(!forbid[v]&&(slots&mask[v])){
     available|=mask[v];auto r=other[c][j];mark(r.a);mark(r.b);
    }
   }
   if(!available){prBudget++;return 0;}
   // Assign the latest available slot for this compulsory additional point.
   U free=spare&available;
   if(!free){prLocal++;return 0;}
   spare^=U(1)<<high(free);
  }
 }
 // If u > rem, two in any rem+1 odd checks must share a future bit.
 // Prefer a small set of such bits. Child recursion owns all later choices.
 int size=9;
 if(mode>=2 && u>rem){
  int nc=0;
  for(int j=0;j<=rem && nc<8;j++){
   int c=oddRows[j];
   for(int v:row[c])if(!forbid[v]){
    int hits=0; for(int e:adj[v])if(odd[e]&&e<c)hits++;
    if(hits==1)best[nc++]=v;
    if(nc>=8)break;
   }
   if(nc>=8)break;
  }
  if(nc<8){
   size=0;for(int j=0;j<nc;j++)if(legal(best[j]))best[size++]=best[j];
   if(!size)return 0;
  }
 }
 int budget=rem-k,load=0;
 int repair[64],nr=0,lower[64],mincost[64],choice[64][8],cost[64][8],len[64];
 Pair needs[64][8];
 bool local=mode>=2 && budget<=MP_LOCAL;
 // A separate first pass needs only unsaturated candidates and their
 // private endpoints. Build full choice records only on survivors.
 if(mode==5 && local){
  int sum=0;
  for(int j=0;j<k;j++){
   int c=pack[j],mn=3;
   for(unsigned bits=avail[c];bits;bits&=bits-1){
    int i=__builtin_ctz(bits);auto t=other[c][i];
    int z=int(stamp[t.a]==epoch)+int(stamp[t.b]==epoch);
    mn=min(mn,saturated[row[c][i]]?3:z);
   }
   if(mn==3 || mn>budget)return 0;
   sum+=mn;
   if(sum>3*budget){forced++;return 0;}
   mincost[j]=mn;
  }
  // An optimistic version of the geometry test. No phase caps, no tie breaking.
  if(sum>budget){
   int required=2*sum;
   for(int j=0;j<k;j++){
    if(!mincost[j])continue;
    int c=pack[j],lo=2*mincost[j],mn=13;
    for(unsigned bits=avail[c];bits;bits&=bits-1){
     int i=__builtin_ctz(bits),v=row[c][i];auto r=other[c][i];
     if(saturated[v])continue;
     bool a=stamp[r.a]==epoch,b=stamp[r.b]==epoch;
     int z=0;
     if(a)z=price(r.a,v,3);
     if(b && z+2<mn)z+=price(r.b,v,3);
     else if(b)continue;
     mn=min(mn,z);
     if(mn==lo)break;
    }
    required+=mn-lo;
    if(required>6*budget){geomCuts++;return 0;}
   }
  }
 }
 for(int j=0;j<k;j++){
  int cnt=0,c=pack[j],minv=3;
  for(unsigned bits=avail[c];bits;bits&=bits-1){
   int x=__builtin_ctz(bits);
   int v=row[c][x];
   if(saturated[v])continue;
   if(!(mask[v]&slots)){prCapacity++;continue;}
   int extra=0;
   if(local||budget<=1){
    auto r=other[c][x];
    bool a=stamp[r.a]==epoch,b=stamp[r.b]==epoch;
    extra=int(a)+int(b);
    needs[j][cnt]={a?r.a:r.b,r.b};
    if(extra>budget)continue;
   }
   minv=min(minv,extra);cost[j][cnt]=extra;choice[j][cnt++]=v;
  }
  if(!cnt)return 0;
  if(cnt<size){size=cnt;copy_n(choice[j],cnt,best);}
  if(!local){if(budget>=2)break;continue;}
  len[j]=cnt;mincost[j]=minv;
  load+=minv;
  if(load>3*budget){forced++;return 0;}
  if(minv){repair[nr]=c;lower[nr++]=minv;}
 }
 if(local&&nr){
  // A private even check needs another future bit in its own neighborhood.
  // Count the union of disjoint two-step repair regions, not all demands twice.
  if(mode>=3&&nr>1&&budget<=3){
   U used[MAXB]={};int needed=0;
   for(int i=0;i<nr;i++){
    U *r=region[repair[i]]; bool meet=false;
    for(int b=0;b<(n+63)/64;b++)if(r[b]&used[b]){meet=true;break;}
    if(!meet){
     needed+=lower[i];if(needed>budget){reachCuts++;return 0;}
     for(int b=0;b<(n+63)/64;b++)used[b]|=r[b];
    }
   }
  }
  // A compulsory repair e costs 6/m(e) if no extra qubit can repair
  // more than m(e) private checks at its phase. Distinct row types
  // count at most once per qubit. Then refine with exact incidences.
  if(mode>=4 && load>budget){
   Phase hit[3]={};
   for(int j=0;j<k;j++)for(int i=0;i<len[j];i++)if(cost[j][i]){
    auto r=needs[j][i];hit[rowType[r.a]]|=zone[r.a];
    if(cost[j][i]==2)hit[rowType[r.b]]|=zone[r.b];
   }
   Phase twice=(hit[0]&hit[1])|(hit[0]&hit[2])|(hit[1]&hit[2]);
   Phase thrice=hit[0]&hit[1]&hit[2];
   // Preserve both passes and their tie breaking. Cache the charges
   // of the two private endpoints, avoiding a second incidence scan.
   Pair caps[64][8];
   auto bound=[&](int e)->uint16_t{
    return 1+int(bool(zone[e]&twice))+int(bool(zone[e]&thrice));
   };
   int previous=0;
   for(int pass=0;pass<=(mode>=5);pass++){
    int sum=0,tail=previous;
    for(int j=0;j<k;j++){
     if(pass)tail-=mincost[j];
     int mn=13;
     for(int i=0;i<len[j];i++){
      int z=cost[j][i];
      if(z){
       auto r=needs[j][i];
       if(!pass){
        auto a=bound(r.a);uint16_t b=z==2?bound(r.b):0;
        caps[j][i]={a,b};
        z=6/a+(b?6/b:0);
       }else{
        auto b=caps[j][i];int v=choice[j][i];
        z=price(r.a,v,b.a);
        if(b.b)z+=price(r.b,v,b.b);
       }
       cost[j][i]=z;
      }
      mn=min(mn,z);
     }
     if(mn>12)mn=1000;
     mincost[j]=mn;sum+=mn;
     if(sum+tail>6*budget){if(pass)geomCuts++;else phaseCuts++;return 0;}
    }
    previous=sum;
    for(int j=0;j<k;j++){
     int tmp[8],sz=0;
     for(int i=0;i<len[j];i++)if(sum-mincost[j]+cost[j][i]<=6*budget)tmp[sz++]=choice[j][i];
     if(sz<size){size=sz;copy_n(tmp,sz,best);}
     (pass?geomRemoved:phaseRemoved)+=len[j]-sz;
    }
   }
  }else if(load+2>3*budget){
   for(int j=0;j<k;j++){
    int tmp[8],sz=0;
    for(int i=0;i<len[j];i++)if(load-mincost[j]+cost[j][i]<=3*budget)tmp[sz++]=choice[j][i];
    if(sz<size){size=sz;copy_n(tmp,sz,best);}
   }
  }
 }
 return size;
}
// Optional lower bound at owned subtrees. All partition choices are unchanged.
#ifndef MP_START
#define MP_START (w==42?13:12)
#endif
#ifndef MP_DEPTH
#define MP_DEPTH 2
#endif
#ifndef MP_IT
#define MP_IT 32
#endif
#ifndef MP_END
#define MP_END (w==42?16:(w==40?15:14))
#endif
#ifndef MP_FILTER
#define MP_FILTER 1
#endif
namespace mp {
constexpr int N=3880,M=1455,K=8,D=12288;
using V=long long;
U calls,stopped,sweeps,removed;
struct Vertex{int n;int idx[3];};
struct Workspace{
 bool used[N];
 int level[M],z[M*K],edges[N][3];
 int rows[M],variables[N];
 Vertex blocks[N];int nrows,nvars,nblocks;
 static constexpr int large=100000000;
 bool init(int depth){
  fill_n(used,N,false);fill_n(level,M,100);
  nrows=nvars=nblocks=0;

  for(int e=0;e<M;e++)if(odd[e]){level[e]=0;rows[nrows++]=e;}
  for(int l=0;l<nrows;l++){
   int e=rows[l],available=0;fill_n(z+K*e,K,large);
   for(int v:row[e])if(legal(v)){
    available++;
    if(!used[v]){used[v]=true;variables[nvars++]=v;}
    if(level[e]<depth)for(int j:edges[v])if(level[j/K]==100){
     level[j/K]=level[e]+1;rows[nrows++]=j/K;
    }
   }
   // Empty even rows cost zero. Defer infeasible empty odd rows to DFS.
   if(!available && odd[e])return false;
  }
  for(int i=0;i<nvars;i++){
   int v=variables[i];Vertex &b=blocks[nblocks];b.n=0;int low=100,mul=0;
   for(int j:edges[v])if(level[j/K]<=depth){
    b.idx[b.n++]=j;low=min(low,level[j/K]);
   }
   for(int k=0;k<b.n;k++)mul+=level[b.idx[k]/K]==low;
   for(int k=0;k<b.n;k++){int j=b.idx[k];z[j]=level[j/K]==low?D/mul:0;}
   nblocks+=b.n>1;
  }
  return true;
 }
 inline int message(int j,bool filter=false)const{
  int e=j/K,lo=large,neg=odd[e];
  for(int b=K*e;b<K*(e+1);b++)if(b!=j){
   int q=z[b];lo=min(lo,abs(q));neg^=q<0;
  }
  if(lo==large){
   // In a singleton, odd parity already forces one, giving zero excess.
   // Even parity makes one infeasible. Any finite penalty then lower-bounds infinity.
   if(filter)return neg ? -z[j] : 61*D-z[j];
   // Use a bounded suggestion only for redistribution. The row minimum
   // and conditional penalty are recomputed separately before pruning.
   lo=2*D;
  }
  return neg?-lo:lo;
 }
 inline void balance(const Vertex &b){
  int a[3],s=D;
  for(int i=0;i<b.n;i++){a[i]=message(b.idx[i]);s+=a[i];}
  int q=s/b.n,r=s%b.n;if(r<0){--q;r+=b.n;}
  for(int i=0;i<b.n;i++){
   int y=q+(i<r)-a[i];check(-large/4<y&&y<large/4);
   z[b.idx[i]]=y;
  }
 }
 V value()const{
  V s=0;
  for(int l=0;l<nrows;l++){
   int e=rows[l],lo=large,neg=odd[e];
   for(int j=K*e;j<K*(e+1);j++){
    int q=z[j];s+=min(q,0);neg^=q<0;lo=min(lo,abs(q));
   }
   if(neg)s+=lo;
  }
  return s;
 }

 void prepare(){
  for(int v=0;v<n;v++)for(int i=0;i<3;i++)
   edges[v][i]=8*adj[v][i]+__builtin_ctz(bitAt[v][i]);
 }
 // A branch fixing a point to one must pay the nonnegative excess
 // over each touched row's unconstrained minimum.
 V excess(int v) const{
  V a=0;
  for(int j:edges[v])if(level[j/K]<=MP_DEPTH)a+=max(0,z[j]+message(j,true));
  return a;
 }
 int test(int d,int *best,int sz){
  if(!init(MP_DEPTH))return sz;
  calls++;
  V cap=V(w-d)*D,lb=value();
  for(int t=0;t<MP_IT && lb<=cap;t++){
   for(int i=nblocks-1;i>=0;i--)balance(blocks[i]);
   lb=value();sweeps++;
  }
  if(lb>cap){stopped++;return 0;}
#if MP_FILTER
  // Replace the current branching set only by a smaller necessary set.
  int len=0;
  for(int i=0;i<sz;i++)if(excess(best[i])<=cap-lb)best[len++]=best[i];
  removed+=sz-len;sz=len;
  for(int j=0;j<nrows && sz>0 && odd[rows[j]];j++){
   int cand[8],k=0;
   for(int v:row[rows[j]])if(legal(v)&&excess(v)<=cap-lb){
    cand[k++]=v;if(k>=sz)break;
   }
   if(k<sz){removed+=sz-k;sz=k;copy_n(cand,sz,best);}
  }
#endif
  return sz;
 }
} engine;
}
bool dfs(int d,U slots){
 if(d==depth){if((fr++%parts)!=shard)return false;owned++;}
 nodes++;
 if(!countOdd){
  closures++;
  if(independent(chosen,d)){ans=d;copy_n(chosen,d,answer);return true;}
  return false;
 }
 int best[8];int size=options(d,slots,best);
 if(size && d>=depth && d>=MP_START && d<=MP_END && mode==5)
  size=mp::engine.test(d,best,size);
 for(int j=0;j<size;j++){
  int v=best[j];block(v);
  if(nt&&!target[v])continue;
  chosen[d]=v;flip(v,1);
  bool found=dfs(d+1,slots^(U(1)<<high(slots&mask[v])));
  flip(v,-1);
  if(found)return true;
  if(nt)break;
 }
 for(int j=0;j<size;j++)releasePoint(best[j]);
 return false;
}
void setup(int q){
 // The anchor occupies the final position of the normalized cyclic order.
 for(int v=0;v<n;v++){
  int delta=(order0[v]-order0[q]+n)%n;
  int a=mode!=1?w:(!delta?w:w*delta/n);
  deadline[v]=a;mask[v]=low(a);
  forbid[v]=!a||v==q||(mode>=2&&orbit[v]<orbit[q]);
 }
 for(int c=0;c<m;c++){
  avail[c]=0;
  for(int i=0;i<8;i++)if(!forbid[row[c][i]])avail[c]|=1u<<i;
  int hi=0;for(int v:row[c])if(v!=q)hi=max(hi,deadline[v]);
  lastslot[c]=hi;perm[c]=c;
 }
 sort(perm,perm+m,[](int i,int j){return lastslot[i]!=lastslot[j]?lastslot[i]<lastslot[j]:i<j;});
 for(int j=0;j<m;j++)ridx[perm[j]]=j;
}
int main(){
 auto start=chrono::steady_clock::now();
 try{
  cin>>n>>p>>w>>mode>>shard>>parts>>depth>>nt;
  check(cin&&n>0&&n<=NMAX&&n%8==0&&p>0&&n%p==0&&w>=2&&w<=60&&
        parts>=1&&shard>=0&&shard<parts&&depth>=2&&depth<=w&&(mode>=0&&mode<=5)&&nt>=0&&nt<=w);
  m=n/8*3;B=n/p;basis.resize(n);
  vector<int>inverse(n,-1);
  for(int q=0;q<n;q++){int t;cin>>t;check(cin&&t>=0&&t<n&&inverse[t]<0);inverse[t]=q;order0[q]=t;}
  for(int side=0;side<2;side++)for(int j=0;j<m;j++){
   Row &r=side?gen[j]:row[j];
   for(int &q:r){cin>>q;check(cin&&0<=q&&q<n);
    int &k=side?gdeg[q]:deg[q];check(k<3);
    (side?opp[q]:adj[q])[k++]=j;
   }
   auto t=r;sort(t.begin(),t.end());check(adjacent_find(t.begin(),t.end())==t.end());
   if(side)independent(r.data(),8,true);
  }
  for(int q=0;q<n;q++)check(deg[q]==3&&gdeg[q]==3);
  for(int c=0;c<m;c++)for(int j=0;j<8;j++){
   int v=row[c][j],k=0;
   for(int t=0;t<3;t++)if(adj[v][t]==c)bitAt[v][t]=uint8_t(1u<<j);
   uint16_t x[2];
   for(int e:adj[v])if(e!=c){check(k<2);x[k++]=uint16_t(e);}
   check(k==2);other[c][j]={x[0],x[1]};
  }
  // Check the common phase translation, commutation and the absence of 4-cycles.
  for(int side=0;side<2;side++)for(int j=0;j<m;j++){
   Row r=(side?gen:row)[j];
   for(int &v:r)v=inverse[(order0[v]+B)%n];
   int a=r[0];sort(r.begin(),r.end());bool ok=false;
   for(int i:(side?opp:adj)[a]){Row z=(side?gen:row)[i];sort(z.begin(),z.end());if(z==r)ok=true;}
   check(ok);
  }
  for(int c=0;c<m;c++){
   vector<int> seen(m),par(m);
   for(int v:row[c]){
    for(int e:adj[v])if(e!=c)check(!seen[e]++);
    for(int e:opp[v])par[e]^=1;
   }
   check(count(par.begin(),par.end(),1)==0);
  }
  if(mode>=4){
   check(p<=128);
   for(int c=0;c<m;c++)rowType[c]=c/(m/3);
   for(int v=0;v<n;v++){
    qphase[v]=Phase(1)<<(order0[v]/B);
    int flags=0;
    for(int e:adj[v]){flags|=1<<rowType[e];zone[e]|=qphase[v];}
    check(flags==7);
   }
  }
  int num=B;
  if(mode>=2){
   cin>>num;check(num>0&&num<=B);
   vector<int> g(n,-1);iota(orbit,orbit+n,0);
   auto find=[&](int x){while(orbit[x]!=x)x=orbit[x];return x;};
   for(int v=0;v<n;v++){
    int y;cin>>y;check(cin&&y>=0&&y<n);g[v]=y;
    for(int z:{y,inverse[(order0[v]+B)%n]}){
     int a=find(v),b=find(z);orbit[max(a,b)]=min(a,b);
    }
   }
   auto sorted=g;sort(sorted.begin(),sorted.end());
   int idx=0;
   for(int v=0;v<n;v++){check(sorted[v]==v);orbit[v]=find(v);if(orbit[v]==v)ord[idx++]=v;}
   check(idx==num);
   for(int side=0;side<2;side++)for(int i=0;i<m;i++){
    Row r=(side?gen:row)[i];for(int &v:r)v=g[v];int a=r[0];sort(r.begin(),r.end());bool ok=false;
    for(int j:(side?opp:adj)[a]){Row t=(side?gen:row)[j];sort(t.begin(),t.end());if(r==t)ok=true;}
    check(ok);
   }
   for(int c=0;c<m;c++)for(int v:row[c])for(int e:adj[v])if(e!=c)for(int q:row[e])if(v!=q)
    region[c][order0[q]/64]|=U(1)<<(order0[q]%64);
  }
  check(n==mp::N && m==mp::M && mode==5);
  mp::engine.prepare();
  int trace=-1;
  for(int j=0;j<nt;j++){int v;cin>>v;check(cin&&v>=0&&v<n&&!target[v]);target[v]=true;if(!j)trace=v;}
  string extra;check(!(cin>>extra));
  if(nt)check(parts==1&&trace>=0&&(mode>=2?orbit[trace]==trace:order0[trace]<B));
  for(int r=0;r<num;r++){
   int q=mode>=2?ord[r]:inverse[r];if(nt&&q!=trace)continue;
   roots++;setup(q);chosen[0]=q;flip(q,1);
   bool found=dfs(1,low(w-1));flip(q,-1);
   if(found)break;
  }
  if(nt)check(ans>0&&ans<=nt);
  cout<<"{\"status\":\""<<(ans?"witness":nt?"trace_failed":parts==1?"excluded":"partition_complete")
      <<"\",\"roots\":"<<roots<<",\"nodes\":"<<nodes<<",\"frontier\":"<<fr<<",\"owned\":"<<owned
      <<",\"mp_calls\":"<<mp::calls<<",\"mp_cut\":"<<mp::stopped<<",\"mp_removed\":"<<mp::removed<<",\"mp_sweeps\":"<<mp::sweeps<<",\"local_pack\":"<<prLocal<<",\"private\":"<<forced<<",\"reach\":"<<reachCuts<<",\"phase_cuts\":"<<phaseCuts<<",\"phase_choices\":"<<phaseRemoved<<",\"geometry_cuts\":"<<geomCuts<<",\"geometry_choices\":"<<geomRemoved<<",\"blocked_slots\":"<<prCapacity<<",\"closures\":"<<closures
      <<",\"elapsed\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"support\":[";
  for(int i=0;i<ans;i++)cout<<(i?",":"")<<answer[i];
  cout<<"]}"<<endl;
 }catch(const exception&e){cerr<<e.what()<<endl;return 2;}
}
