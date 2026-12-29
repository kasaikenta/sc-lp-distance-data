// Exhaustive small logical search on a tail-biting two-sheet PP code.
#include <algorithm>
#include <array>
#include <iostream>
#include <fstream>
#include <vector>
#include <bitset>
#include <chrono>
#include <cstdint>
using namespace std;
constexpr int P=2081,N=P*20,M=P*8;
using Vec=bitset<N>;
int E[8][10],B[8][10],lo[10],off[4]={0,0,-17,-27};
array<int,4> H[N],G[N];
array<int,10> rows[M];
int timeq[N],piv[N];
vector<Vec> basis;
int mod(int a){return (a%P+P)%P;}
int idx(int c,int t,int s){return mod(t)*20+c*2+s;}
void setup(){
 istream &f=cin;
 for(auto &r:E)for(auto &x:r) f>>x;
 for(auto &r:B)for(auto &x:r) f>>x;
 if(!f)abort();
 for(int c=0;c<10;c++){
  int m=1000,mx=-1000;
  for(int i=0;i<4;i++){int x=E[i][c]+off[i];m=min(m,x);mx=max(mx,x);}
  if(mx-m>51)abort();
  lo[c]=m;
  for(int t=0;t<P;t++)for(int s=0;s<2;s++){
   int q=idx(c,t,s);
   timeq[q]=mod(t+m)*10+c;
   for(int i=0;i<8;i++){
    int r=8*mod(t+E[i][c]+off[i%4])+2*(i%4)+(s^B[i][c]);
    if(i<4){H[q][i]=r;rows[r][c]=q;}
    else G[q][i-4]=r;
   }
  }
 }
}
bool reducev(Vec &x,bool add){
 // Scan using _Find_first equivalent via increasing pivot index.
 for(int i=0;i<N;i++)if(x[i]){
  if(piv[i])x^=basis[piv[i]-1];
  else {if(add){basis.push_back(x);piv[i]=basis.size();}return true;}
 }
 return false;
}
void build(){
 for(int i=4;i<8;i++)for(int t=0;t<P;t++)for(int s=0;s<2;s++){
  Vec v;
  for(int c=0;c<10;c++)v[idx(c,t-E[i][c],s^B[i][c])]=1;
  reducev(v,true);
 }
}
struct Pair{uint16_t a,b,q;};
struct State{Pair e[4096];int n=0;};
State st[48];
int odds[200],pos[M],sw=0;
unsigned char blockq[N],over[M],odd[M],used[M];
int pathq[48],W,root;
long long nodes=0,closed=0,cap;
bool halted=false;
void flip(int q,int d){
 for(int a:H[q]){
  if(odd[a]){int b=odds[--sw];odds[pos[a]]=b;pos[b]=pos[a];}
  else {pos[a]=sw;odds[sw++]=a;}
  odd[a]^=1;
 }
 for(int a:G[q])over[a]+=d;
}
bool legal(int q){
 auto a=G[q];return max(max(over[a[0]],over[a[1]]),max(over[a[2]],over[a[3]]))<5;
}
void extend(int d,int q){
 State &old=st[d-1],&now=st[d]; int n=0;
 for(int i=0;i<old.n;i++){
  auto x=old.e[i];now.e[n]=x;n+=odd[x.a]&odd[x.b]&(1-blockq[x.q]);
 }
 for(int a:H[q])if(odd[a])for(int v:rows[a])if(!blockq[v]){
  for(int b:H[v])if(b!=a && odd[b])now.e[n++]={(uint16_t)a,(uint16_t)b,(uint16_t)v};
 }
 now.n=n;
}
int shard=0,parts=1,frontier=0;
int part2=0,parts2=1;long long second=0,before=0;
void dfs(int d){
 if(d==(W==26?9:10) && frontier++%parts!=shard)return;
 if(d==15 && second++%parts2!=part2)return;
 before+=d<15;
 if(++nodes>cap){halted=true;return;}
 if(!sw){
  cerr<<"CLOSURE ";for(int i=0;i<d;i++)cerr<<pathq[i]<<" ";cerr<<endl;exit(2);
 }
 int rem=W-d;
 if(sw>4*rem)return;
 auto &a=st[d];int excess=sw-rem;
 if(a.n<excess)return;
 int list[12],n=0;
 if(excess>0){
  // Delete a vertex of degree >=2 up to excess-1 times. Remaining edges must
  // include a selected qubit even if excess-1-h edges are omitted after h deletions.
  int cnt=a.n;Pair tmp[4096],*e=a.e;
  while(excess>1){
   int u=-1,i=0;
   for(;i<cnt;i++){
    if(used[e[i].a]){u=e[i].a;break;}
    if(used[e[i].b]){u=e[i].b;break;}
    used[e[i].a]=used[e[i].b]=1;
   }
   for(int j=0;j<i;j++)used[e[j].a]=used[e[j].b]=0;
   if(u<0)break;
   int k=0;
   for(int j=0;j<cnt;j++){auto x=e[j];tmp[k]=x;k+=(x.a!=u)&(x.b!=u);}
   cnt=k;e=tmp;--excess;
   if(cnt<excess)return;
  }
  if(cnt-excess+1<9){
   for(int j=0;j<=cnt-excess;j++)list[n++]=e[j].q;
   if(!n)return;
  }
 }
 if(!n){
  int best=999999,c=-1;
  for(int i=0;i<sw;i++){
   int b=odds[i];int k=0;for(int x:rows[b])k+=blockq[x];
   int score=(10-k)*M+b;
   if(score<best){best=score;c=b;}
  }
  for(int x:rows[c])if(!blockq[x])list[n++]=x;
 }
 int cnt=0;
 for(int i=0;i<n;i++){
  int q=list[i];
  if(blockq[q]||!legal(q))continue;
  list[cnt++]=q;blockq[q]=1;pathq[d]=q;flip(q,1);
  if(sw<=4*(rem-1)){extend(d+1,q);dfs(d+1);}
  flip(q,-1);
  if(halted)break;
 }
 for(int i=0;i<cnt;i++)blockq[list[i]]=0;
}
int main(){
 int g,first,last;
 while(cin>>W>>g>>first>>last>>shard>>parts>>cap>>part2>>parts2){
  if(W>44||W<2||first<0||last>10||first>=last||parts2<1||part2<0||part2>=parts2||parts<1||shard<0||shard>=parts)abort();
  setup();
  for(root=first;root<last;root++){
   int q=idx(root,-lo[root],0);
   for(int i=0;i<N;i++)blockq[i]=timeq[i]<root||timeq[i]>=10*2000;
   blockq[q]=1;pathq[0]=q;flip(q,1);extend(1,q);
   nodes=0;frontier=0;second=0;before=0;halted=false;dfs(1);flip(q,-1);if(sw)abort();
   cout<<nodes<<" "<<frontier<<" "<<halted<<" "<<second<<" "<<before<<" ";
  }
  cout<<endl;
 }
}
