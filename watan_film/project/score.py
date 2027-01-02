#!/usr/bin/env python3
"""الموسيقى الأصلية للفيلم: 80 BPM، 30 مازورة = 90 ثانية. ينتج ستيمات WAV ثم score.wav."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, mido
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; BEAT=.75; BAR=3.0; DUR=90.0; N=int(SR*DUR)
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'build','stems'); os.makedirs(OUT,exist_ok=True)
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
rng=np.random.default_rng(7)
# نوتة: (زمن بالثواني، مدة، نغمة، شدة)
CH={'D':(38,[50,54,57,62]),'Eb':(39,[51,55,58,63]),'Gm':(43,[50,55,58,62]),'Cm':(36,[48,51,55,60]),
    'Bb':(34,[50,53,58,62]),'F':(41,[48,53,57,60]),'G':(43,[50,55,59,62])}
PROG=['D']*4+['D','D','Eb','D','Gm','D']+['Eb','Bb','Gm','D']+['Gm','Eb','Bb','F']+['Gm','Eb','Bb','F','Cm','Eb']+['Gm','Eb','F','F']+['G','G']
S={k:[] for k in['ostinato','pad','high','choir','horn','trumpet','lowbrass','ney','cello','taiko','timp','cym','bass','harp']}
def add(s,t,d,p,v): S[s].append((max(0,t+rng.normal(0,.004)),d,p,int(np.clip(v+rng.normal(0,3),1,127))))
for b,c in enumerate(PROG):
    t=b*BAR; root,ch=CH[c]; last=b>=28
    if last:
        if b==28:
            for s,ps,v in[('pad',ch+[67],100),('choir',ch+[67],100),('horn',[55,59,62],108),('trumpet',[67,71,74],98),('lowbrass',[31,43],112),('bass',[31,43],115),('high',[74,79],85)]:
                for p in ps: add(s,t,4.2,p,v)
        continue
    # وسائد الوتريات
    lvl=np.interp(b,[0,3,4,9,10,13,14,17,18,27],[28,48,50,66,50,58,64,84,92,112])
    if b>=1:
        for p in ch: add('pad',t,BAR*1.03,p,lvl)
    add('bass',t,BAR*1.02,root,lvl+8)
    if b>=10:
        cv=np.interp(b,[10,13,14,17,18,23,24,27],[66,84,52,70,78,92,100,116])
        for p in ch[:3]+[ch[1]+12]: add('choir',t,BAR*1.04,p,cv)
    # أوستيناتو
    if 4<=b<=9 or 14<=b<=27:
        full=b>=18; step=BEAT/4 if full else BEAT/2; n=int(round(BAR/step))
        pat=[0,2,1,2,3,2,1,2] if full else [0,2,1,2,3,2,1,2]
        for i in range(n):
            if b==27 and i*step>=2.25: break
            acc=14 if i%4==0 else 0
            v=np.interp(b,[4,9,14,17,18,27],[46,66,62,80,80,104])+acc
            add('ostinato',t+i*step,step*.85,ch[pat[i%8]],v)
            if b>=20: add('ostinato',t+i*step,step*.85,ch[pat[i%8]]+12,v-14)
    if 10<=b<=13:
        for i,k in enumerate([0,1,2,3,2,1]): add('harp',t+i*.5,1.2,ch[k]+12,54)
    if b>=22 and b<27: add('high',t,BAR*1.03,ch[3]+12,78); add('high',t,BAR*1.03,ch[2]+12,70)
    if b>=17:
        for p in(root,root+(12 if root<40 else -12)): add('lowbrass',t,(BAR if b<27 else 2.2)*.97,max(p,29),np.interp(b,[17,18,23,27],[62,84,92,114]))
def mel(s,bar,notes,v,oct=0):
    t=bar*BAR
    for d,p in notes:
        if p: add(s,t,d*BEAT*1.02,p+oct,v)
        t+=d*BEAT
# ناي حجازي في الافتتاح، تشيللو للشعب، نحاس للذروة
mel('ney',2,[(1,None),(1.5,69),(.5,70),(1,69),(.5,67),(.5,66),(2,62)],72)
mel('ney',8,[(1,74),(.5,75),(.5,74),(1,72),(1,70),(1.5,69),(.5,66),(2,62)],76)
mel('cello',14,[(1.5,55),(.5,58),(2,62),(1.5,63),(.5,62),(2,58),(1.5,62),(.5,65),(2,70),(1,69),(1,65),(2,60)],92)
H=[(1.5,67),(.5,69),(2,70),(1,67),(1,70),(2,75),(1.5,74),(.5,72),(2,70),(1,69),(1,70),(2,72),(1.5,75),(.5,74),(2,72),(1,70),(1,72),(2,79)]
mel('horn',18,H,100,-12); mel('trumpet',22,[(1.5,75),(.5,74),(2,72),(1,70),(1,72),(2,79)],84)
H2=[(1.5,79),(.5,77),(1,74),(1,70),(1.5,75),(.5,74),(1,70),(1,67),(1.5,69),(.5,70),(1,72),(1,77),(1,77),(1,81),(1,84)]
mel('trumpet',24,H2,104); mel('horn',24,H2,108,-12)
# إيقاع
for b in range(4,28):
    t=b*BAR
    if 10<=b<=13: continue
    if b<10: hits=[(0,92),(1.5,58),(2,76),(3,64),(3.5,54)]; k=np.interp(b,[4,9],[.55,.85])
    elif b<18: hits=[(0,100),(1,58),(1.5,74),(2,90),(2.5,60),(3,78),(3.5,70)]; k=np.interp(b,[14,17],[.7,1])
    else: hits=[(0,118),(.5,66),(.75,70),(1,92),(1.5,100),(2,112),(2.5,76),(2.75,80),(3,100),(3.25,74),(3.5,92),(3.75,88)]; k=1
    for bt,v in hits:
        if b==27 and bt>=3: break
        add('taiko',t+bt*BEAT,.6,[41,45,48][int(bt*4)%3],v*k)
        if b>=18 and v>=100: add('taiko',t+bt*BEAT,.8,36,v)
    if b>=17 and not(b==27): add('timp',t,1,max(CH[PROG[b]][0],36),100); add('timp',t+2*BEAT,1,max(CH[PROG[b]][0],36),80)
def roll(s,t0,t1,p,v0,v1,r=14):
    for x in np.arange(t0,t1,1/r): add(s,x,.15,p,np.interp(x,[t0,t1],[v0,v1]))
roll('timp',51,54,41,20,112); roll('timp',69,72,39,30,112); roll('timp',78,83.2,41,20,122); roll('timp',28.5,30,38,10,58)
for t in(12,54,66,72,84): add('cym',t,3,49,112 if t>50 else 70)
for a,z in((51,54),(69.7,72),(80,83.2)): roll('cym',a,z,59,12,80,16)
for t in(54,72,84): add('taiko',t,2,31,127); add('timp',t,2,43,125)
PR=dict(ostinato=48,pad=48,high=48,choir=52,horn=60,trumpet=56,lowbrass=57,ney=77,cello=42,taiko=116,timp=47,cym=None,bass=43,harp=46)
def render(s):
    mf=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); mf.tracks.append(tr)
    c=9 if s=='cym' else 0
    tr.append(mido.MetaMessage('set_tempo',tempo=750000)); tr.append(mido.Message('program_change',channel=c,program=48 if s=='cym' else PR[s]))
    ev=[]
    for t,d,p,v in S[s]: ev+=[(t,1,p,v),(t+d,0,p,0)]
    ev.sort(key=lambda e:(e[0],e[1])); q=0
    for t,on,p,v in ev:
        k=round(t/BEAT*960); tr.append(mido.Message('note_on' if on else 'note_off',channel=c,note=int(p),velocity=int(v),time=k-q)); q=k
    m=f'{OUT}/{s}.mid'; mf.save(m); w=f'{OUT}/{s}.wav'
    subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','0.5','-r',str(SR),'-F',w,SF,m],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x=wavfile.read(w)[1].astype(np.float64)/32768; y=np.zeros((N,2)); n=min(N,len(x)); y[:n]=x[:n]; return s,y
# عود بخوارزمية Karplus-Strong
def pluck(f,d,v):
    n=int(SR*d); P=int(SR/f); buf=rng.uniform(-1,1,P); buf=np.convolve(buf,np.ones(5)/5,'same'); k=int(P*.18); buf=buf-np.roll(buf,k)
    out=np.zeros(n); 
    for i in range(0,n,P):
        m=min(P,n-i); out[i:i+m]=buf[:m]; buf=.996*(.5*buf+.5*np.roll(buf,1))
    out*=np.exp(-np.arange(n)/SR*1.5); return out*v
def oud():
    y=np.zeros(N+SR*4)
    ph=[(0,50),(.75,57),(1,58),(1.5,57),(2,54),(2.5,55),(3,57),(3.5,54)]; ph2=[(0,62),(.5,63),(.75,62),(1,60),(1.5,58),(2,57),(2.25,58),(2.5,57),(3,55),(3.5,54)]
    ev=[(3.0,50,.5),(3.75,57,.35),(4.5,54,.4),(5.25,51,.35),(6,50,.55)]
    for b in range(4,10):
        for bt,p in(ph if b%2==0 else ph2): ev.append((b*BAR+bt*BEAT,p,.8 if bt==0 else .6))
    for i in range(4): ev.append((30+i*3,[51,58,55,50][i],.35))
    for t,p,v in ev:
        for det in(0,.06):
            a=pluck(440*2**((p+det-69)/12),2.6,v); i=int((t+det*.1)*SR); y[i:i+len(a)]+=a
    y=y[:N]; return np.stack([y,np.roll(y,90)],1)*.5
def ir(sec,lp,seed):
    r=np.random.default_rng(seed); n=int(SR*sec); t=np.arange(n)/SR; x=r.normal(0,1,(n,2))*np.exp(-t*6.5/sec)[:,None]
    x=sosfilt(butter(2,[140,lp],'band',fs=SR,output='sos'),x,axis=0); x[:int(.018*SR)]*=.1; return x/np.sqrt((x**2).sum(0))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: st=dict(ex.map(render,S))
    st['oud']=oud()
    G=dict(ostinato=.75,pad=.85,high=.5,choir=.95,horn=1.0,trumpet=.62,lowbrass=.8,ney=.62,cello=1.0,taiko=1.25,timp=1.0,cym=.55,bass=.9,harp=.55,oud=.8)
    PAN=dict(ostinato=-.25,horn=-.3,trumpet=.25,lowbrass=.3,cello=.3,harp=-.4,ney=.1,oud=-.1)
    SEND=dict(ney=.6,choir=.5,oud=.35,taiko=.28,timp=.3,horn=.45,trumpet=.4,harp=.5)
    dry=np.zeros((N,2)); wet=np.zeros((N,2))
    for k,x in st.items():
        rms=np.sqrt((x[np.abs(x).sum(1)>1e-3]**2).mean()) if np.abs(x).max()>0 else 1
        x=x*G[k]*.06/rms; p=PAN.get(k,0); x=x*np.array([1-max(p,0),1+min(p,0)])
        print(k,round(20*np.log10(rms),1)); dry+=x; wet+=x*SEND.get(k,.35)
    R=ir(3.4,6500,3); wet=np.stack([fftconvolve(wet[:,i],R[:,i])[:N] for i in(0,1)],1)
    mix=dry+wet*.9
    t=np.arange(N)/SR
    # صمت قصير قبل الضربة الختامية + تلاشي النهاية
    g=np.interp(t,[0,83.3,83.7,83.99,84,86.5,89.9,90],[1,1,.12,.05,1,1,.0,.0]); mix*=g[:,None]
    mix=sosfilt(butter(2,28,'high',fs=SR,output='sos'),mix,axis=0)
    mix/=np.abs(mix).max()/.95; wavfile.write(f'{HERE}/build/score.wav',SR,(mix*32767).astype(np.int16))
