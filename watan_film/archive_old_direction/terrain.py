#!/usr/bin/env python3
"""محرك التحليق فوق تضاريس حقيقية (Sentinel-2 + Copernicus DEM).
terrain.py LOC OUT --dur s --a x,y,alt,yaw,pitch --b ... [--sun az,el] [--still f.jpg] . x,y بالكم من مركز الموقع، alt كم فوق متوسط الأرض، yaw من الشمال."""
import argparse,subprocess,sys,os,numpy as np,cv2,moderngl
from scipy.ndimage import gaussian_filter
ap=argparse.ArgumentParser(); A=ap.add_argument
A('loc');A('out');A('--dur',type=float,default=4);A('--a');A('--b');A('--sun',default='250,14');A('--fov',type=float,default=38);A('--ex',type=float,default=1.8)
A('--haze',type=float,default=1);A('--mood',default='gold');A('--still',type=float,default=-1);A('--size',default='3840x2160');A('--ease',default='lin');A('--mute',type=float,default=.0);A('--gain',type=float,default=1.0);A('--relief',type=float,default=1.0)
a=ap.parse_args(); W,H=map(int,a.size.split('x')); HERE=os.path.dirname(os.path.abspath(__file__))
d=np.load(f'{HERE}/../assets/terrain/{a.loc}.npz'); rgb=d['rgb'].astype('f4')/10000; dem=d['dem'].astype('f4'); km=float(d['km']); n=dem.shape[0]
rgb=np.clip(rgb-.015,0,1.2); lum=rgb.mean(2,keepdims=True); rgb=lum+(rgb-lum)*(1.15-a.mute)
lo=dem.min() if dem.min()<0 else 0
water=(gaussian_filter((cv2.resize(rgb[:,:,0],(n,n),interpolation=cv2.INTER_AREA)<.055).astype('f4')*(dem<4),1)) if dem.min()<5 else np.zeros_like(dem)
cell=km/n; z=(gaussian_filter(dem,.8)*a.ex/1000).astype('f4'); z0=float(np.median(z))
az,el=map(float,a.sun.split(',')); azr,elr=np.radians(az),np.radians(el); sun=np.array([np.sin(azr)*np.cos(elr),np.cos(azr)*np.cos(elr),np.sin(elr)],'f4')
# ظلال: تتبع شعاع الشمس فوق نموذج الارتفاعات
sh=np.ones_like(z); mx=z.max(); M=np.float32
for k in range(1,220):
    s=k*1.0; dz=s*cell*np.tan(elr)
    if dz>mx-z.min(): break
    zz=cv2.warpAffine(z,M([[1,0,sun[0]/np.cos(elr)*s],[0,1,-sun[1]/np.cos(elr)*s]]),(n,n),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    sh=np.minimum(sh,np.clip(1-(zz-z-dz)/(.012+.004*k*cell*10),0,1))
sh=gaussian_filter(sh,.7); gy,gx=np.gradient(z,cell); nr=np.stack([-gx,gy,np.ones_like(z)],2); nr/=np.linalg.norm(nr,axis=2,keepdims=True)
ao=np.clip(1-(gaussian_filter(z,12)-z)*1.6,.45,1.15)
c=moderngl.create_standalone_context(backend='egl')
P=c.program(vertex_shader='''#version 330
in vec2 p; uniform sampler2D hm; uniform mat4 mvp; uniform float km; out vec2 uv; out vec3 wp;
void main(){uv=p; float h=texture(hm,p).r; wp=vec3((p.x-.5)*km,(.5-p.y)*km,h); gl_Position=mvp*vec4(wp,1);}''',
fragment_shader='''#version 330
in vec2 uv; in vec3 wp; out vec4 o; uniform sampler2D al,nm; uniform vec3 cam,sun,sunc,skyc,hazec; uniform float hz,t,km,gain,relief;
void main(){ vec3 A=texture(al,uv).rgb; vec4 N=texture(nm,uv); vec2 e=vec2(1./4400.,0);
 float l=dot(textureLod(al,uv,0.).rgb,vec3(.33));
 float gx=dot(texture(al,uv+e.xy).rgb-texture(al,uv-e.xy).rgb,vec3(.33)), gy=dot(texture(al,uv+e.yx).rgb-texture(al,uv-e.yx).rgb,vec3(.33));
 vec3 n=normalize(vec3(N.xy+relief*1.1*vec2(-gx,gy)/(l+.12),sqrt(max(.05,1.-dot(N.xy,N.xy)))));
 vec3 V=normalize(cam-wp); float w=step(1.5,N.w), ao=N.w-2.*w; float s=N.z; float nd=max(dot(n,sun),0.);
 vec3 c=A*(sunc*nd*s*3.0+skyc*ao*(.55+.45*n.z));
 if(w>.5){vec2 q=wp.xy*38.; vec3 wn=normalize(vec3(.028*sin(q.x+t*1.3+2.*sin(q.y*.7)),.028*sin(q.y*1.3-t+2.1*sin(q.x*.6)),1)); float sp=pow(max(dot(reflect(-sun,wn),V),0.),70.); float fr=.02+.5*pow(1.-max(V.z,0.),5.);
   c=A*(skyc*1.2+sunc*.9)+sunc*sp*.35+hazec*fr;}
 float D=distance(cam,wp); float f=1.-exp(-pow(D*hz*.030,1.7)); float ed=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)); f=max(f,1.-smoothstep(0.,.10,ed));
 float g=pow(max(dot(-V,sun),0.),6.); o=vec4(mix(c*gain,hazec+sunc*g*.35,f),1);}''')
S=c.program(vertex_shader='#version 330\nin vec2 q; out vec2 x; void main(){x=q;gl_Position=vec4(q,.99999,1);}',
fragment_shader='''#version 330
in vec2 x; out vec4 o; uniform mat4 inv; uniform vec3 sun,sunc,hazec,zen; void main(){vec4 a=inv*vec4(x,-1,1),b=inv*vec4(x,1,1); vec3 d=normalize(b.xyz/b.w-a.xyz/a.w);
 float k=pow(clamp(d.z*2.2,0.,1.),.6), g=max(dot(d,sun),0.); o=vec4(mix(hazec+sunc*pow(g,6.)*.35,zen,k)+sunc*(pow(g,900.)*3.+pow(g,60.)*.25),1);}''')
T=c.program(vertex_shader='#version 330\nin vec2 q; out vec2 x; void main(){x=q*.5+.5;gl_Position=vec4(q,0,1);}',
fragment_shader='''#version 330
in vec2 x; out vec3 o; uniform sampler2D s; vec3 f(vec3 v){return clamp((v*(2.51*v+.03))/(v*(2.43*v+.59)+.14),0.,1.);}
void main(){vec3 v=pow(f(texture(s,x).rgb*.95),vec3(1./2.2)); o=v+(fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5)/255.;}''')
mood=dict(gold=((1.0,.66,.36),(.30,.38,.52),(.72,.50,.34),(.20,.30,.46)),dawn=((1.0,.52,.30),(.26,.32,.50),(.55,.36,.34),(.10,.15,.30)),
 day=((1.0,.88,.70),(.34,.44,.58),(.58,.62,.66),(.16,.32,.58)),dusk=((1.0,.45,.28),(.24,.28,.46),(.46,.29,.32),(.08,.10,.24)))[a.mood]
for p in(P,S):
    for k,v in zip(('sunc','skyc','hazec','zen'),mood):
        if k in p: p[k]=v
    p['sun']=tuple(sun)
P['hm']=0;P['al']=1;P['nm']=2
ta=c.texture((rgb.shape[1],rgb.shape[0]),3,rgb.astype('f2').tobytes(),dtype='f2'); ta.build_mipmaps(); ta.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); ta.anisotropy=8
tz=c.texture((n,n),1,z.tobytes(),dtype='f4'); nm=np.dstack([nr[:,:,:2],sh,ao+2*(water>.5)]).astype('f2'); tn=c.texture((n,n),4,nm.tobytes(),dtype='f2')
for t,i in((tz,0),(ta,1),(tn,2)): t.repeat_x=t.repeat_y=False; t.use(i)
g=min(n,1100); u=np.linspace(0,1,g,dtype='f4'); X,Y=np.meshgrid(u,u); vb=c.buffer(np.dstack([X,Y]).tobytes()); I=np.arange(g*g,dtype='i4').reshape(g,g)
ib=c.buffer(np.stack([I[:-1,:-1],I[1:,:-1],I[:-1,1:],I[:-1,1:],I[1:,:-1],I[1:,1:]],2).tobytes()); va=c.vertex_array(P,[(vb,'2f','p')],ib)
q=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4').tobytes()); vs=c.vertex_array(S,[(q,'2f','q')]); vt=c.vertex_array(T,[(q,'2f','q')])
fm=c.framebuffer([c.renderbuffer((W,H),4,samples=4,dtype='f2')],c.depth_renderbuffer((W,H),samples=4)); tr=c.texture((W,H),4,dtype='f2'); fr=c.framebuffer([tr]); fo=c.framebuffer([c.renderbuffer((W,H),3)])
P['km']=km; P['hz']=a.haze
P['gain']=a.gain; P['relief']=a.relief
# تفادي تعارض الأسماء
def norm(v): return v/np.linalg.norm(v)
def frame(k,t):
    k=dict(lin=k,inout=k*k*(3-2*k),out=1-(1-k)**2,ramp=(k*.35+.65*(1/(1+np.exp(-14*(k-.5))))))[a.ease]
    v=K0+(K1-K0)*k; x,y,al,yw,pt=v; cam=np.array([x,y,z0+al]); yw,pt=np.radians(yw),np.radians(pt)
    f=np.array([np.sin(yw)*np.cos(pt),np.cos(yw)*np.cos(pt),-np.sin(pt)]); r=norm(np.cross(f,[0,0,1])); up=np.cross(r,f)
    V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=r,up,-f; V[:3,3]=-V[:3,:3]@cam; nn,ff=.05,120; F=1/np.tan(np.radians(a.fov)/2)
    Pm=np.array([[F*H/W,0,0,0],[0,F,0,0],[0,0,(ff+nn)/(nn-ff),2*ff*nn/(nn-ff)],[0,0,-1,0]]); m=Pm@V
    P['mvp'].write(m.T.astype('f4').tobytes()); S['inv'].write(np.linalg.inv(m).T.astype('f4').tobytes()); P['cam']=tuple(cam); P['t']=t
    fm.use(); fm.clear(0,0,0,1,depth=1); c.enable(moderngl.DEPTH_TEST); va.render(); vs.render(moderngl.TRIANGLE_STRIP); c.disable(moderngl.DEPTH_TEST)
    c.copy_framebuffer(fr,fm); fo.use(); tr.use(1); T['s']=1; vt.render(moderngl.TRIANGLE_STRIP); ta.use(1)
    return np.frombuffer(fo.read(components=3,alignment=1),'u1').reshape(H,W,3)[::-1]
K0=np.array(list(map(float,a.a.split(',')))); K1=np.array(list(map(float,(a.b or a.a).split(','))))
import time; t0=time.time()
if a.still>=0: cv2.imwrite(a.out,frame(a.still,a.still*a.dur)[:,:,::-1]); print(a.loc,'render',round(time.time()-t0,2))
else:
    N=round(a.dur*30); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',a.out],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i/(N-1),i/30).tobytes())
    p.stdin.close(); sys.exit(p.wait())
