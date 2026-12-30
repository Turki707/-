import numpy as np,json,subprocess,soundfile as sf,sys; sys.path.insert(0,'..')
from scipy.signal import butter,sosfilt,fftconvolve
from verses import V
SR=48000; rng=np.random.default_rng(0)
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout; x=np.frombuffer(r,np.float32).copy(); e=np.convolve(np.abs(x),np.ones(480)/480,'same'); i=np.nonzero(e>.006)[0]; return x[max(0,i[0]-1200):i[-1]+4000]
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x); lp=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output='sos'),x); hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
INTRO=7.0; t=INTRO; tl=[]; clips=[]
for i in range(19):
    a=load(f'tts/{i:02d}a.mp3'); b=load(f'tts/{i:02d}b.mp3'); s=t; ta=t+.55; tb=ta+len(a)/SR+.42; e=tb+len(b)/SR; clips+=[(ta,a),(tb,b)]; t=e+.80; tl.append(dict(s=s,a=[ta,ta+len(a)/SR],b=[tb,e],e=t))
OUT=t+6.0; json.dump(dict(intro=INTRO,verses=tl,total=OUT),open('timeline.json','w'),indent=1); N=int(OUT*SR)
vo=np.zeros(N)
for s,x in clips: i=int(s*SR); vo[i:i+len(x)]+=x
vo=hp(vo,70); vo=vo+.35*bp(vo,90,220)+.18*hp(vo,4500); g=np.sqrt(np.maximum(lp(vo**2,12),0)+1e-6).clip(1e-3); vo=vo*np.minimum(1,(.09/g)**.35)
n=int(2.4*SR); ir=np.stack([lp(rng.normal(size=n),5200)*np.exp(-np.arange(n)/SR*3.1) for _ in range(2)]); ir[:,:int(.028*SR)]=0; ir/=np.sqrt((ir**2).sum(1,keepdims=True)); wet=np.stack([fftconvolve(vo,ir[c])[:N] for c in(0,1)]); V2=vo[None]*np.ones((2,1))+wet*.20; V2/=np.abs(V2).max(); V2*=.88
# ---- music : maqam hijaz on D ; oud = karplus-strong
def ks(f,d,br=.5):
    n=int(d*SR); p=int(SR/f); b=lp(rng.uniform(-1,1,p),2500+3500*br); y=np.zeros(n); y[:p]=b; 
    for s in range(p,n,p):
        e=min(s+p,n); prev=y[s-p:e-p]; pr=np.concatenate([[y[s-p-1] if s>p else 0],prev[:-1]]) if len(prev) else prev; y[s:e]=.996*(.5*prev+.5*pr)
    y=y*np.exp(-np.arange(n)/SR*1.0); y=y+.5*bp(y,140,420); k=min(200,n); y[-k:]*=np.linspace(1,0,k); return y/np.abs(y).max()
D=73.42; sc=[0,1,4,5,7,8,10,12,13,16,17,19]; hz=lambda k,o=1:D*2**o*2**(sc[k]/12); M=np.zeros((2,N))
def add(buf,t0,x,g,pan=0):
    i=int(t0*SR); 
    if i>=N or i<0: return
    x=x[:N-i]; buf[0,i:i+len(x)]+=x*g*np.sqrt(.5-pan/2)*1.4; buf[1,i:i+len(x)]+=x*g*np.sqrt(.5+pan/2)*1.4
T=np.arange(N)/SR; dr=np.zeros((2,N))
for c in(0,1):
    for f,a in((D,.5),(D*1.5,.22),(D*2,.22),(D*3,.07)):
        for q in(-.12,.0,.15): dr[c]+=a*np.sin(2*np.pi*(f+q+c*.07)*T+rng.random()*6)*(.75+.25*np.sin(T*.21+f+c))
    dr[c]+=lp(rng.normal(size=N),180)*1.5
drum=np.zeros((2,N)); oud=np.zeros((2,N))
def dum(): n=int(.7*SR); q=np.arange(n)/SR; return np.sin(2*np.pi*(62*q+9*(1-np.exp(-q*28))))*np.exp(-q*6.5)+.10*lp(rng.normal(size=n),900)*np.exp(-q*45)
def tak(): n=int(.2*SR); q=np.arange(n)/SR; return bp(rng.normal(size=n),700,3800)*np.exp(-q*34)+.35*np.sin(2*np.pi*330*q)*np.exp(-q*40)
DU,TA=dum(),tak(); ph=[[0,2,3,2],[4,3,2,1,0],[4,5,4,3,2],[7,6,5,4],[4,6,5,4,3,2],[2,1,0],[0,4,3,4],[7,8,7,6,5,4]]
INT={7:1,8:2,12:1,13:2,14:2,15:3,16:1}   # drum intensity per verse (0-based)
def phr(t0,k,step,g):
    for j,q in enumerate(ph[k%8]): add(oud,t0+j*step+rng.normal()*.012,ks(hz(q),2.6,.4+.4*rng.random()),g*(1 if j==0 else .75),rng.uniform(-.35,.1))
