// Author a spherical light source. The camera and reflected rays use the same
// angular field. Horizontal units are km. No image inputs or camera background.
// The roll, its underside, the shaft of rain and the distant clear sector are
// separately controllable. Run offline and pack the result with the .blend.
#include <cmath>
#include <cstdio>
#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <random>
using namespace std;
constexpr float PI=M_PI;
float sat(float x){return clamp(x,0.f,1.f);}
float mix(float p,float q,float a){return p+(q-p)*a;}
float smooth(float a,float b,float x){float u=sat((x-a)/(b-a));return u*u*(3-2*u);}
float sq(float x){return x*x;}
struct C{
 float r,g,b;
 C operator+(C a)const{return {r+a.r,g+a.g,b+a.b};}
 C operator-(C a)const{return {r-a.r,g-a.g,b-a.b};}
 C operator*(float s)const{return {r*s,g*s,b*s};}
};
C mix(C a,C b,float t){return a+(b-a)*t;}
float lattice[512*512];
float pick(int i,int j,int k){return lattice[((i+103*k)&511)+(((j+157*k)&511)<<9)];}
inline float noise(float x,float y,float z) {
 int i=floorf(x),j=floorf(y),k=floorf(z);
 float u=x-i,v=y-j,w=z-k;
 u=u*u*(3.f-2.f*u);v=v*v*(3.f-2.f*v);w=w*w*(3.f-2.f*w);
 return mix(mix(mix(pick(i,j,k),pick(i+1,j,k),u),mix(pick(i,j+1,k),pick(i+1,j+1,k),u),v),
            mix(mix(pick(i,j,k+1),pick(i+1,j,k+1),u),mix(pick(i,j+1,k+1),pick(i+1,j+1,k+1),u),v),w);
}
float fb(float x,float y,float z,int steps,float f=.52f){
 float s=0,a=1;
 for(int i=0;i<steps;++i){
  s+=a*noise(x,y,z);
  float u=x,v=y;
  x=1.21f*u+1.625f*v+43.21f;
  y=-1.625f*u+1.21f*v+2.42f;
  z=2.04f*z-26.597f;a*=f;
 }
 return s;
}
float density(float x,float y,float z,int n=5){
 // Moist, lifting air in a line extending over the reef.
 float wave=.50f*sinf(x*1.08f)+.46f*sinf(x*.46f-.5f);
 float wavy=y-(6.04f-.13f*x+wave);
 float base=.314f+.009f*x+.016f*sinf(x*1.7f)+.035f*sinf(y*2.5f+.429f*x);
 float lower=.037f*sq(min(5.f,fabs(wavy-.4f)));
 float width=1.6f+z*5.88f;
 float d=abs(wavy-.25f)/width;
 float m=z-base-lower*.54f;
 if(m<-.163f || d>1.18f)return 0.f;
 float shape=noise(.917f*x-9.27f,y*.733f,z*2.81f+5.3f);
 float radial=fb(x*4.14f,y*4.88f+7.98f,z*5.44f+32.44f,n,.563f);
 m+=.099f*shape+.141f*radial;
 m+=.0502f*fb(x*23.f+5*shape,y*23.f+radial*2,z*22.91f+shape,n-2);
 float rho=smooth(-.012f,.094f,m);
 float shape2=1.f-smooth(.361f,.98f,d+.161f*radial+.214f*shape);
 // Subtle scud below the advancing face.
 float salt=smooth(.641f,1.326f,radial*.92f+shape*.449f);
 rho=max(rho,.59f*salt*smooth(-.095f,.06f,m)*smooth(2.41f,.2f,abs(wavy)));
 return rho*shape2;
}
C sky(float azi,float z,float step,float jitter){
 float ax=sinf(azi),ay=cosf(azi);
 float s=sqrtf(max(0.f,1-z*z));ax*=s;ay*=s;
 float th=ax/max(.261f,ay);
 float sun=smooth(-.3f,.995f,.72f*ax-.445f*ay+.533f*z);
 float block=1.f-smooth(.716f,1.52f,abs(azi));
 float cloud=fb(ax*8,ay*5,z*13.f,7,.54f);
 float wisp=fb(ax*36.f+cloud*.86f,ay*41.f,z*89.f-13,6,.593f);
 float h=smooth(0,.55f,z);
 C air=mix(C{.708f,1.093f,1.993f},C{.339f,.584f,.977f},h);
 air=air*(1.f+.183f*cloud+.061f*wisp);
 float shade=smooth(.371f,.944f,-ax*.457f+ay*.871f);
 C diffuse=C{1.83f,2.02f,2.18f}*(.554f+.241f*cloud+.061f*wisp+sun*1.476f);
 air=mix(air,diffuse,smooth(.073f,.461f,z)*(.936f-.287f*shade));
 air=air+C{3.8f,3.791f,3.32f}*(sun*sun*smooth(.26f,.698f,z));
 // A bright scattering ledge in the unsheltered sky, plus clear air on the left.
 float small=fb(ax*51.f,ay*56.f,z*124.27f,5);
 float trace=smooth(.634f,1.459f,small+cloud*.32f-5.f*abs(z-.026f));
 air=air+C{.557f,.653f,.734f}*(trace*smooth(.113f,.017f,z));
 float bank=smooth(-.48f,-.216f,th)*smooth(.516f,.218f,th+.56f*z);
 C radar=mix(air,C{.339f,.484f,.782f},.58f*bank);
 air=mix(air,radar,block*smooth(.22f,.036f,z));
 if(block>.0001f){
  // Wind-leaning virga. Layered shadows of rain, catching a narrow slit of light.
  float u=th-.33f*z+.004f;
  float illumination=expf(-sq((u-.539f)*4.418f))*smooth(.263f,-.011f,z)*block;
  air=mix(air,C{1.187f,1.397f,1.619f},illumination*.749f);
  float curtain=fb(u*19.14f,2.89f*z-11.764f,.149f,6,.49f);
  float threads=fb(u*198.36f,8.97f*z,5.427f,5,.53f);
  float shaft=.629f*expf(-sq(u*7.282f))+.82f*expf(-sq((u+.219f)*12.78f))+.36f*expf(-sq((u-.229f)*7.194f))+.207f*expf(-sq((u-.086f)*46.13f));
  shaft=sat(shaft*(1.f+.289f*curtain+.088f*threads));
  air=mix(air,C{.119f,.189f,.363f},shaft*.938f*block*smooth(.152f,.054f,z));
  air=air+C{.301f,.253f,.208f}*(expf(-sq((u+.075f)*107.f))*expf(-sq((z-.014f)*122.f))*(.87f+.416f*threads));
 }
 if(block<.0001f || z<.007f || z>.80f)return air;
 float lo=max(.84f,.142f/z);
 float hi=min(10.8f/max(ay,.402f),2.722f/z);
 float t=lo+jitter*step;
 float T=1.f;
 C result={0,0,0};
 for(;t<hi&&T>.004f;){
    float x=ax*t,y=ay*t,h=z*t;
    float dt=step;
    if(y<2.15f&&h<.69f)dt*=4;
    if(y>9.14f)dt*=1.84f;
    float rho=density(x,y,h,6);
    if(rho>.001f){
        // Light path toward the unobstructed side, with a broad ambient lobe.
        float s1=density(x+.069f,y-.129f,h+.096f,5);
        float s2=density(x+.196f,y-.336f,h+.288f,4);
        float s3=density(x+.38f,y-.646f,h+.562f,3);
        float tr=expf(-.756f*s1-1.18f*s2-1.196f*s3);
        float shade=smooth(.264f,.895f,h)*.354f+.483f*smooth(5.882f,2.27f,y);
        float radial2=fb(x*2.93f,y*4.515f,h*12,6,.642f);float airy=.184f*sat(1.f-rho);
        float l=max(.045f,.073f+tr*.729f+.73f*shade+airy+.065f*radial2);
        C col=C{.052f,.098f,.221f}+C{.804f,1.131f,1.897f}*l;
        col=col*(1.137f+.388f*noise(x*1.34f,y*1.21f,h*2.7f));
        col=mix(col,C{.405f,.627f,1.057f},.128f*smooth(2.74f,9.8f,t));
        float alpha=1.f-expf(-rho*17.71f*dt);
        result=result+col*(T*alpha);
        T*=1.f-alpha;
    }
    t+=dt;
 }
 C sheet=mix(air,result+air*T,block*smooth(.72f,.39f,z));
 // Light diffused across the front by higher cloud in the gap.
 float cotton=fb(ax*19.8f,ay*20.9f,z*38.94f-73.886f,6,.573f);
 float streaks=fb(ax*58.8f-2.16f,ay*80.2f,z*137.94f,5,.551f);
 float gaplight=.249f+.402f*cotton+.063f*streaks+.063f*sinf(13.7f*th+2.8f*z+cloud*2.f);
 sheet=sheet*(1.f+block*gaplight*smooth(.014f,.086f,z)*smooth(.433f,.147f,z));
 sheet=sheet+C{.055f,.122f,.191f}*(block*expf(-sq((th+.398f)*3.4f))*smooth(.008f,.026f,z)*smooth(.79f,.43f,z));
 // Torn shelves advect below the larger body. Sharper edges occur only
 // where a smaller foreground tuft is backlit against the distant curtain.
 if (block>.01f && z<.249f && z>.014f) {
     float opacity=1.f;
     C lower={0,0,0};
     float j0=2.99f+(jitter-.5f)*step;
     for(float y=j0;y<4.75f&&opacity>.007f;y+=.44f*step){
         float x=y*th;float h=z*y/ay;
         float curl=fb(4*x+72.9f,4*y,h*9.85f,5,.493f);
         float altitude=.212f+.016f*x+.026f*sinf(x*3.317f)+.041f*curl;
         float b=.92f*fb(14*x+3.34f,14*y,12*h,5,.572f)+.17f*fb(62*x+curl*.74f,59*y,69*h,4,.583f);
         float dh=(h-altitude)*12.47f;
         float rot=(y-3.876f+.254f*sinf(x*2.33f+.31f)+h*.19f);
         float filaments=fb(79.1f*x+2.1f*curl,68.3f*y,88.47f*h+1.293f*b,5,.543f);
         float curve=.803f-sq(rot*2.014f)-sq(dh-.191f*curl)+.878f*curl+.613f*b+.209f*filaments;
         float turbulent=smooth(.451f,.997f,fb(x*1.23f,y*1.32f,h*2.847f+17.12f,5,.612f)+.27f*curl);
         float f=1.f-expf(-smooth(.203f,.861f,curve)*step*21.67f*(1.f-.918f*turbulent));
         float l=.093f+.116f*curl+.118f*b+.78f*smooth(-.016f,.986f,dh)+.074f*filaments+.274f*smooth(-.31f,-.919f,rot)+.095f*smooth(.77f,.381f,curve);
         C col=C{.074f,.156f,.371f}+C{.762f,.954f,1.268f}*clamp(l,.006f,1.235f);
         lower=lower+col*(opacity*f);opacity*=1.f-f;
     }
     float rim=smooth(-.56f,-.39f,th)*smooth(.58f,.29f,th);
     sheet=mix(sheet,lower+sheet*opacity,(.546f+.353f*rim)*block*smooth(.208f,.156f,z));
 }
 // A cold opening at the leading edge. High cloud catches the light
 // while the dark foot remains in contact with the curtains of rain.
 float opening=smooth(.126f,.224f,z+.027f*cloud)*smooth(-.409f,-.561f,th);
 sheet=mix(sheet,C{.992f,1.631f,2.421f},opening*block*.671f);
 return sheet;
}
int main(int argc,char**argv){
 if(argc!=6)return 1;
 int W=atoi(argv[1]),H=atoi(argv[2]),AA=atoi(argv[3]);float step=atof(argv[4]);
 vector<C> pixels(W*H);
 mt19937 rng(1229146);for(float& v:lattice)v=uniform_real_distribution<float>(-1,1)(rng);
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<H;j++){
    for(int i=0;i<W;i++){
        C q={0,0,0};
        int k=j*W+i;mt19937 seed(1u+k*141727u);
        uniform_real_distribution<float> rf(0,1);
        float fj=rf(seed);
        for(int l=0;l<AA;l++){
            float u=(i+(l+rf(seed))/AA)/W;
            float v=1-(j+fmodf(fj+l*.618034f,1.f))/H;
            float theta=tanf((2*u-1)*atanf(PI*2.57f))/2.57f;
            float z=tanf((v*.994f+.003f)*atanf(5.15f))/5.15f;
            q=q+sky(theta,z,step,rf(seed));
        }
        pixels[k]=q*(1.f/AA);
    }
 }
 FILE*f=fopen(argv[5],"wb");if(!f)return 2;
 fwrite(pixels.data(),sizeof(C),W*H,f);fclose(f);return 0;
}
