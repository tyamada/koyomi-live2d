#include <algorithm>
#include <vector>
#include <cmath>
using namespace std;
struct V{
 double x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(double k)const{return{x*k,y*k,z*k};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct T{V a[3],b[3];};
V mid(T t,int i){return (t.a[i]+t.b[i])*.5;}
bool apart(T p,T q,int d=0){
 V u[3],v[3];
 for(int i=0;i<3;i++){
  u[i]=mid(p,(i+1)%3)-mid(p,i);v[i]=mid(q,(i+1)%3)-mid(q,i);
 }
 auto test=[&](V n){
  double tol=1e-9*sqrt(n.dot(n));
  if(!tol)return false;
  if(n.dot(q.a[0]-p.a[0])<0)n=n*(-1);
  for(int i=0;i<3;i++)for(int j=0;j<3;j++)
   if(n.dot(q.a[j]-p.a[i])<=tol||n.dot(q.b[j]-p.b[i])<=tol)return false;
  return true;
 };
 V A=u[0].cross(u[1]),B=v[0].cross(v[1]);
 if(test(A)||test(B))return true;
 for(auto x:u)for(auto y:v)if(test(x.cross(y)))return true;
 for(auto x:u)if(test(A.cross(x))||test(B.cross(x)))return true;
 for(auto y:v)if(test(A.cross(y))||test(B.cross(y)))return true;
 V delta=mid(q,0)-mid(p,0);if(test(delta))return true;
 for(auto x:u)if(test(x)||test(x.cross(delta).cross(x)))return true;
 for(auto y:v)if(test(y)||test(y.cross(delta).cross(y)))return true;
 if(d>=13)return false;
 T r=p,s=q;
 for(int i=0;i<3;i++){r.b[i]=p.a[i]=mid(p,i);s.b[i]=q.a[i]=mid(q,i);}
 return apart(r,s,d+1)&&apart(p,q,d+1);
}
struct Box{double x,X,y,Y,z,Z;int i;};
// A persistent transverse cut witnesses contact throughout the interval.
// The four Bernstein coefficients of each signed volume must agree.
struct P {V a,b;};
int orient(P o,P p,P q,P r){
 V x=p.a-o.a,y=q.a-o.a,z=r.a-o.a,u=p.b-o.b,v=q.b-o.b,w=r.b-o.b;
 V a=x.cross(y),b=u.cross(v),c=x.cross(v)+u.cross(y);
 double l=a.dot(z),m=a.dot(w)+c.dot(z),n=b.dot(z)+c.dot(w),h=b.dot(w);
 return min({l,m,n,h})>1e-9?1:max({l,m,n,h})<-1e-9?-1:0;
}
bool attached(T p,T q){
 P a{q.a[0],q.b[0]},b{q.a[1],q.b[1]},c{q.a[2],q.b[2]};
 for(int i=0;i<3;i++){
  int j=(i+1)%3;
  P x{p.a[i],p.b[i]},y{p.a[j],p.b[j]};
  if(orient(a,b,c,x)*orient(a,b,c,y)!=-1)continue;
  int h=orient(x,y,a,b);
  if(h&&h==orient(x,y,b,c)&&h==orient(x,y,c,a))return true;
 }
 return false;
}
extern "C" int scan(V*a,V*b,int*idx,int*part,int n,int*counts,int*proof){
 vector<Box> boxes;
 vector<T> ts(n);int bad=0;
 for(int i=0;i<n;i++){
  T&p=ts[i];Box h{1e8,-1e8,1e8,-1e8,1e8,-1e8,i};
  for(int k=0;k<3;k++){
   int j=idx[i*3+k];p.a[k]=a[j];p.b[k]=b[j];
   for(V v:{a[j],b[j]}){h.x=min(h.x,v.x);h.X=max(h.X,v.x);h.y=min(h.y,v.y);h.Y=max(h.Y,v.y);h.z=min(h.z,v.z);h.Z=max(h.Z,v.z);}
  }
  boxes.push_back(h);
  V x=p.a[1]-p.a[0],y=p.a[2]-p.a[0],u=p.b[1]-p.b[0],v=p.b[2]-p.b[0],normal=x.cross(y);
  if(min({normal.dot(normal),normal.dot(u.cross(v)),normal.dot(x.cross(v)+u.cross(y))})<=1e-12)bad++;
 }
 sort(boxes.begin(),boxes.end(),[](Box a,Box b){return a.y<b.y;});
 for(int l=0;l<n;l++)for(int r=l+1;r<n;r++){
  auto h=boxes[l],g=boxes[r];if(g.y>h.Y)break;
  if(h.X<g.x||g.X<h.x||h.Z<g.z||g.Z<h.z)continue;
  int i=h.i,j=g.i,k=min(part[i],part[j])*32+max(part[i],part[j]);
  T p=ts[i],q=ts[j];int common=0,ip=0,iq=0;
  if(part[i]==part[j])for(int m=0;m<3;m++)for(int z=0;z<3;z++)
   if(idx[3*i+m]==idx[3*j+z]){common++;ip=m;iq=z;}
  if(common==1){
   T e=p,f=q;
   e.a[ip]=p.a[(ip+1)%3];e.b[ip]=p.b[(ip+1)%3];
   f.a[iq]=q.a[(iq+1)%3];f.b[iq]=q.b[(iq+1)%3];
   if(apart(e,q)&&apart(p,f))continue;
  }else if(common==2){
   // In either coplanar overlap at least one apex-to-edge segment
   // reaches the opposite boundary away from its shared endpoint.
   int m=0,z=0;
   for(int x=0;x<3;x++){m+=idx[3*i+x]==idx[3*j+iq]?0:x;z+=idx[3*j+x]==idx[3*i+ip]?0:x;}
   for(int x=0;x<3;x++)for(int y=0;y<3;y++)
    if(x!=ip&&idx[3*i+x]==idx[3*j+y]){m-=x;z-=y;}
   auto edge=[](T t,int cut){t.a[cut]=t.a[(cut+1)%3];t.b[cut]=t.b[(cut+1)%3];return t;};
   if(apart(edge(p,ip),edge(q,3-iq-z))&&apart(edge(p,3-ip-m),edge(q,iq)))continue;
  }else if(apart(p,q))continue;
  counts[k]++;
  if(!proof[k] && (attached(p,q)||attached(q,p)))proof[k]=1;
 }
 return bad;
}
