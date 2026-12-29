// Shallow cumulus in the distance, and a few wisps of higher ice.
// Compute direct and diffuse paths separately. Use the field for rays
// leaving the room, the water and the dark lenses, not as a backplate.
#define main storm_main
#include "rain.cpp"
#undef main
float moisture(float x,float y,float z,int iter) {
    if(z<.408f||z>1.819f)return 0.f;
    float a=x-.264f*z;
    float b=y+.137f*z;
    float dist2=a*a+b*b;
    if(dist2<6.793f)return 0.f;
    float low=.565f+.057f*noise(.786f*a,1.173f*b,9.f)+.05f*noise(.202f*a,.186f*b,66.f);
    if(z<low-.059f)return 0.f;
    float cl=fb(.241f*a+7.641f,.387f*b-12.717f,2.215f,3,.437f);
    float swell=.523f*noise(a*.79f,b*.723f,z*1.1f-12.48f)+.57f*cl+.143f*noise(a*1.643f,b*1.51f,.872f);
    if(swell<-.288f || z>1.2f+max(.0f,.84f*swell))return 0.f;
    float height=.247f+.864f*max(0.f,swell-.061f);
    float t=(z-low)/height;
    if(t>1.37f)return 0.f;
    float n=fb(a*2.616f,b*2.817f,z*4.951f,iter,.571f);
    float q=swell+.216f*n-.249f-.293f*sq(max(0.f,t-.291f)*1.526f);
    float tbase=smooth(-.053f,.086f,z-low+.03f*n);
    return smooth(.052f,.361f,q)*tbase*smooth(2.8f,6.8f,sqrtf(dist2));
}
C cumulus(float th,float h,float step,float jitter) {
    float d=sqrtf(max(0.f,1-h*h));
    float x=sinf(th)*d, y=cosf(th)*d;
    float tau=.0f;
    C col={.0f,.0f,.0f};
    if(h>=.0125f&&h<.58f){
        float lo=max(2.82f,.422f/h),hi=min(38.f,1.799f/h);
        float L=lo+jitter*step;
        for(;L<hi&&tau<4.54f;){
            float X=x*L,Y=y*L,H=h*L;
            float dl=step*(.268f+L*.082f);
            float rho=moisture(X,Y,H,6);
            if(rho>.00021f){
                float s=moisture(X,Y+.061f,H+.046f,4);
                float u=moisture(X,Y+.151f,H+.113f,4);
                float v=moisture(X,Y+.338f,H+.253f,3);
                float a=expf(-.936f*s-1.555f*u-1.866f*v);
                float z=H-.521f;
                float corn=.37f+.458f*smooth(-.012f,.43f,z)+.17f*a;
                float shade=(.26f+.74f*smooth(-.022f,.272f,z))*(a*.847f+.184f);
                float ds=dl*rho*8.673f;
                float take=expf(-tau)*(1.f-expf(-ds));
                col=col+C{1.f,corn,shade}*take;tau+=ds;
            }
            L+=dl;
        }
    }
    // Unresolved distant cloudlets and a thin high feather band.
    float y0=h*27.681f;
    float f=fb(x*18.86f,y*18.86f,y0*1.51f,6,.562f);
    float low=smooth(.638f,1.412f,f-.328f*sq((h-.035f)*61.17f));
    float nl=fb(16.f*x+2.f*y,3.171f*y+1.00f*x,31.f*h,5);
    float w=fb(8.f*x+2.f*y-3.21f*h,13.f*y+4.4f*h,6.f,4,.418f);
    float streak=fb(5.36f*x+2.17f*y+h*29.73f,5.2f*y,121.f*h-4.71f*x+w*3.6f,5,.591f);
    float vein=smooth(.323f,1.101f,nl*.331f+w*.786f)*smooth(-.184f,1.418f,streak);
    float high=(.214f*vein+.079f*smooth(.151f,1.571f,nl))*smooth(1.f,.58f,h)*smooth(.046f,.175f,h);
    float fog=high+.184f*low;
    return col+C{1.f,.829f,.482f}*((1.f-col.r)*fog);
}
int main(int argc,char**argv){
 if(argc!=6)return 1;
 int W=atoi(argv[1]),H=atoi(argv[2]),aa=atoi(argv[3]);float step=atof(argv[4]);
 vector<C> out(W*H);
 mt19937 rng(26112855u);
 for(float&v:lattice)v=uniform_real_distribution<float>(-1,1)(rng);
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<H;j++){
    for(int i=0;i<W;i++){
        C q={0,0,0};int k=j*W+i;
        minstd_rand s(13171u+k*83599u);
        uniform_real_distribution<float> rd(0,1);
        for(int l=0;l<aa;l++){
            float u=(i+(l+rd(s))/aa)/W;
            float v=1-(j+rd(s))/H;
            float h=tanf(v*atanf(6.34f))/6.34f;
            q=q+cumulus((2*u-1)*PI,h,step,rd(s));
        }
        out[k]=q*(1.f/aa);
    }
 }
 FILE*f=fopen(argv[5],"wb");if(!f)return 2;
 fwrite(out.data(),sizeof(C),W*H,f);fclose(f);
}
