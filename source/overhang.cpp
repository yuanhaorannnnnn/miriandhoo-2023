// Vertical clearance for small, local, fixed-XY surfaces (mm).
// The height difference is affine within each projected triangle pair.
// Its extrema occur at a contained corner or a pair of intersecting edges.
// Not a dynamic simulator. Inputs here are always our own dish geometry.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <limits>
#include <cmath>
using std::max;using std::min;
namespace {
struct V { double x,y,z; V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(double t)const{return {x*t,y*t,z*t};}
 double cross(V b)const{return x*b.y-y*b.x;}
};
struct Tri {
 V a[3];double l,b,r,t,lo,hi;
 Tri(const V* x,const int32_t* u){
   for(int j=0;j<3;++j)a[j]=x[u[j]];
   l=min({a[0].x,a[1].x,a[2].x});b=min({a[0].y,a[1].y,a[2].y});
   r=max({a[0].x,a[1].x,a[2].x});t=max({a[0].y,a[1].y,a[2].y});
   lo=min({a[0].z,a[1].z,a[2].z});hi=max({a[0].z,a[1].z,a[2].z});
 }
};
struct Surface{std::vector<Tri> tris;};
struct Cross{
 std::vector<V> values;
 void emit(V p,double height){
   if(height>-95.)values.push_back({p.x,p.y,height});
 }
 void contained(const Tri& t,const Tri& other,double sign){
   V p=t.a[0],d=t.a[1]-p,e=t.a[2]-p;
   double det=d.cross(e);
   if(std::abs(det)<1.e-20)return;
   for(V v:other.a){
     V f=v-p;double u=f.cross(e)/det,k=d.cross(f)/det;
     if(u>=-1.e-10 && k>=-1.e-10 && u+k<=1.+1.e-10)
       emit(v,sign*(d.z*u+e.z*k-f.z));
   }
 }
 void insert(const Tri& base,const Tri& item) {
   if(base.l>item.r||base.b>item.t||base.r<item.l||base.t<item.b||base.hi<item.lo-95.)return;
   contained(base,item,1.);contained(item,base,-1.);
   for(int i=0;i<3;++i){
     V p=base.a[i],d=base.a[(i+1)%3]-p;
     for(int j=0;j<3;++j){
       V q=item.a[j],e=item.a[(j+1)%3]-q;
       double det=d.cross(e);
       if(std::abs(det)<1.e-20)continue;
       double t=(q-p).cross(e)/det,u=(q-p).cross(d)/det;
       if(t>=-1.e-10&&u>=-1.e-10&&t<=1.+1.e-10&&u<=1.+1.e-10)
          emit(p+d*t,p.z+d.z*t-q.z-e.z*u);
     }
   }
 }
};
constexpr int W=190,H=140;
int gx(double x){return std::clamp(int((x+190.)*.5),0,W-1);}
int gy(double y){return std::clamp(int((y+140.)*.5),0,H-1);}
}
extern "C" {
Surface* panel(int count,const V* a,const int32_t* tri){
 auto s=new Surface;s->tris.reserve(count);
 for(int j=0;j<count;++j)s->tris.emplace_back(a,tri+j*3);
 return s;
}
void drop_panel(Surface* p){delete p;}
Cross* intersections(Surface* floor,Surface* upper){
 auto result=new Cross;
 std::vector<std::vector<int>>grid(W*H);
 for(int i=0;i<int(floor->tris.size());++i){
   auto &a=floor->tris[i];
   for(int x=gx(a.l);x<=gx(a.r);++x)for(int y=gy(a.b);y<=gy(a.t);++y)grid[y*W+x].push_back(i);
 }
 std::vector<int>last(floor->tris.size(),-1);
 int k=0;
 for(const Tri& item:upper->tris){
   for(int x=gx(item.l);x<=gx(item.r);++x)for(int y=gy(item.b);y<=gy(item.t);++y)
     for(int t:grid[y*W+x])if(last[t]!=k){last[t]=k;result->insert(floor->tris[t],item);}
   ++k;
 }
 return result;
}
void drop_cross(Cross* p){delete p;}
int count(Cross* p){return int(p->values.size());}
double extreme(Cross* p,double sx,double sy,double* answer){
 V best{0,0,0};double high=-1.e30;
 for(V a:p->values){
   double height=a.z+sx*a.x+sy*a.y;
   if(height>high){best=a;high=height;}
 }
 answer[0]=best.x;answer[1]=best.y;answer[2]=best.z;
 return high;
}
}
