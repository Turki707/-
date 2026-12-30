import numpy as np,cv2,os,sys,glob,json,math
cv2.setNumThreads(1)
W,H,FPS=1080,1920,24; F=2544.; HY=1144; OX,OY=80,120
R=np.random.default_rng(1)
def rgba(p):
    a=cv2.imread(p,-1); assert a is not None,p
    a=a[...,[2,1,0,3]].astype(np.float32)/255; a[...,:3]=a[...,:3]*a[...,3:]; return a   # premult
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(h,w,cell,oc=6,seed=0,wrap=True):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1;n=0
    for i in range(oc):
        gh,gw=max(2,int(h/cell)),max(2,int(w/cell)); g=r.random((gh,gw)).astype(np.float32); g=np.pad(g,2,mode='wrap'); s=cv2.resize(g,(int(w*(gw+4)/gw),int(h*(gh+4)/gh)),interpolation=cv2.INTER_CUBIC); y0,x0=int(2*h/gh),int(2*w/gw); o+=a*s[y0:y0+h,x0:x0+w]; n+=a; a*=.52; cell=max(cell/2,2)
    return o/n
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
_c={}
def cached(k,f):
    if k not in _c: _c[k]=f()
    return _c[k]
def sky(st,t,dx=0,push=0):
    """st: top,mid,hor colours; sun(x,y,strength,col); clouds amt, cloud lit/shadow; stars"""
    hy=HY+30; u=np.clip(yy[:,0]/hy,0,1.1)[:,None]
    a,b,c=[np.array(st[k],np.float32) for k in('top','mid','hor')]
    col=np.where(u<.6,a+(b-a)*ss(0,.6,u),b+(c-b)*ss(.6,1.0,u))[:,None,:]*np.ones((1,W,1),np.float32)
    col=np.repeat(col.reshape(H,1,3),W,1).astype(np.float32) if col.shape[1]!=W else col.astype(np.float32)
    if st.get('stars'):
        S=cached('stars',lambda:mkstars()); tw=.75+.25*np.sin(t*2.3+S[1]*40); col+= (S[0]*tw*st['stars']*(1-ss(.65,1,u)))[...,None]*np.array([.9,.95,1.1],np.float32)
    sx,sy,ss_,sc=st['sun']; sx+=dx; d=np.sqrt((xx-sx)**2+((yy-sy)*1.05)**2); sc=np.array(sc,np.float32)
    col+=(np.exp(-d/420)*.55+np.exp(-d/130)*.55)[...,None]*sc*ss_
    if st.get('disc'): col+=ss(st['disc']+3,st['disc']-3,d)[...,None]*sc*st.get('discp',1.6)
    if st.get('cl'):
        T=cached('cloud%d'%st.get('cs',0),lambda:mkcloud(st.get('cs',0))); th,tw=T.shape
        p=np.clip((hy+90-yy)/hy,.05,None); q=1/(p*1.5+.10)
        mx=((xx-540)*q*.62+300+t*st.get('cv',9)*1.0+dx*.3)%tw; my=(q*430+t*2)%th
        n=cv2.remap(T,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); m2=cv2.remap(T,(mx+(sx-540)*.03+8)%tw,(my+14)%th,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        cov=st['cl']; al=ss(1-cov,1-cov+.26,n)*st.get('ca',.9)*ss(.055,.16,p); lit=np.clip((n-m2)*3.2+.45,0,1)[...,None]
        cc=np.array(st['csh'],np.float32)*(1-lit)+np.array(st['clit'],np.float32)*lit; cc=cc+np.exp(-d/420)[...,None]*sc*ss_*.4
        col=col*(1-al[...,None])+cc*al[...,None]
    return col
def mkcloud(s):
    n=noise(1024,2048,360,8,20+s); m=noise(1024,2048,130,6,40+s); n=n*.72+m*.28; n=(n-n.min())/(n.max()-n.min()); r=np.argsort(np.argsort(n.ravel()[::37])); return ss(.12,.92,n).astype(np.float32)
def mkstars():
    s=np.zeros((H,W),np.float32); r=np.random.default_rng(3); k=np.zeros((H,W),np.float32)
    for i in range(1100):
        x,y=r.integers(2,W-2),r.integers(2,HY); b=r.random()**5; cv2.circle(s,(int(x),int(y)),1 if b<.6 else 2,float(.25+b),-1,cv2.LINE_AA)
    mw=noise(H,W,300,6,9)*np.exp(-((xx*.75+yy*.62-900)/230)**2); return cv2.GaussianBlur(s,(0,0),.8)*1.5+mw*.16,r.random((H,W)).astype(np.float32)
class Plate:
    def __init__(s,name,fogc,fogd,gain=1,tint=(1,1,1),maxfog=.93):
        a=rgba(f'plate/{name}.png'); z=cv2.imread(f'plate/{name}_z.png',-1); z=z[...,:3].max(-1).astype(np.float32)/65535 if z.ndim==3 else z.astype(np.float32)/65535
        d=10**(z*4); d[z<=0.001]=9000; d=cv2.resize(d,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_NEAREST); s.fogc=np.array(fogc,np.float32); s.fogd=fogd; s.mf=maxfog; s.gain=gain*np.array(tint,np.float32)
        f=s.fog(d)[...,None]; a[...,:3]=a[...,:3]*s.gain*(1-f)+s.fogc*f*a[...,3:]; s.a=a; s.d=d
        s.ds=cv2.GaussianBlur(cv2.erode(np.minimum(d,3000),np.ones((13,13))),(0,0),4.5)
    def fog(s,d): return s.mf*(1-np.exp(-np.maximum(d-6,0)/s.fogd))
    def draw(s,dx,dz,dy=0):
        u=xx+OX-(540+OX); v=yy+OY-(HY+OY); D=s.ds; h,w=D.shape; mu=u;mv=v
        for _ in range(3):
            dd=cv2.remap(D,np.clip(mu+540+OX,0,w-1),np.clip(mv+HY+OY,0,h-1),cv2.INTER_LINEAR); q=np.maximum(dd-dz,.6)/dd; mu=u*q+F*dx/dd; mv=v*q-F*dy/dd
        return cv2.remap(s.a,mu+540+OX,mv+HY+OY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    def ground(s,X,d):
        """source-row where depth d meets the ground under world X -> height below cam"""
        c=int(np.clip(540+OX+F*X/d,0,s.d.shape[1]-1)); col=s.d[HY+OY-40:,max(0,c-6):c+7]; col=np.median(col,1); i=np.nonzero(col<=d)[0]; r=i[0] if len(i) else len(col)-1
        return (r-40)*d/F
    def pos(s,X,d,dx,dz,dy=0,g=None): 
        g=s.ground(X,d) if g is None else g; q=max(d-dz,.6); return 540+F*(X-dx)/q,HY+F*(g+dy)/q,F/q
SC=dict(ride=(4.7,.25,1.35),trot=(3.1,.1,1.15),hstand=(2.9,.15,1.15),oryx=(3.2,.15,1.35),howdah=(4.1,.45,1.85),camel=(3.6,.45,1.35),crun=(4.1,.45,1.8),cstand=(3.6,.45,1.35),man=(2.15,-.15,.98),spear=(2.75,-.1,1.33),sword=(2.8,0,1.33),give=(2.15,0,.98),point=(2.15,0,.98),woman=(2.3,-.25,.95),mock=(2.15,-.2,.95))
def sprite(name,i):
    fs=cached('ls_'+name,lambda:sorted(glob.glob(f'spr/{name}_*.png'))); n=len(fs); i=i%n; return cached(('s',name,int(i)),lambda:(rgba(fs[int(i)])*255+.5).astype(np.uint8)).astype(np.float32)/255
def over(img,sp,M,add=False,blur=0,alpha=1):
    """affine M maps sprite->img ; writes only in bbox"""
    h,w=sp.shape[:2]; c=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]],np.float32)@M.T; pad=int(blur*3)+2
    x0,y0=np.floor(c.min(0)).astype(int)-pad; x1,y1=np.ceil(c.max(0)).astype(int)+pad; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,img.shape[1]),min(y1,img.shape[0])
    if x1<=x0 or y1<=y0: return
    m=M.copy(); m[0,2]-=x0; m[1,2]-=y0; sc=np.sqrt(abs(np.linalg.det(m[:,:2]))); s2=sp
    if sc<.55: 
        k=1/sc/2; s2=cv2.GaussianBlur(sp,(0,0),k*.62)
    o=cv2.warpAffine(s2,m,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    if blur: o=cv2.GaussianBlur(o,(0,0),blur)
    o=o*alpha
    if add: img[y0:y1,x0:x1]+=o[...,:3]
    else: img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-o[...,3:])+o[...,:3]
