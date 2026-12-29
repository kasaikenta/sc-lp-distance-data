// Sequential controlled comparison on the (4,10) code. Zero X syndrome, Z support.
// Build with c++ -std=c++17 -O3 comparison.cpp -o compare
#include <array>
#include <algorithm>
#include <cassert>
#include <ctime>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
constexpr int P=199,N=3980,M=1592;
array<array<int,10>,M> H;
array<array<int,4>,N> A,B;
int start_at[N],cap[N],deadline_[M],budget[41],zcount[M],stamp[N],serial;
int ord[M],row_order[M],blocked[N],mode,W;
unsigned long long odd[25],nodes,roots;
bool legal(int q){
 if(blocked[q])return false;
 for(int r:B[q])if(zcount[r]>=5)return false;
 if(mode>=3)for(int k=cap[q];k<=W;k++)if(!budget[k])return false;
 return true;
}
int count_odd;
void toggle(int q,int sign){
 for(int r:A[q]){
  int x=row_order[r];auto mask=1ULL<<(x%64);auto &v=odd[x/64];
  count_odd+=(v&mask)?-1:1;v^=mask;
 }
 for(int r:B[q])zcount[r]+=sign;
 if(mode>=3)for(int k=cap[q];k<=W;k++)budget[k]-=sign;
}
void dfs(int d){
 nodes++;
 if(!count_odd){cerr<<"Closure at depth "<<d<<"\n";exit(2);}
 if(count_odd>4*(W-d))return;
 int first=-1,need=0;
 if(++serial==2000000000){fill(stamp,stamp+N,0);serial=1;}
 for(int i=0;i<25;i++)for(auto bits=odd[i];bits;bits&=bits-1){
  int r=ord[i*64+__builtin_ctzll(bits)];
  if(first<0)first=r;
  if(mode<2)goto branch;
  bool disjoint=true,any=false;
  for(int q:H[r])if(!blocked[q]){
   any=true;
   if(stamp[q]==serial){disjoint=false;break;}
  }
  if(!any)return;
  if(disjoint){
   if(++need>W-d)return;
   if(mode>=4)for(int k=deadline_[r];k<=W;k++)if(need>budget[k])return;
   for(int q:H[r])if(!blocked[q])stamp[q]=serial;
  }
 }
 branch:
 int picked[10],n=0;
 for(int q:H[first])if(legal(q)){
  blocked[q]=1;picked[n++]=q;toggle(q,1);dfs(d+1);toggle(q,-1);
 }
 for(int j=0;j<n;j++)blocked[picked[j]]=0;
}
void setup(){
 for(int h=0;h<2;h++){
  ifstream in(h?"HZ-199.txt":"HX-199.txt");int deg[N]={};
  for(int r=0;r<M;r++)for(int j=0;j<10;j++){
   int q;in>>q;assert(in&&q>=0&&q<N&&deg[q]<4);
   (h?B:A)[q][deg[q]++]=r;if(!h)H[r][j]=q;
  }
  for(int d:deg)assert(d==4);
 }
 ifstream labels("coeff.txt");int h[]={0,0,-17,-27},lo[10]={};
 for(int i=0;i<4;i++)for(int c=0;c<10;c++){int e;labels>>e;assert(labels);lo[c]=min(lo[c],e+h[i]);}
 for(int q=0;q<N;q++){
  int x=start_at[q]=(q/20+lo[q%20/2]+P)%P;cap[q]=W*(x+1)/P;
  for(int r:A[q])deadline_[r]=max(deadline_[r],cap[q]);
 }
 for(int r=0;r<M;r++)ord[r]=r;
 sort(ord,ord+M,[](int r,int s){return make_pair(deadline_[r],r)<make_pair(deadline_[s],s);});
 for(int j=0;j<M;j++)row_order[ord[j]]=j;
}
void solve(){
 fill(blocked,blocked+N,0);for(int k=0;k<=W;k++)budget[k]=k;
 for(int q=0;q<N;q++)if(mode==0||start_at[q]==P-1){
  roots++;blocked[q]=1;toggle(q,1);dfs(1);toggle(q,-1);
 }
 assert(count_odd==0);
}
int main(int argc,char**argv){
 W=argc>1?atoi(argv[1]):8;int lo=argc>2?atoi(argv[2]):0,hi=argc>3?atoi(argv[3]):4;
 assert(W>=2&&W<=40&&lo>=0&&lo<=hi&&hi<=4);setup();
 cout<<"W,mode,roots,nodes,repeats,CPU_ms_per_run\n";
 for(mode=lo;mode<=hi;mode++){
  clock_t t=clock();int loops=0;unsigned long long nn=0;
  do{nodes=roots=0;solve();assert(!loops||nn==nodes);nn=nodes;loops++;}
  while(clock()-t<CLOCKS_PER_SEC/4);
  cout<<W<<","<<mode<<","<<roots<<","<<nn<<","<<loops<<","<<1000.*(clock()-t)/CLOCKS_PER_SEC/loops<<endl;
 }
}
