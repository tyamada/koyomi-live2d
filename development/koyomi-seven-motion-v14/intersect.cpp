// Sweep projected boxes; separating axes for disjoint triangles, including coplanar edges.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct V{
 double x,y,z;
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 double len()const{return sqrt(dot(*this));}
};
struct Tri{
 int id[3]; V p[3],e[3],n,lo,hi;
};
bool overlaps(const Tri&a,const Tri&b){
 int match=0,i0=-1,i1=-1;
 for(int i=0;i<3;i++)for(int j=0;j<3;j++)if(a.id[i]==b.id[j]){match++;i0=i;i1=j;}
 if(match==3)return true;
 if(match==2){
  // Opposite orientations are required on the common edge. A flat fold doubles back.
  return a.n.dot(b.n)<0&&a.n.cross(b.n).len()<1e-11*a.n.len()*b.n.len();
 }
 auto separate=[&](V axis){
  double scale=axis.len(); if(scale<1e-18)return false;
  double l=1e100,r=-l,m=l,n=r;
  for(int i=0;i<3;i++){
   double x=axis.dot(a.p[i]-a.p[0]),y=axis.dot(b.p[i]-a.p[0]);
   l=min(l,x);r=max(r,x);m=min(m,y);n=max(n,y);
  }
  return max(l-n,m-r)>scale*1e-10;
 };
 if(match==1){
  // Only a shared point is allowed. A further contact reaches at least one opposite edge.
  auto edge=[](const Tri&t,int k){
   Tri q=t;
   q.p[k]=q.p[(k+1)%3];
   for(int i=0;i<3;i++){q.e[i]=q.p[(i+1)%3]-q.p[i];q.id[i]=-1;}
   q.n={0,0,0};return q;
  };
  return overlaps(edge(a,i0),b)||overlaps(a,edge(b,i1));
 }
 if(separate(a.n)||separate(b.n))return false;
 for(V u:a.e)for(V v:b.e)if(separate(u.cross(v)))return false;
 for(V u:a.e)if(separate(u.cross(b.n))||separate(u.cross(a.n)))return false;
 for(V v:b.e)if(separate(v.cross(a.n))||separate(v.cross(b.n)))return false;
 return true;
}
extern "C" int inspect(const V* p,const int* f,int N){
 vector<Tri> T(N);
 for(auto &a:T){
  for(int i=0;i<3;i++){a.id[i]=*f++;a.p[i]=p[a.id[i]];}
  a.lo=a.hi=a.p[0];
  for(int i=0;i<3;i++){
   V v=a.p[i];a.e[i]=a.p[(i+1)%3]-v;
   a.lo={min(a.lo.x,v.x),min(a.lo.y,v.y),min(a.lo.z,v.z)};
   a.hi={max(a.hi.x,v.x),max(a.hi.y,v.y),max(a.hi.z,v.z)};
  }
  a.n=a.e[0].cross(a.e[1]);
 }
 sort(T.begin(),T.end(),[](const Tri&a,const Tri&b){return a.lo.y<b.lo.y;});
 int bad=0;
 for(int i=0;i<N;i++){
  auto&a=T[i];
  for(int j=i+1;j<N&&T[j].lo.y<=a.hi.y;j++){
   auto&b=T[j];
   if(a.lo.x>b.hi.x||a.hi.x<b.lo.x||a.lo.z>b.hi.z||a.hi.z<b.lo.z)continue;
   bad+=overlaps(a,b);
  }
 }
 return bad;
}