def actor(img,P,name,ph,X,d,cam=(0,0,0),flip=False,scale=1,shade=(1,1,1),shadow=(-.9,.22,.5),g=None,alpha=1,ink=0,sink=0,raw=False,lift=0,mirror=False):
    """ph: frame float index; sink metres hidden below the ground"""
    sp=sprite(name,ph); sc,cx,cz=SC[name]; h,w=sp.shape[:2]; ppm=max(w,h)/sc
    if g is None and P is not None: g=P.ground(X,d)
    dx,dz,dy=cam; q=max(d-dz,.6); x=540+F*(X-dx)/q; y=HY+F*(g+dy)/q; k=F/q*scale; s=k/ppm; f=-1 if flip else 1
    ax=w/2-cx*ppm; ay=h/2+cz*ppm-sink*ppm   # foot anchor in sprite px
    if sink: sp=sp.copy(); e=int(ay); sp[e:]=0; sp[max(0,e-14):e]*=np.linspace(1,0,min(14,e),dtype=np.float32)[:,None,None]
    if shadow:
        over(img,cached('cs',lambda:np.dstack([np.zeros((64,64,3),np.float32),np.exp(-((xx[:64,:64]-32)**2+(yy[:64,:64]-32)**2)/260.)*ss(32,24,np.hypot(xx[:64,:64]-32,yy[:64,:64]-32))])),np.array([[k*(.9 if ppm>240 or name in('spear','sword') else 2.4)/64,0,x-k*(.45 if ppm>240 or name in('spear','sword') else 1.2)],[0,k*.30/64,y-k*.16]],np.float32),alpha=.55*alpha)
        kx,ky,st=shadow; sh=np.zeros_like(sp); sh[...,3]=sp[...,3]
        A=np.array([[f*s,-kx*s,x-f*s*ax+kx*s*ay],[0,-ky*s,y+ky*s*ay]],np.float32); over(img,sh,A,blur=max(1.2,k*.012),alpha=st*alpha)
    fg=P.fog(d) if P is not None else 0; col=sp.copy(); a=sp[...,3:]; c=sp[...,:3]*np.array(shade,np.float32)
    if ink: c=c*(1-ink)
    fc=P.fogc if P is not None else 0; col[...,:3]=c*(1-fg)+fc*fg*a
    M=np.array([[f*s,0,x-f*s*ax],[0,s,y-s*ay-lift*k]],np.float32); over(img,col,M,alpha=alpha); return x,y,k
