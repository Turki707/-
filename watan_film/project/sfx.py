#!/usr/bin/env python3
"""المؤثرات والمكساج: موسيقى أصلية + أصوات حقيقية من اللقطات + مؤثرات مولّدة رياضياً -> build/mix.wav"""
import numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
from edit import *
SR=48000; N=int(SR*DUR); rng=np.random.default_rng(11); T=np.arange(N)/SR; X=np.zeros((N,2)); REAL=np.zeros((N,2))
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x,axis=0)
def put(t,s,g,pan=0,bus=None):
    bus=X if bus is None else bus; s=s if s.ndim==2 else np.stack([s,s],1); i=int(t*SR)
    if i<0: s=s[-i:]; i=0
    n=min(len(s),N-i); bus[i:i+n]+=s[:n]*g*np.array([1-max(pan,0),1+min(pan,0)])
def boom(d=3.2,f0=72,f1=30):
    t=np.arange(int(SR*d))/SR; f=f1+(f0-f1)*np.exp(-t*7); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.9); return np.tanh(1.8*(s+lp(rng.normal(0,1,len(t)),240)*np.exp(-t*7)*1.6))*.8
def whoosh(d=.9,lo=250,hi=5200,pk=.6):
    n=int(SR*d); t=np.linspace(0,1,n); w=rng.normal(0,1,(n,2)); a=bp(w,lo,lo*3); b=bp(w,hi/4,hi); e=np.where(t<pk,(t/pk)**2.6,((1-t)/(1-pk))**1.8)[:,None]; return (a*(1-t[:,None])+b*t[:,None]*.7)*e
def riser(d):
    n=int(SR*d); t=np.linspace(0,1,n); w=bp(rng.normal(0,1,(n,2)),500,6500); s=np.sin(2*np.pi*np.cumsum(90*2**(t*2.2))/SR)[:,None]; return (w*.5+s*.22)*(t**2.6)[:,None]
def jet(d=3.0,pk=.45):
    n=int(SR*d); t=np.linspace(0,1,n); w=rng.normal(0,1,(n,2)); e=np.exp(-((t-pk)/.2)**2); low=lp(w,420)*2.4; hi=bp(w,900,3600)*np.exp(-((t-pk+.04)/.11)**2)[:,None]*.8; p=np.stack([np.cos(t*np.pi/2),np.sin(t*np.pi/2)],1); return (low*e[:,None]+hi)*p*1.3
def heart():
    t=np.arange(int(SR*.9))/SR; g=lambda t0:np.where(t>t0,np.sin(2*np.pi*52*(t-t0))*np.exp(-np.maximum(t-t0,0)*17),0); return g(0)+.7*g(.28)
def clip(i,t0,d,f=None):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(d),'-i',f'../assets/video/dvids/{i}.mp4','-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    a=np.frombuffer(r,'f4').reshape(-1,2).astype(float); a=f(a) if f else a; k=min(int(.06*SR),len(a)//3); e=np.ones(len(a)); e[:k]=np.linspace(0,1,k); e[-k*3:]=np.linspace(1,0,k*3); a=a*e[:,None]; return a/max(np.abs(a).max(),1e-4)
# ريح الليل والصحراء
w=rng.normal(0,1,(N,2)); gust=.55+.45*np.sin(T*.7+np.sin(T*.31)*2); wind=(bp(w,110,520)*1.0+bp(w,520,1500)*.25*gust[:,None])*gust[:,None]
X+=wind*np.interp(T,[0,2,12,16,30,31,41,43,54,56,66,83.6,84.5,89.5,90],[0,.30,.24,.10,.08,.26,.22,.06,.05,.12,.08,.03,.16,.12,0])[:,None]
for t in(.6,2.1,3.6,5.1,6.6,8.1,9.6): put(t,heart(),.55)
# هدير المحركات الحقيقي من ساحة الطيران ليلاً
eng=clip(834405,170,13,lambda a:lp(a,1400)); put(20.9,eng,.34,bus=REAL); put(26.9,clip(834405,199,6,lambda a:lp(a,1400)),.34,bus=REAL)
# طلقات الدبابات: الصوت الأصلي مع دعم منخفض
put(54.0+.58-.06,clip(857623,74.01,2.2),.75,bus=REAL); put(54.58,boom(2.6,90,34),.55)
put(66.0+.36-.06,clip(857623,86.11,1.6),.75,bus=REAL); put(66.36,boom(2.6,90,34),.55)
put(57.0,clip(857623,264.3,2.4,lambda a:lp(a,2500)),.28,bus=REAL); put(67.5,clip(857623,269.1,1.8,lambda a:lp(a,2500)),.30,bus=REAL)
for t,g in((29.9,.20),(41.9,.34),(44.6,.22),(47.8,.34),(70.2,.40),(71.8,.42),(75.3,.36),(80.9,.36)): put(t,jet(3.2),g,rng.uniform(-.3,.3))
for k,s in enumerate(SHOTS):
    if s[7]=='whip': put(s[0]-.50,whoosh(.85),.42,(-1)**k*.3)
for a,b,*_ in TEXTS[:-1]: put(a-.35,whoosh(1.3,180,2600,.45),.14)
for t,g in((13.5,.32),(30,.30),(42,.50),(54,.6),(72,.75),(84,.95)): put(t,boom(),g)
for t,d,g in((13.5,1.8,.14),(42,2.2,.20),(54,2.8,.30),(72,2.8,.34),(83.45,3.2,.40)): put(t-d,riser(d),g)
n=int(SR*3.2); tt=np.arange(n)/SR; r=rng.normal(0,1,(n,2))*np.exp(-tt*2.2)[:,None]; r=bp(r,120,5200); r/=np.sqrt((r**2).sum(0)); wet=np.stack([fftconvolve(X[:,i]+REAL[:,i]*.7,r[:,i])[:N] for i in(0,1)],1)
fx=X+REAL+wet*.35; sc=wavfile.read('build/score.wav')[1]/32768.
env=np.convolve(np.abs(REAL).max(1),np.ones(4800)/4800,'same'); duck=1-.35*np.clip(env/.18,0,1)
m=sc*1.0*duck[:,None]+fx*.62; m*=np.interp(T,[0,.3,88.2,89.95,90],[0,1,1,0,0])[:,None]; m=np.tanh(m*.95)/1.02
wavfile.write('build/mix.wav',SR,(np.clip(m,-1,1)*32767).astype('i2')); print('ok',np.abs(m).max())
