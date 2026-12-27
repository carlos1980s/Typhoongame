#include <stdlib.h>
#include <math.h>
// blur that never leaves the UV island it started in
void isl(const float*a,const int*id,float*o,int w,int h,int R,float s){for(int y=0;y<h;y++)for(int x=0;x<w;x++){int k=y*w+x,m=id[k];if(m<=0){o[k*3]=a[k*3];o[k*3+1]=a[k*3+1];o[k*3+2]=a[k*3+2];continue;}
 float c[3]={0,0,0},t=0;for(int j=-R;j<=R;j++){int Y=y+j;if(Y<0||Y>=h)continue;for(int i=-R;i<=R;i++){int X=x+i;if(X<0||X>=w)continue;int q=Y*w+X;if(id[q]!=m)continue;float g=expf(-(i*i+j*j)/(2*s*s));t+=g;for(int z=0;z<3;z++)c[z]+=g*(a[q*3+z]>6.f?6.f:a[q*3+z]);}}for(int z=0;z<3;z++)o[k*3+z]=c[z]/t;}}