def puff():
    r=np.exp(-((xx[:256,:256]-128)**2+(yy[:256,:256]-128)**2)/(2*46**2)); n=noise(256,256,90,5,7); a=np.clip(r*(n*2.0-.35),0,1)*ss(126,95,np.sqrt((xx[:256,:256]-128)**2+(yy[:256,:256]-128)**2)); return a.astype(np.float32)
def dustp(img,x,y,r,col,al,rot=0):
    a=cached('puff',puff); sp=cached(('pf',tuple(col)),lambda:np.dstack([a[...,None]*np.array(col,np.float32),a])); c,s=math.cos(rot)*r/128,math.sin(rot)*r/128; over(img,sp,np.array([[c,-s,x-128*c+128*s],[s,c,y-128*s-128*c]],np.float32),alpha=al)
def trail(img,t,x,y,k,col,spd,n=26,al=.5,rate=9.,size=.5,seed=0,dirn=-1):
    r=np.random.default_rng(seed); j=r.random((400,4)); a0=math.floor(t*rate)
    for i in range(int(a0)-n,int(a0)+1):
        age=t-i/rate; q=j[i%400]
        if age<0: continue
        L=n/rate; u=age/L; px=x+dirn*spd*k*age+(q[0]-.5)*1.6*k; py=y-(.05+.65*u*(.4+q[1]))*k+(q[3]-.5)*.15*k; dustp(img,px,py,(size*(.5+2.2*u)*(.6+.8*q[2]))*k,col,al*max(0,1-u)**1.4*min(1,age*8),q[2]*6)
