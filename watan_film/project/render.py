#!/usr/bin/env python3
"""render.py shots [i ...] | final | prev : لقطات ملوّنة ثم الدمج والنصوص."""
import sys,os,subprocess,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
from edit import *
W,H=1920,1080; cv2.setNumThreads(1); HANDLE=10
B='build/shots'; os.makedirs(B,exist_ok=True)
def src(i): return f'../assets/video/dvids/{i}.mp4' if isinstance(i,int) else f'../assets/video/{i}'
def nfr(k): return round((SHOTS[k+1][0] if k+1<len(SHOTS) else DUR)*FPS)-round(SHOTS[k][0]*FPS)
def tmap(sp,n):
    x=np.linspace(0,1,n); s=np.full(n,sp,float) if np.isscalar(sp) else np.interp(x,*zip(*sp)); return np.concatenate([[0],np.cumsum(s)[:-1]])/FPS
DIS=None; FLASHY=False
def lerp(a,b,f):
    """إطار وسيط بالتدفق البصري بين إطارين حقيقيين متجاورين"""
    global DIS; f=float(f)
    if f<.06: return a
    if f>.94: return b
    if DIS is None: DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    s=(W//2,H//2); ga,gb=(cv2.cvtColor(cv2.resize(v,s,interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY) for v in(a,b))
    fl=DIS.calc(ga,gb,None); bl=DIS.calc(gb,ga,None)
    df=np.abs(ga.astype(int)-gb)
    if df.mean()>22 or np.percentile(df,99.5)>(70 if FLASHY else 400): return a if f<.5 else b
    fl=cv2.resize(fl,(W,H))*2; bl=cv2.resize(bl,(W,H))*2; X,Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
    A=cv2.remap(a,X-fl[...,0]*f,Y-fl[...,1]*f,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); Bb=cv2.remap(b,X-bl[...,0]*(1-f),Y-bl[...,1]*(1-f),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(A,1-f,Bb,f,0)
# الأسلوب: (قوة المستويات، منحنى، تشبع، ظلال RGB، إضاءات RGB، تعريض، تظليل الأطراف)
G=dict(night=(.45,.30,1.02,(-.012,.004,.018),(.03,.006,-.03),1.18,.30),sky=(.80,.42,1.10,(-.02,.004,.028),(.05,.015,-.05),.93,.42),
 day=(.80,.45,1.22,(-.015,.008,.018),(.04,.012,-.045),.88,.40),desert=(.80,.48,.88,(-.02,.004,.026),(.035,.012,-.03),.84,.45),
 steel=(.75,.50,.80,(-.02,.006,.03),(.035,.012,-.03),.84,.50),nv=(.55,.45,.72,(-.02,.006,.02),(.0,.01,-.01),.92,.35),
 warm=(.70,.38,1.12,(-.012,.006,.014),(.05,.015,-.045),.95,.45),hero=(.85,.42,1.18,(-.02,.004,.035),(.07,.02,-.06),.95,.40))
yy,xx=np.mgrid[0:H,0:W].astype('f4'); R2=((xx/W-.5)**2*1.1+(yy/H-.5)**2*1.1)*2
def grade(im,g,lo,hi):
    st,cu,sa,sh,hl,ex,vg=G[g]; x=im.astype('f4')/255; L=lo*st; Hh=1-(1-hi)*st
    x=np.clip((x-L)/(Hh-L),0,1.15)*ex; l=x@np.array([.2126,.7152,.0722],'f4'); l3=l[...,None]
    x=l3+(x-l3)*sa; x=np.clip(x,0,1); x=x*(1-cu)+(x*x*(3-2*x))*cu
    x+=np.array(sh,'f4')*((1-np.clip(l3,0,1))**2)+np.array(hl,'f4')*np.clip(l3,0,1)**1.5
    s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(np.clip(s-.72,0,1),(0,0),14)*np.array([1.0,.72,.45],'f4')
    x+=cv2.resize(b,(W,H))*.55; x*=(1-vg*np.clip(R2,0,1)**1.3)[...,None]
    return (np.clip(x,0,1)*255+.5).astype('u1')
def enc(path,crf): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf',str(crf),'-threads','2',path],stdin=subprocess.PIPE)
def shot(k):
    global FLASHY; t0,i,tin,sp,ca,cb,g,tr=SHOTS[k]; FLASHY=g=='desert'; n=nfr(k)+(HANDLE if k+1<len(SHOTS) else 0); pre=HANDLE if k else 0
    tm=tmap(sp,n); s0=sp if np.isscalar(sp) else sp[0][1]; tm=np.concatenate([(np.arange(-pre,0))*s0/FPS,tm]); tm=np.maximum(tm+tin,0)
    f=src(i); r=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=avg_frame_rate','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip(); a,b=map(int,r.split('\n')[0].split('/')); fps=a/b
    st=max(tm[0]-.2,0); ln=tm[-1]-st+.5
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{st:.4f}','-i',f,'-t',f'{ln:.3f}','-vf',f'fps={r.split()[0]},scale={W}:{H}:flags=lanczos:in_color_matrix=bt709,setsar=1','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=W*H*6)
    buf={}; cnt=-1
    def get(j):
        nonlocal cnt
        while cnt<j:
            d=p.stdout.read(W*H*3)
            if len(d)<W*H*3: return buf[max(buf)]
            cnt+=1; buf[cnt]=np.frombuffer(d,'u1').reshape(H,W,3)
            for z in [q for q in buf if q<cnt-2]: del buf[z]
        return buf.get(j,buf[min(buf)])
    o=enc(f'{B}/{k:02d}.mp4',9); lv=None; prev=None; N=len(tm)
    for q,t in enumerate(tm):
        x=(t-st)*fps; j=int(x); A=get(j); Bn=get(j+1); im=lerp(A,Bn,x-j)
        e=np.clip((q-pre)/max(n-1,1),0,1); e=e*e*(3-2*e)*.5+e*.5; cx,cy,z=[u+(v-u)*e for u,v in zip(ca,cb)]
        w,h=W/z,H/z; x0=np.clip(cx*W-w/2,0,W-w); y0=np.clip(cy*H-h/2,0,H-h)
        im=cv2.warpAffine(im,np.float32([[1/z,0,x0],[0,1/z,y0]]),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        if z>1.02: im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0)
        l=cv2.resize(im,(160,90)).mean(2)/255; c=np.array([np.percentile(l,1),np.percentile(l,99.3)]); lv=c if lv is None else lv*.95+c*.05
        o.stdin.write(grade(im,g,lv[0],max(lv[1],lv[0]+.25)).tobytes())
    p.kill(); o.stdin.close(); o.wait(); return k,N
# ---------- النصوص ----------
from PIL import Image,ImageDraw,ImageFont
def layer(txt,size,style):
    """يرسم النص العربي متصلاً بمحرك RAQM ويعيد قناع ألفا مقصوصاً"""
    rows=txt.split('|'); ims=[]
    for r,s in enumerate(rows):
        sz=size if r==0 else int(size*.52); f=ImageFont.truetype('fonts/'+('ArefRuqaa-Bold.ttf' if style=='title' else 'ElMessiri-SemiBold.ttf'),sz,layout_engine=ImageFont.Layout.RAQM)
        im=Image.new('L',(W,int(sz*2.6))); ImageDraw.Draw(im).text((W//2,int(sz*1.3)),s,font=f,fill=255,anchor='mm',direction='rtl',language='ar'); a=np.array(im); y=np.where(a.any(1))[0]; ims.append(a[max(y[0]-4,0):y[-1]+5])
    gap=int(size*.24); hh=sum(i.shape[0] for i in ims)+gap*(len(ims)-1); out=np.zeros((hh,W),'f4'); y=0
    for i in ims: out[y:y+i.shape[0]]=i/255.; y+=i.shape[0]+gap
    return out
def text(fr,t,T,cache={}):
    a,b,txt,size,pos,style=T
    if not a<=t<b: return fr
    if txt not in cache:
        m=layer(txt,size,style); h=m.shape[0]; full=np.zeros((H,W),'f4'); y=int(pos*H-h/2); full[y:y+h]=m; xs=np.where(m.any(0))[0]
        g=np.linspace(0,1,h)[:,None]; col=np.zeros((H,W,3),'f4'); top,bot=(np.array([255,236,190]),np.array([214,164,84])) if style=='title' else (np.array([255,252,244]),np.array([240,222,188]))
        col[y:y+h]=(top*(1-g)+bot*g)[:,None,:]; col[:y]=top; col[y+h:]=bot; shd=cv2.GaussianBlur(full,(0,0),26); cache[txt]=(full,col,shd/max(shd.max(),1e-3),xs[0],xs[-1],y,h)
    full,col,shd,x0,x1,y,h=cache[txt]; d=t-a; e=b-t; In=1.1 if style!='title' else 1.5; p=np.clip(d/In,0,1); p=1-(1-p)**3; out=np.clip(e/(.45 if style!='title' else .9),0,1); op=out*out*(3-2*out)
    # كشف من اليمين لليسار مع اقتراب بطيء ووميض ضوئي يمر على الحروف
    s=(1.06-.06*p if style!='title' else 1.10-.10*p)+.012*d; edge=x1+120-(x1-x0+360)*p; M=np.float32([[s,0,W/2*(1-s)],[0,s,(y+h/2)*(1-s)]])
    m=cv2.warpAffine(full,M,(W,H)); sh=cv2.warpAffine(shd,M,(W,H)); w=np.clip((np.arange(W)-edge)/240,0,1).astype('f4'); m=m*w*op; sh=sh*w*op*(.55 if style!='title' else .35)
    bl=(1-p)*7
    if bl>.4: m=cv2.GaussianBlur(m,(0,0),bl)
    gx=W+300-(W+600)*np.clip((d-.9)/1.6,0,1); gl=np.exp(-((np.arange(W)-gx)/130)**2).astype('f4')*.5
    
    if style!='title': x_d=(1-.58*op*np.clip((np.arange(H)/H-(pos-.30))/.26,0,1)**1.4).astype('f4'); fr=fr*x_d[:,None,None]
    c=np.clip(col*(1)+255*gl[None,:,None]*.35,0,255); x=fr.astype('f4')*(1-sh[...,None]); x=x*(1-m[...,None])+c*m[...,None]
    glow=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); x+=glow[...,None]*np.array([255,205,130],'f4')*(.16+.25*(1-p))
    return np.clip(x,0,255)
# ---------- الدمج النهائي ----------
class Rd:
    def __init__(s,k): s.k=k; s.p=None; s.i=-1
    def get(s,j):
        if s.p is None: s.p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',f'{B}/{s.k:02d}.mp4','-vf',f"select='gte(n\\,{j})',scale=in_color_matrix=bt709",'-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=W*H*3); s.i=j-1
        while s.i<j:
            d=s.p.stdout.read(W*H*3)
            if len(d)==W*H*3: s.f=np.frombuffer(d,'u1').reshape(H,W,3)
            s.i+=1
        return s.f
ST=[round(s[0]*FPS) for s in SHOTS]
def hblur(im,k): k=int(k)|1; return cv2.blur(im,(k,3)) if k>2 else im
def compose(f0,f1,out,every=1):
    rd={k:Rd(k) for k in range(len(SHOTS))}; get=lambda k,f: rd[k].get(f-ST[k]+(HANDLE if k else 0)); o=enc(out,15 if every==1 else 18) if out.endswith('.mp4') else None; rng=np.random.default_rng(f0); noise=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f4'),(0,0),.8)*7 for _ in range(6)]
    for f in range(f0,f1,every):
        t=f/FPS; k=max(i for i in range(len(ST)) if ST[i]<=f); d=f-ST[k]; im=get(k,f); nk=k+1<len(ST); e=ST[k+1]-f if nk else 999; ntr=SHOTS[k+1][7] if nk else ''; tr=SHOTS[k][7]
        if tr=='dis' and d<HANDLE: a=(d+HANDLE)/(2*HANDLE); a=a*a*(3-2*a); im=cv2.addWeighted(get(k-1,f),1-a,im,a,0)
        elif ntr=='dis' and e<=HANDLE: a=(HANDLE-e)/(2*HANDLE); a=a*a*(3-2*a); im=cv2.addWeighted(im,1-a,get(k+1,f),a,0)
        if tr=='whip' and d<5: im=hblur(im,(5-d)**2*16); im=np.roll(im,int((5-d)**2*9),1)
        elif ntr=='whip' and e<=5: im=hblur(im,(6-e)**2*14); im=np.roll(im,-int((6-e)**2*8),1)
        x=im.astype('f4')
        if tr=='flash' and d<9: a=(1-d/9)**2; x=x*(1-.0*a)+np.array([255,236,205],'f4')*a*.85
        for s in SHAKE:
            q=t-s
            if 0<=q<.6: A=16*(1-q/.6)**2; M=np.float32([[1.03,0,-W*.015+A*np.sin(q*71)],[0,1.03,-H*.015+A*np.cos(q*59)]]); x=cv2.warpAffine(x,M,(W,H),borderMode=cv2.BORDER_REFLECT)
        if t>=84: x*=1-.62*np.clip((t-84)/1.0,0,1)
        for T in TEXTS: x=text(x,t,T)
        l=x.mean(2)/255; x=x+(noise[f%6]*(.35+.9*l*(1-l)*2))[...,None]
        x*=np.clip(t/1.6,0,1)*np.clip((DUR-t-.08)/1.3,0,1)
        if 83.45<=t<84: x*=np.interp(t,[83.45,83.8,84],[1,.12,.06])
        x=np.clip(x,0,255).astype('u1')
        if o: o.stdin.write(x.tobytes())
        else: cv2.imwrite(out.replace('%',f'{t:05.2f}'),cv2.resize(x,(640,360),interpolation=cv2.INTER_AREA)[:,:,::-1])
    if o: o.stdin.close(); o.wait()
    for r in rd.values():
        if r.p: r.p.kill()
    return out
if __name__=='__main__':
    c=sys.argv[1]; N=round(DUR*FPS)
    with ProcessPoolExecutor(4) as ex:
        if c=='shots':
            for r in ex.map(shot,map(int,sys.argv[2:]) if sys.argv[2:] else sorted(range(len(SHOTS)),key=lambda k:-nfr(k))): print(r,end=' ',flush=True)
        else:
            n=12; L=[round(i*N/n) for i in range(n+1)]
            if c=='prev': os.makedirs('build/prev',exist_ok=True); [x.unlink() for x in __import__('pathlib').Path('build/prev').glob('*.jpg')]; list(ex.map(compose,[(a+22)//23*23 for a in L[:-1]],L[1:],['build/prev/%.jpg']*n,[23]*n))
            else:
                for r in ex.map(compose,L[:-1],L[1:],[f'build/seg{i:02d}.mp4' for i in range(n)]): print(r,flush=True)
                open('build/segs.txt','w').write(''.join(f"file 'seg{i:02d}.mp4'\n" for i in range(n)))
