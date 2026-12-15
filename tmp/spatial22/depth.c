#include <math.h>
void raster(double *uvd, int *tri, int count, int name, int width, int height, double *depth, int *ids){
 for (int i=0;i<count;++i){
 double* a=uvd+3*tri[3*i],*b=uvd+3*tri[3*i+1],*c=uvd+3*tri[3*i+2];
 int x0=fmax(0,floor(fmin(a[0],fmin(b[0],c[0])))), x1=fmin(width-1,ceil(fmax(a[0],fmax(b[0],c[0]))));
 int y0=fmax(0,floor(fmin(a[1],fmin(b[1],c[1])))), y1=fmin(height-1,ceil(fmax(a[1],fmax(b[1],c[1]))));
 double ux=b[0]-a[0],uy=b[1]-a[1],vx=c[0]-a[0],vy=c[1]-a[1];
 double den=ux*vy-uy*vx; if(fabs(den)<1e-11)continue;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 double dx=x+0.5-a[0],dy=y+0.5-a[1],u=(dx*vy-dy*vx)/den,v=(dy*ux-dx*uy)/den;
 if(u<0||v<0||u+v>1)continue;
 int z=y*width+x; double t=(1-u-v)*a[2]+u*b[2]+v*c[2];
 if(t>depth[z]){depth[z]=t;ids[z]=name;}}}}