def motes(img,t,n=70,col=(1,.85,.6),al=.5,vx=26,vy=-10,seed=2,size=1):
    r=np.random.default_rng(seed); q=r.random((n,5)); L=np.zeros((H//2,W//2),np.float32)
    for a in q:
        z=.4+1.6*a[2]; x=(a[0]*W+t*vx*z+18*math.sin(t*.7+a[3]*9))%(W+80)-40; y=(a[1]*H+t*vy*z+14*math.sin(t*.9+a[4]*9))%(H+80)-40; cv2.circle(L,(int(x*8/2),int(y*8/2)),int(size*(1.0+2.2*a[2]**3)*8/2*1.2),float((.25+.75*a[3])*(.6+.4*math.sin(t*2+a[4]*20))),-1,cv2.LINE_AA,3)
    L=cv2.GaussianBlur(L,(0,0),1.3); img+=cv2.resize(L,(W,H))[...,None]*np.array(col,np.float32)*al
def embers(img,t,x,y,n=60,al=1.3,h=900):
    q=cached('emb',lambda:np.random.default_rng(8).random((n,5))); L=np.zeros((H,W),np.float32)
    for a in q:
        life=2+3*a[0]; u=((t+a[1]*9)/life)%1; px=x+(a[2]-.5)*60+math.sin(u*7+a[3]*9)*40*u+(a[4]-.4)*220*u; py=y-h*u**.9*(.4+.6*a[3]); cv2.circle(L,(int(px),int(py)),1+int(2*a[4]),float((1-u)*(.6+.4*math.sin(t*20+a[1]*50))),-1,cv2.LINE_AA)
    L=L+cv2.GaussianBlur(L,(0,0),5)*1.6; img+=L[...,None]*np.array([1.,.45,.12],np.float32)*al
def fire(img,t,x,y,s):
    N=cached('fn',lambda:noise(512,256,46,5,31)); w,h=int(210*s),int(330*s); Y,X=np.mgrid[0:h,0:w].astype(np.float32); v=1-Y/h; u=(X/w-.5)*2
    n=cv2.remap(N,(X/w*180+20*np.sin(t*3+v*5))%256,((Y/h)*230+t*330)%512,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); n2=cv2.remap(N,(X/w*90+77)%256,((Y/h)*120+t*210)%512,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    f=np.clip(1.30-np.abs(u+.35*(n2-.5)*v*2)*(1.15+1.9*v)-v*1.05+(n-.5)*1.9*(v+.18),0,1.5)*ss(0,.06,v); c=np.dstack([np.clip(f*2.3,0,1.6),np.clip(f*f*1.35,0,1.2),np.clip(f**3.5*.55,0,.7)])
    for a,b,c_,d_ in((-95,14,60,-26),(90,16,-62,-24),(-40,26,48,-4)):
        for wd,cl in((26,(.05,.03,.02)),(12,(.22,.10,.04))): cv2.line(img,(int(x+a*s),int(y+b*s)),(int(x+c_*s),int(y+d_*s)),cl,int(wd*s),cv2.LINE_AA)
    x0,y0=int(x-w/2),int(y-h); X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+w,W),min(y0+h,H); img[Y0:Y1,X0:X1]+=c[Y0-y0:Y1-y0,X0-x0:X1-x0]
    fl=.85+.15*math.sin(t*13)+.10*math.sin(t*23.7+1); d=np.sqrt((xx-x)**2+((yy-y+30*s))**2); img+=np.exp(-d/(230*s))[...,None]*np.array([.36,.14,.03],np.float32)*fl
    return fl
def rays(img,sx,sy,al,t,col=(1,.8,.5)):
    N=cached('rn',lambda:noise(8,1024,60,4,13)[4]); a=np.arctan2(yy[::4,::4]-sy,xx[::4,::4]-sx); r=np.sqrt((yy[::4,::4]-sy)**2+(xx[::4,::4]-sx)**2); v=np.interp((a*150+t*5)%1024,np.arange(1024),N)*.6+np.interp((a*260-t*7+300)%1024,np.arange(1024),N)*.4; v=ss(.42,.72,v)*np.exp(-r/900); img+=cv2.resize(v.astype(np.float32),(W,H))[...,None]*np.array(col,np.float32)*al
def finish(img,t,vig=.42,bloom=.35,sat=1.06,con=1.10,lift=(.012,.008,.012),grain=.018,gain=1.):
    img=np.maximum(img*gain,0); s=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA); b=np.maximum(s-.62,0); b=cv2.GaussianBlur(b,(0,0),7)+cv2.GaussianBlur(b,(0,0),26)*.9; img=img+cv2.resize(b,(W,H))*bloom
    img=np.where(img<.7,img,.7+.3*np.tanh((img-.7)/.3*.8)); l=img@np.array([.3,.59,.11],np.float32); img=l[...,None]+(img-l[...,None])*sat; img=(np.clip(img,0,1)-.42)*con+.42
    img=img+np.array(lift,np.float32); V=cached('vig',lambda:np.clip(((xx-540)/760)**2+((yy-960)/1180)**2,0,2)); img=img*(1-vig*ss(.25,1.5,V))[...,None]
    g=cached('grain',lambda:cv2.GaussianBlur(np.random.default_rng(2).normal(size=(H+256,W+256)).astype(np.float32),(0,0),.7)*1.7); r=int(t*FPS+.5); a,b_=(r*97)%256,(r*61)%256; img=img+g[a:a+H,b_:b_+W,None]*grain
    return np.clip(img,0,1)
class Track:
    """lateral tracking shot: ground rows scroll by true perspective, props pass by depth"""
    def __init__(s,plate,fogc,fogd,props,cz=1.6,hills=None,tint=(1,1,1),seed=0,dens=70,near=6.5,span=(4.2,90)):
        s.cz=cz; s.fogc=np.array(fogc,np.float32); s.fogd=fogd; T=cv2.imread(f'plate/{plate}.png')[...,::-1].astype(np.float32)/255*np.array(tint,np.float32); s.T=T; r=np.random.default_rng(seed); s.pr=[]
        for _ in range(dens): d=span[0]*(span[1]/span[0])**(r.random()**.8); n=props[r.integers(len(props))]; s.pr.append((d,r.random(),n,r.random(),r.random()<.5))
        s.pr.sort(key=lambda q:-q[0]); s.hills=hills
    mf=.93
    def fog(s,d): return .93*(1-np.exp(-np.maximum(d-6,0)/s.fogd))
    def ground(s,X,d): return s.cz
    def base(s,img,X,shutter):
        v=np.arange(HY+2,H,dtype=np.float32); d=F*s.cz/(v-HY); th,tw=s.T.shape[:2]; ppm=128.; acc=0; n=4; Y=np.repeat(((d*ppm)%th)[:,None],W,1)
        for i in range(n):
            wx=X+shutter*(i/n-.5)+(np.arange(W,dtype=np.float32)[None]-540)*(d/F)[:,None]; acc=acc+cv2.remap(s.lod(0),((wx*ppm)%tw).astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        far=cv2.remap(s.lod(1),((wx*ppm/8)%(tw/8)).astype(np.float32),(Y/8).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); k=ss(10,26,d)[:,None,None]; g=(acc/n)*(1-k)+far*k
        f=s.fog(d)[:,None,None]; img[HY+2:]=g*(1-f)+s.fogc*f
    def lod(s,i): return s.T if i==0 else cached(('lod',id(s)),lambda:cv2.resize(cv2.GaussianBlur(s.T,(0,0),3),(s.T.shape[1]//8,s.T.shape[0]//8),interpolation=cv2.INTER_AREA))
    def props(s,img,X,shutter,dmin,dmax,shade=1.):
        for d,u,n,z,fl in s.pr:
            if not dmin<=d<dmax: continue
            span=max(16,d*1.4+8); x=((u*span*3-X)%span)-span/2; sp=cached('p_'+n,lambda:rgba(f'prop/{n}.png')); sc,cz_=dict(ac=(8.6,2.9),td=(2.,.45),tg=(2.,.45),rb=(2.3,.1),rk=(2.3,.1))[n[:2]]
            if n[:2]=='ac' and d<18: continue
            h,w=sp.shape[:2]; k=F/d*(dict(ac=1,td=.55,tg=.6,rb=.35,rk=.22)[n[:2]])*(.6+.8*z); q=k/(w/sc); f=-1 if fl else 1; fg=s.fog(d); c=sp.copy(); c[...,:3]=c[...,:3]*shade*(1-fg)+s.fogc*fg*c[...,3:]; ay=h/2+cz_*(w/sc); y=HY+F*s.cz/d; mb=shutter*F/d
            if mb>4: m=int(min(mb*(w/sc)/k,90)); c=cv2.blur(c,(max(1,m),1))
            sh=np.zeros_like(c); sh[...,3]=c[...,3]; X0=540+F*x/d; over(img,sh,np.array([[f*q,.9*q,X0-f*q*w/2-.9*q*ay],[0,-.2*q,y+.2*q*ay]],np.float32),blur=2,alpha=.4*(1-fg)); over(img,c,np.array([[f*q,0,X0-f*q*w/2],[0,q,y-q*ay]],np.float32))
def hillstrip(img,seed,col,y,amp,shift,al=1):
    N=cached(('hs',seed),lambda:(lambda n:(1-np.abs(2*n-1)))(noise(16,4096,700,7,seed)[8])); e=y-amp*np.interp((np.arange(W)+shift)%4096,np.arange(4096),N); m=np.clip(yy-e[None],0,1)*(yy<HY+4)*al; g=np.clip((yy-e[None])/(amp*1.1),0,1)[...,None]; c=np.array(col[0],np.float32)*(1-g)+np.array(col[1],np.float32)*g; img[:]=img*(1-m[...,None])+c*m[...,None]
