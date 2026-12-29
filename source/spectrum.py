"""Small-surface slopes and caustic irradiance. Precompute in metres.
Two signed gradients are stored around 0.5 with a fixed normalisation. The third
component records the density of forward-refracted rays through the SAME patch.
No photograph or baked scene colour. Use the system python with scipy, OpenCV.
"""
from pathlib import Path
import numpy as np, cv2, os
from scipy import fft
from scipy.ndimage import gaussian_filter
import json,sys
cv2.setNumThreads(1)
DEST=Path(__file__).resolve().parents[1]/'assets'
DEST.mkdir(exist_ok=True)
# heading, characteristic wavelength, patch size, cross spread and RMS gradient.
defs={'lee':(-1.04,.745,18.91,.62,.098,1.67),
      'shelf':(-1.58,.287,9.573,.584,.118,1.89),
      'prism':(-2.28,.116,4.121,.836,.093,1.25),
      'wind':(-1.29,.041,2.81,.485,.069,.57),
      'film':(-.86,.0187,.979,.924,.057,.263),
      'coping':(-2.43,.193,3.511,.557,.048,.694),
      'return':(1.476,.115,2.723,.86,.043,.882),
      'fingers':(2.611,.043,1.759,1.021,.0225,.286)}
def sea(wave,size=1024):
    angle,wl,width,spread,rms,depth=defs[wave]
    rng=np.random.default_rng(1462023+list(defs).index(wave)*158)
    kx=fft.fftfreq(size,d=width/size)*2*np.pi;ky=kx[:,None]
    k=np.hypot(kx,ky);k[0,0]=1e-6
    a=kx*np.cos(angle)+ky*np.sin(angle);b=-kx*np.sin(angle)+ky*np.cos(angle)
    kt=2*np.pi/wl
    # Narrow directional lobe with lower-energy cross sea.
    power=(np.exp(-.5*(np.log(k/kt)/.395)**2)/(k/kt)**4)
    power*=.964*np.exp(-.5*(np.arctan2(b,np.abs(a))/spread)**2)+.036
    power[k>np.pi*size/width*.74]=0.
    modes=fft.fft2(rng.standard_normal(k.shape))*np.sqrt(power)
    h=fft.ifft2(modes).real
    dx=fft.ifft2(modes*1j*kx).real;dy=fft.ifft2(modes*1j*ky).real
    f=rms/np.sqrt(np.mean(dx**2+dy**2));h*=f;dx*=f;dy*=f
    # A little slope compression at the crest. Limit peak inclinations.
    neck=np.clip(1+.24*h/h.std(),.56,1.734)
    dx*=neck;dy*=neck
    # Snell refraction of normally incident rays. The shader moves the source
    # back along the refracted solar axis for oblique light. Periodic splat.
    eta=1/1.333
    cz=1/np.sqrt(1+dx*dx+dy*dy)
    f=(np.sqrt(1-eta*eta*(1-cz*cz))-eta*cz)*cz
    u=np.arange(size)+f*dx/(eta+f)*(depth+h)*size/width
    v=np.arange(size)[:,None]+f*dy/(eta+f)*(depth+h)*size/width
    i=np.floor(u).astype('i');j=np.floor(v).astype('i');fu=u-i;fv=v-j
    field=np.zeros(size*size)
    for x,wx in ((0,1-fu),(1,fu)):
        for y,wy in ((0,1-fv),(1,fv)):
            field+=np.bincount((((j+y)%size)*size+(i+x)%size).ravel(),weights=(wx*wy).ravel(),minlength=size*size)
    irrad=gaussian_filter(field.reshape((size,size)),sigma=1.16,mode='wrap')
    # OpenCV outputs rows top down while Blender reads v from bottom.
    gain=1.32 if wave not in ('return','coping','fingers') else 3.26
    data=np.stack((irrad*.163,dy*gain+.5,dx*gain+.5),-1)
    assert cv2.imwrite(str(DEST/('water_'+wave+'.png')),np.rint(np.clip(data[::-1],0,1)*65535).astype('uint16'))
    print(wave, 'RMS height mm',round(h.std()*1000,3), 'density range',np.percentile(irrad,[.1,50,95,99.8]).round(2),flush=True)
    return dict(width=width,heading=angle,wavelength=wl,inv_gain=1/gain,velocity=float((9.81*wl/(2*np.pi)+.000074*2*np.pi/wl)**.5),plane=depth)
if __name__=='__main__':
    meta={w:sea(w,1024 if w in ('film','wind','lee','shelf','prism') else 768)for w in defs}
    (DEST/'spectra.json').write_text(json.dumps(meta,indent=2)+'\n')