phr(.5,0,.42,.9); phr(2.6,3,.40,.9); phr(4.6,1,.42,.9)
for i,v in enumerate(tl):
    add(oud,v['s'],ks(D*2,3.5,.3),.7); phr(v['s']+.15,i+2,.36,.42); phr(v['b'][0]-.45,i+5,.33,.42); add(oud,v['b'][1]-.1,ks(hz(0),3,.5),.55); add(oud,v['b'][1]+.12,ks(hz(4),3,.5),.42)
    z=INT.get(i,0); beat=.5 if z else 0; tt=v['s']
    if z:
        k=0
        while tt<v['e']-.05:
            s=k%8
            if s in(0,3,4): add(drum,tt,DU,.9 if s==0 else .6)
            if s in(2,6) or(z>1 and s in(1,5,7)): add(drum,tt,TA,.5 if s in(2,6) else .22,.25)
            k+=1; tt+=.25 if z>1 else .30
    else: add(drum,v['s'],DU,.75)
tt=tl[-1]['e']; phr(tt+.2,4,.45,.9); phr(tt+2.6,5,.6,.9); add(drum,tt,DU,.9); add(drum,OUT-2.2,DU,1)
ow=np.stack([fftconvolve(oud[c]+.4*drum[c],ir[c])[:N] for c in(0,1)])
# ---- foley
def env(a,b,f=.6): return np.clip((T-a+f)/f,0,1)*np.clip((b-T+f)/f,0,1)
wind=np.stack([bp(rng.normal(size=N),180,900)*(.45+.55*np.interp(T,np.arange(0,OUT+2,1.3),rng.random(int((OUT+2)/1.3)+1)[:len(np.arange(0,OUT+2,1.3))])) for _ in(0,1)]); fx=wind*.16
def hoof(lo=1): n=int(.16*SR); q=np.arange(n)/SR; return (np.sin(2*np.pi*(95*lo*q))*np.exp(-q*38)+.6*lp(rng.normal(size=n),1300)*np.exp(-q*55))
def hooves(a,b,per,off,g,lo=1):
    k=a
    while k<b:
        for o in off: add(fx,k+o*per+rng.normal()*.006,hoof(lo*rng.uniform(.85,1.15)),g*rng.uniform(.7,1),rng.uniform(-.3,.3))
        k+=per
S=lambda i:(tl[i]['s'],tl[i]['e'])
hooves(*S(0),36/24,(0,.16,.5,.66),.07,.6); hooves(*S(12),30/24,(0,.16,.5,.66),.10,.6); hooves(*S(13),.86,(0,.1,.5,.6),.20,.7); hooves(*S(14),1.,(0,.03,.5,.53),.26); hooves(*S(15),20/24,(0,.12,.38,.52),.34)
def crack(a,b,g):
    e=env(a,b); fx[:]+=np.stack([lp(rng.normal(size=N),420)]*2)*e*.10*g
    for _ in range(int((b-a)*9)): n=int(rng.uniform(.004,.02)*SR); add(fx,rng.uniform(a,b),hp(rng.normal(size=n),1400)*np.exp(-np.arange(n)/n*5),g*rng.uniform(.05,.35),rng.uniform(-.5,.5))
crack(0,INTRO+.3,.7); crack(*S(17),.7); crack(tl[-1]['e'],OUT,.7)
def ring(f0,d=3.5): n=int(d*SR); q=np.arange(n)/SR; return sum(a*np.sin(2*np.pi*f0*r*q)*np.exp(-q*k) for r,a,k in((1,.5,1.6),(2.76,.35,2.4),(5.4,.22,3.6),(8.9,.12,6)))+hp(rng.normal(size=n),3500)*np.exp(-q*26)*.5
add(fx,tl[6]['b'][0]-.35,ring(900),.16); add(fx,tl[6]['s']+.1,ring(1250),.09); add(fx,tl[8]['s']+.3,ring(1050,2),.12); add(fx,tl[8]['b'][0]-.3,ring(1400,2),.10)
def whoosh(): n=int(1.0*SR); q=np.linspace(0,1,n); return bp(rng.normal(size=n),250,1600)*np.sin(np.pi*q)**3
for v in tl[1:]: add(fx,v['s']-.5,whoosh(),.10,rng.uniform(-.4,.4))
duck=1-.45*np.clip(lp(np.abs(vo),3)/.05,0,1); mus=dr*.050+oud*.20+drum*.42+ow*.07
mix=V2+mus*duck*.62+fx*(.55+.45*duck)*.8; mix*=np.clip(T/1.2,0,1)*np.clip((OUT-T)/2.5,0,1); mix=np.tanh(mix*1.05); mix*=.93/np.abs(mix).max(); sf.write('aud/mix.wav',mix.T.astype(np.float32),SR); sf.write('aud/voice.wav',V2.T.astype(np.float32),SR); print(OUT)
