#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
int n,m,ng,nr,W,delta,nw,root; double budget;
vector<vector<int>> checks,cols; vector<vector<uint64_t>> echelon;
vector<int> roots,S,solution; vector<unsigned char> selected,forbidden,syndrome;
vector<uint64_t> mark; uint64_t epoch=0,nodes=0,leaves=0; bool timedout=false;
vector<uint64_t> unsat_words; int unsat_count=0;
chrono::steady_clock::time_point started;
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-started).count();}
bool bit(const vector<uint64_t>&v,int p){return (v[p/64]>>(p%64))&1;}
void add_basis(vector<uint64_t> v){
 for(int p=n-1;p>=0;p--)if(bit(v,p)){
  if(echelon[p].empty()){echelon[p]=v;return;}
  for(int j=0;j<nw;j++)v[j]^=echelon[p][j];
 }
}
bool stabilizer(){
 vector<uint64_t> v(nw);for(int x:S)v[x/64]^=1ULL<<(x%64);
 for(int p=n-1;p>=0;p--)if(bit(v,p)){
  if(echelon[p].empty())return false;
  for(int j=0;j<nw;j++)v[j]^=echelon[p][j];
 }return true;
}
void toggle(int v){for(int c:cols[v]){syndrome[c]^=1;unsat_count+=syndrome[c]?1:-1;unsat_words[c/64]^=1ULL<<(c%64);}}
bool dfs(){
 nodes++;if((nodes&65535)==0 && budget>0 && elapsed()>budget){timedout=true;return false;}
 int unsat=unsat_count;
 if(!unsat){leaves++;if(!stabilizer()){solution=S;return true;}return false;}
 int rem=W-int(S.size()); if(rem<=0 || (unsat+delta-1)/delta>rem)return false;
 int best[64],smallest=n+1,disjoint=0; epoch++;
 for(int cw=0;cw<int(unsat_words.size());cw++){uint64_t word=unsat_words[cw];while(word){
  int c=cw*64+__builtin_ctzll(word);word&=word-1;
  int avail[64],na=0;
  for(int v:checks[c])if(v>root && !selected[v] && !forbidden[v])avail[na++]=v;
  if(!na)return false;
  if(na<smallest){smallest=na;copy(avail,avail+na,best);}
  bool overlaps=false;for(int j=0;j<na;j++)if(mark[avail[j]]==epoch){overlaps=true;break;}
  if(!overlaps){for(int j=0;j<na;j++)mark[avail[j]]=epoch;if(++disjoint>rem)return false;}
 }}
 for(int j=0;j<smallest;j++){int v=best[j];
  selected[v]=1;S.push_back(v);toggle(v);
  bool found=dfs();toggle(v);S.pop_back();selected[v]=0;
  if(found||timedout){for(int i=0;i<j;i++)forbidden[best[i]]=0;return found;}
  forbidden[v]=1;
 }
 for(int j=0;j<smallest;j++)forbidden[best[j]]=0;return false;
}
int main(){
 cin>>n>>m>>ng>>nr>>W>>budget;nw=(n+63)/64;
 checks.resize(m);cols.resize(n);echelon.resize(n);
 for(int r=0;r<m;r++){int k;cin>>k;if(k>64){cerr<<"row weight exceeds implementation limit";return 2;}while(k--){int v;cin>>v;checks[r].push_back(v);cols[v].push_back(r);}}
 for(int r=0;r<ng;r++){int k;cin>>k;vector<uint64_t>v(nw);while(k--){int j;cin>>j;v[j/64]^=1ULL<<(j%64);}add_basis(v);}
 roots.resize(nr);for(int&i:roots)cin>>i;
 for(auto &c:cols)delta=max(delta,int(c.size()));delta=max(delta,1);
 selected.resize(n);forbidden.resize(n);syndrome.resize(m);mark.resize(n);
 unsat_words.resize((m+63)/64);
 started=chrono::steady_clock::now();int completed=0;
 for(int r:roots){root=r;selected[r]=1;S.push_back(r);toggle(r);bool found=dfs();toggle(r);S.clear();selected[r]=0;
  if(found||timedout)break;completed++;
 }
 cout<<"{\"status\":\""<<(!solution.empty()?"witness":timedout?"timeout":"complete_none")<<"\",\"weight_limit\":"<<W<<",\"completed_roots\":"<<completed<<",\"total_roots\":"<<nr<<",\"nodes\":"<<nodes<<",\"zero_syndrome_leaves\":"<<leaves<<",\"seconds\":"<<elapsed()<<",\"witness\":[";
 for(int i=0;i<int(solution.size());i++){if(i)cout<<",";cout<<solution[i];}cout<<"]}"<<endl;
}
