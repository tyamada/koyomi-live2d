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
struct T{V a[3],b[3],c[3],d[3];};
V mid(const T&t,int i){return (t.a[i]+t.b[i]+t.c[i]+t.d[i])*.25;}
bool apart(const T& p,const T& q,int d=0){
 V u[3],v[3];
 for(int i=0;i<3;i++){
  u[i]=mid(p,(i+1)%3)-mid(p,i);v[i]=mid(q,(i+1)%3)-mid(q,i);
 }
 auto test=[&](V n){
  double tol=1e-9*sqrt(n.dot(n));
  if(!tol)return false;
  if(n.dot(q.a[0]-p.a[0])<0)n=n*(-1);
  for(int i=0;i<3;i++)for(int j=0;j<3;j++)
   if(n.dot(q.a[j]-p.a[i])<=tol||n.dot(q.b[j]-p.b[i])<=tol||n.dot(q.c[j]-p.c[i])<=tol||n.dot(q.d[j]-p.d[i])<=tol)return false;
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
 T r=p,s=q,pp=p,qq=q;
 for(int i=0;i<3;i++){r.b[i]=pp.a[i]=(p.a[i]+p.b[i])*.5;s.b[i]=qq.a[i]=(q.a[i]+q.b[i])*.5;
 r.d[i]=pp.c[i]=(p.c[i]+p.d[i])*.5;s.d[i]=qq.c[i]=(q.c[i]+q.d[i])*.5;}
 return apart(r,s,d+1)&&apart(pp,qq,d+1);
}
// A strict transverse crossing at t=0 rules out interval separation.
// Ignore nearly coplanar or edge cases and keep the full subdivision there.
inline int side(V a,V b,V c,V d){
 V u=b-a,v=c-a,w=d-a;
 double h=u.cross(v).dot(w);
 double eps=1e-10*(1+sqrt(u.dot(u)*v.dot(v)*w.dot(w)));
 return h>eps?1:h< -eps?-1:0;
}
inline bool pierces(const V *p,const V *q){
 int s[3];
 for(int i=0;i<3;i++)s[i]=side(q[0],q[1],q[2],p[i]);
 for(int i=0;i<3;i++){
  int j=(i+1)%3;
  if(s[i]*s[j]!=-1)continue;
  int h=side(p[i],p[j],q[0],q[1]);
  if(h&&h==side(p[i],p[j],q[1],q[2])&&h==side(p[i],p[j],q[2],q[0]))return true;
 }
 return false;
}
struct Box{double x,X,y,Y,z,Z;int i;};
// A persistent transverse cut witnesses contact throughout the interval.
// The determinant is a convex combination of these 64 mixed products.
struct P {V a,b,c,d;};
int orient(P o,P p,P q,P r){
 int sign=0;
 for(V x:{p.a-o.a,p.b-o.b,p.c-o.c,p.d-o.d})
 for(V y:{q.a-o.a,q.b-o.b,q.c-o.c,q.d-o.d})
 for(V z:{r.a-o.a,r.b-o.b,r.c-o.c,r.d-o.d}){
  double h=x.cross(y).dot(z);
  if(fabs(h)<1e-9||h*sign<0)return 0;
  sign=h>0?1:-1;
 }
 return sign;
}
bool attached(const T& p,const T& q){
 P a{q.a[0],q.b[0],q.c[0],q.d[0]},b{q.a[1],q.b[1],q.c[1],q.d[1]},c{q.a[2],q.b[2],q.c[2],q.d[2]};
 for(int i=0;i<3;i++){
  int j=(i+1)%3;
  P x{p.a[i],p.b[i],p.c[i],p.d[i]},y{p.a[j],p.b[j],p.c[j],p.d[j]};
  if(orient(a,b,c,x)*orient(a,b,c,y)!=-1)continue;
  int h=orient(x,y,a,b);
  if(h&&h==orient(x,y,b,c)&&h==orient(x,y,c,a))return true;
 }
 return false;
}
// For faces with a shared vertex, a plane through that moving vertex
// suffices if the two nonshared corners stay strictly on opposite sides.
// The dot product is linear in the four controls, so testing all controls
// also covers the convex hull. Inconclusive tests use the original scan.
inline bool fan(const T& p,const T& q,int i,int j){
 int a=(i+1)%3,b=(i+2)%3,c=(j+1)%3,d=(j+2)%3;
 V x=p.a[a]+p.a[b]-p.a[i]*2.,y=q.a[c]+q.a[d]-q.a[j]*2.;
 V n=y*sqrt(x.dot(x))-x*sqrt(y.dot(y));
 double e=1e-9*(1+sqrt(n.dot(n)));
 auto check=[&](const V* r,const V* s){
  V o=r[i];
  return n.dot(o-r[a])>e && n.dot(o-r[b])>e && n.dot(s[c]-o)>e && n.dot(s[d]-o)>e;
 };
 return check(p.a,q.a)&&check(p.b,q.b)&&check(p.c,q.c)&&check(p.d,q.d);
}
// Choose a fixed projection in which the two opposite vertices
// are separated by the shared edge. Verify all bilinear coefficients.
inline bool hinge(const T& p,const T& q,int i,int a,int b){
 int j=3-i-a;
 V n=(p.a[j]-p.a[i]).cross(p.a[a]-q.a[b]);
 double e=1e-9*(1+sqrt(n.dot(n)));
 V x[4],y[4],z[4];
 auto set=[&](int k,const V* r,const V* s){
  x[k]=n.cross(r[j]-r[i]);y[k]=r[a]-r[i];z[k]=s[b]-r[i];
 };
 set(0,p.a,q.a);set(1,p.b,q.b);set(2,p.c,q.c);set(3,p.d,q.d);
 for(V h:x)for(int k=0;k<4;k++)if(!(h.dot(y[k])>e && h.dot(z[k])< -e))return false;
 return true;
}
extern "C" int scan(V*a,V*b,V*c,V*d,int*idx,int*part,int n,int*counts,int*proof){
 vector<Box> boxes;boxes.reserve(n);
 vector<T> ts(n);int bad=0;
 for(int i=0;i<n;i++){
  T&p=ts[i];Box h{1e8,-1e8,1e8,-1e8,1e8,-1e8,i};
  for(int k=0;k<3;k++){
   int j=idx[i*3+k];p.a[k]=a[j];p.b[k]=b[j];p.c[k]=c[j];p.d[k]=d[j];
   for(V v:{a[j],b[j],c[j],d[j]}){h.x=min(h.x,v.x);h.X=max(h.X,v.x);h.y=min(h.y,v.y);h.Y=max(h.Y,v.y);h.z=min(h.z,v.z);h.Z=max(h.Z,v.z);}
  }
  boxes.push_back(h);
  V x=p.a[1]-p.a[0],y=p.a[2]-p.a[0],u=p.b[1]-p.b[0],v=p.b[2]-p.b[0],normal=x.cross(y);
  bool valid=true;
  const V* control[]={p.a,p.b,p.c,p.d};
  // The mixed area coefficient is symmetric in its arguments.
  for(int f=0;f<4;f++)for(int g=f;g<4;g++){
   const V *left=control[f],*right=control[g];
   if(normal.dot((left[1]-left[0]).cross(right[2]-right[0])+(right[1]-right[0]).cross(left[2]-left[0]))<=1e-12)valid=false;
   }
  bad+=!valid;
 }
 sort(boxes.begin(),boxes.end(),[](const Box &a,const Box &b){return a.y<b.y;});
 // Test x/z bounds in pairs with the same double precision as the scalar scan.
 using D2=double __attribute__((ext_vector_type(2)));
 struct Pair{D2 x,X,z,Z;};
 vector<Pair> packed((n+1)/2);
 for(int k=0;k<n;k++){
  auto &p=packed[k/2]; auto &b=boxes[k]; int m=k%2;
  p.x[m]=b.x;p.X[m]=b.X;p.z[m]=b.z;p.Z[m]=b.Z;
 }
 for(int l=0;l<n;l++){
  const Box &h=boxes[l];
  for(int base=(l+1)&~1;base<n && boxes[base].y<=h.Y;base+=2){
   auto &p=packed[base/2];
   auto mask=(p.x<=h.X)&(p.X>=h.x)&(p.z<=h.Z)&(p.Z>=h.z);
   if(!(mask[0]|mask[1]))continue;
   for(int r=max(l+1,base);r<min(n,base+2);r++){
    if(!mask[r-base] || boxes[r].y>h.Y)continue;
    const Box &g=boxes[r];
  int i=h.i,j=g.i,k=min(part[i],part[j])*32+max(part[i],part[j]);
  const T &p=ts[i],&q=ts[j];int common=0,ip=0,iq=0;
  if(part[i]==part[j])for(int m=0;m<3;m++)for(int z=0;z<3;z++)
   if(idx[3*i+m]==idx[3*j+z]){common++;ip=m;iq=z;}
  if(common==1){
   if(fan(p,q,ip,iq))continue;
   T e=p,f=q;
   e.a[ip]=p.a[(ip+1)%3];e.c[ip]=p.c[(ip+1)%3];e.d[ip]=p.d[(ip+1)%3];e.b[ip]=p.b[(ip+1)%3];
   f.a[iq]=q.a[(iq+1)%3];f.c[iq]=q.c[(iq+1)%3];f.d[iq]=q.d[(iq+1)%3];f.b[iq]=q.b[(iq+1)%3];
   if(apart(e,q)&&apart(p,f))continue;
  }else if(common==2){
   // In either coplanar overlap at least one apex-to-edge segment
   // reaches the opposite boundary away from its shared endpoint.
   int m=0,z=0;
   for(int x=0;x<3;x++){m+=idx[3*i+x]==idx[3*j+iq]?0:x;z+=idx[3*j+x]==idx[3*i+ip]?0:x;}
   for(int x=0;x<3;x++)for(int y=0;y<3;y++)
    if(x!=ip&&idx[3*i+x]==idx[3*j+y]){m-=x;z-=y;}
   if(hinge(p,q,ip,m,z))continue;
   auto edge=[](T t,int cut){t.a[cut]=t.a[(cut+1)%3];t.c[cut]=t.c[(cut+1)%3];t.d[cut]=t.d[(cut+1)%3];t.b[cut]=t.b[(cut+1)%3];return t;};
   if(apart(edge(p,ip),edge(q,3-iq-z))&&apart(edge(p,3-ip-m),edge(q,iq)))continue;
  }else if((part[i]==part[j] || !(pierces(p.a,q.a)||pierces(q.a,p.a))) && apart(p,q))continue;
  counts[k]++;
  if(!proof[k] && (attached(p,q)||attached(q,p)))proof[k]=1;
 }
  }
 }
 return bad;
}
