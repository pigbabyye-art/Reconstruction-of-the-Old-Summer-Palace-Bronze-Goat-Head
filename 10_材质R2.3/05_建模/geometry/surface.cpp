// Offline object-space material baker. C++17 / libpng. Coordinates are model units.
#include <png.h>
#include <fstream>
#include <iostream>
#include <vector>
#include <cmath>
#include <array>
#include <algorithm>
#include <atomic>
#include <thread>
#include <cassert>
using namespace std;
struct V {
 float x,y,z;
 float operator[](int i)const{return i==0?x:i==1?y:z;}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-b.y*a.z,a.z*b.x-b.z*a.x,a.x*b.y-b.x*a.y};}
V unit(V a){return a*(1.f/sqrtf(max(1.e-24f,dot(a,a))));}
V lo(V a,V b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
V hi(V a,V b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
float mn(V a){return min(a.x,min(a.y,a.z));}
float mx(V a){return max(a.x,max(a.y,a.z));}
float sat(float a){return clamp(a,0.f,1.f);}
float sm(float x){return x*x*(3.f-2.f*x);}
float step(float a,float b,float v){return sm(sat((v-a)/(b-a)));}
float mix(float a,float b,float f){return a+f*(b-a);}
V mix(V a,V b,float f){return a+(b-a)*f;}
template<class Fn>void parallel(int n,Fn func){
 atomic<int> i(0);vector<thread>pool;
 for(int j=0;j<7;j++)pool.emplace_back([&](){int k;while((k=i.fetch_add(1))<n)func(k);});
 for(auto &t:pool)t.join();
}
struct Vertex{V p,n,t;float hand,u,v,curve,group,mat,ob;};
struct Face{int a,b,c;};
struct Tri{V p,e,f,mid;};
struct Tree{V low,high;int left=-1,right=-1,begin,end;};
vector<Vertex> v;
vector<Face> faces;
vector<Tri> tris;
vector<Tree> tree;
vector<float> openness;
int build(int b,int e){
 int id=tree.size();tree.emplace_back();Tree &me=tree.back();
 me.begin=b;me.end=e;
 me.low={10,10,10};me.high={-10,-10,-10};
 for(int i=b;i<e;i++){
  Tri &t=tris[i];me.low=lo(me.low,lo(t.p,lo(t.p+t.e,t.p+t.f)));me.high=hi(me.high,hi(t.p,hi(t.p+t.e,t.p+t.f)));
 }
 if(e-b>8){
  V d=me.high-me.low;int a=d.x>d.y?0:1;if(d.z>d[a])a=2;
  int mid=(b+e)/2;
  nth_element(tris.begin()+b,tris.begin()+mid,tris.begin()+e,[a](const Tri&x,const Tri&y){return x.mid[a]<y.mid[a];});
  me.left=build(b,mid);me.right=build(mid,e);
 }
 return id;
}
float intersect(int id,V p,V d,V inv,float best){
 auto &u=tree[id];V a=(u.low-p)*inv,b=(u.high-p)*inv;
 if(max(0.f,mx(lo(a,b)))>min(best,mn(hi(a,b))))return best;
 if(u.left>=0)return intersect(u.right,p,d,inv,intersect(u.left,p,d,inv,best));
 for(int j=u.begin;j<u.end;j++){
  const auto &t=tris[j];V h=cross(d,t.f),s=p-t.p;float r=dot(t.e,h);if(fabsf(r)<1e-14f)continue;
  float x=dot(s,h)/r;if(x<0||x>1)continue;
  V q=cross(s,t.e);float y=dot(d,q)/r;if(y<0||x+y>1)continue;
  float z=dot(t.f,q)/r;if(z>1e-5f&&z<best)best=z;
 }
 return best;
}
void ambient(const string&file){
 openness.resize(v.size());ifstream saved(file,ios::binary);
 if(saved && saved.seekg(0,ios::end).tellg()==streamoff(openness.size()*4) && saved.seekg(0).read((char*)openness.data(),openness.size()*4))return;
 tris.reserve(faces.size());tree.reserve(2*faces.size());
 for(Face f:faces){V a=v[f.a].p,b=v[f.b].p,c=v[f.c].p;tris.push_back({a,b-a,c-a,(a+b+c)*.33333333f});}
 build(0,tris.size());
 parallel(v.size(),[&](int i){
  Vertex &w=v[i];V n=w.n,t=unit(cross(n,fabs(n.z)<.88?V{0,0,1}:V{0,1,0})),b=cross(n,t);
  float reach=w.group==0?.038f:.087f,avg=0;
  const int N=48;
  for(int j=0;j<N;j++){
   float f=(j+.5f)/N,a=2.39996323f*j;
   V d=n*sqrtf(1-f)+(t*cosf(a)+b*sinf(a))*sqrtf(f);
   V inv={1.f/(d.x+1e-14f),1.f/(d.y+1e-14f),1.f/(d.z+1e-14f)};
   float z=intersect(0,w.p+n*.00012f,d,inv,reach);
   avg+=sat(1-z/reach);
  }
  openness[i]=1-avg/N;
 });
 ofstream(file,ios::binary).write((char*)openness.data(),openness.size()*4);
 cerr<<"AO complete, "<<openness.size()<<" vertices"<<endl;
}
uint32_t hash3(int i,int j,int k){
 uint32_t a=uint32_t(i)*0x53a3b58bu ^ uint32_t(j)*0x9e3779b9u ^ uint32_t(k)*0x8da6b343u;
 a^=a>>16;a*=0x7feb352du;a^=a>>15;a*=0x846ca68bu;return a^(a>>16);
}
float val(int i,int j,int k){return float(hash3(i,j,k)>>8)*(2.f/16777216.f)-1.f;}
float noise(V p){
 int a=floorf(p.x),b=floorf(p.y),c=floorf(p.z);float x=sm(p.x-a),y=sm(p.y-b),z=sm(p.z-c);
 auto plane=[&](int k){return mix(mix(val(a,b,k),val(a+1,b,k),x),mix(val(a,b+1,k),val(a+1,b+1,k),x),y);};
 return mix(plane(c),plane(c+1),z);
}
V rotate3(V p){return {.8f*p.y+.6f*p.z,-.8f*p.x+.36f*p.y-.48f*p.z,-.6f*p.x-.48f*p.y+.64f*p.z};}
float fb(V p){return noise(p)+.5f*noise(rotate3(p)*2.09f)+.25f*noise(p*4.24f)+.125f*noise(rotate3(p)*8.97f);}
struct Sample{V p,n,t,b;float bend,ao;int m,id,group;};
struct Finish{V srgb;float ao,rough,metal;V normal;};
#include "finish.hpp"
using Byte=unsigned char;
struct RGB {Byte x,y,z;};
struct Pixel{RGB color,orm,normal;};
Byte octet(float x){return Byte(clamp(x+.5f,0.f,255.f));}
RGB rgb(V a){return {octet(a.x),octet(a.y),octet(a.z)};}
struct Fragment {int face=-1;float b=0,c=0;};
void write_png(const string&path,int W,const vector<RGB>&data){
 png_image im{};im.version=PNG_IMAGE_VERSION;im.width=W;im.height=W;im.format=PNG_FORMAT_RGB;
 if(!png_image_write_to_file(&im,path.c_str(),0,data.data(),0,nullptr))throw runtime_error(im.message);
 png_image_free(&im);
}
void panel(int g,int W,string prefix,bool alt){
 vector<Fragment> f(W*W);
 int covered=0,overlap=0;
 for(int k=0;k<int(faces.size());k++){
  Face h=faces[k];auto &a=v[h.a],&b=v[h.b],&c=v[h.c];if(int(a.group)!=g)continue;
  double ax=W*a.u-.5,ay=W*(1.-a.v)-.5,bx=W*b.u-.5,by=W*(1.-b.v)-.5,cx=W*c.u-.5,cy=W*(1.-c.v)-.5;
  double dx=bx-ax,dy=by-ay,ex=cx-ax,ey=cy-ay,det=dx*ey-dy*ex;if(fabs(det)<1.e-13)continue;
  int x0=ceil(min({ax,bx,cx})),x1=floor(max({ax,bx,cx})),y0=ceil(min({ay,by,cy})),y1=floor(max({ay,by,cy}));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   float u=((x-ax)*ey-(y-ay)*ex)/det,w=((y-ay)*dx-(x-ax)*dy)/det;
   if(u<0||w<0||u+w>1)continue;
   auto &r=f[y*W+x];if(r.face>=0){if(min({u,w,1-u-w})>1.e-5f)overlap++;continue;}
   covered++;r={k,u,w};
  }
 }
 cerr<<prefix<<" / covered: "<<covered<<" / overlaps: "<<overlap<<endl;
 Pixel bg=g==0||alt?Pixel{{99,64,51},{248,109,220},{128,128,255}}:Pixel{{198,196,189},{248,148,0},{128,128,255}};
 vector<Pixel> pixels(W*W,bg);
 parallel(W,[&](int y){
  for(int x=0;x<W;x++){
   auto r=f[y*W+x];if(r.face<0)continue;
   auto h=faces[r.face];auto &a=v[h.a],&b=v[h.b],&c=v[h.c];
   float l=1-r.b-r.c;
   auto interp=[&](auto a,auto b,auto c){return a*l+b*r.b+c*r.c;};
   V p=interp(a.p,b.p,c.p),n=unit(interp(a.n,b.n,c.n)),t=interp(a.t,b.t,c.t);
   t=unit(t-n*dot(t,n));V bit=cross(n,t)*(interp(a.hand,b.hand,c.hand)>0?1.f:-1.f);
   Sample s={p,n,t,bit,interp(a.curve,b.curve,c.curve),interp(openness[h.a],openness[h.b],openness[h.c]),int(a.mat),int(a.ob),g};
   auto m=material(s,alt);auto nn=m.normal;
   pixels[y*W+x]={rgb(m.srgb),rgb(V{m.ao,m.rough,m.metal}*255),rgb((nn+V{1,1,1})*127.5f)};
  }
 });
 // Extend island colors to keep bilinear filtering and the first mip levels continuous.
 vector<int> prev,cur;prev.reserve(covered);
 for(int i=0;i<W*W;i++)if(f[i].face>=0)prev.push_back(i);
 for(int n=0;n<18;n++){
  for(int i:prev)for(int d:{1,-1,W,-W}){
   int j=i+d;if(j<0||j>=W*W||abs(j%W-i%W)>1||f[j].face!=-1)continue;
   f[j].face=-2;pixels[j]=pixels[i];cur.push_back(j);
  }
  cur.swap(prev);cur.clear();
 }
 vector<RGB> data(W*W);
 for(int m=0;m<3;m++){
  for(size_t i=0;i<data.size();i++)data[i]=m==0?pixels[i].color:m==1?pixels[i].orm:pixels[i].normal;
  write_png(prefix+array<string,3>{"_BaseColor.png","_ORM.png","_Normal.png"}[m],W,data);
 }
}
int main(int argc,char**argv){
 assert(argc>=4);string cache=argv[1],dest=argv[2],jobs=argv[3];
 ifstream input(cache+"/surface.bin",ios::binary);uint32_t sizes[2];input.read((char*)sizes,8);assert(input&&sizeof(Vertex)==64);
 v.resize(sizes[0]);faces.resize(sizes[1]);input.read((char*)v.data(),v.size()*sizeof(Vertex));input.read((char*)faces.data(),faces.size()*sizeof(Face));assert(input);
 ambient(cache+"/rays.bin");
 if(jobs=="ao")return 0;
 int w=argc>=5?atoi(argv[4]):2048;
 if(jobs.find('H')!=string::npos)panel(0,w,dest+"/Head",false);
 if(jobs.find('S')!=string::npos)panel(1,w,dest+"/Robe",false);
 if(jobs.find('P')!=string::npos)panel(2,w,dest+"/Plinth",false);
 if(jobs.find('B')!=string::npos)panel(1,w,dest+"/RobeCu",true);
}
