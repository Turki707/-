import sys; sys.path.insert(0,'..')
from comp import *; from comp import _c; from verses import V
from PIL import Image,ImageDraw,ImageFont
TL=json.load(open('timeline.json')); INTRO=TL['intro']; TOT=TL['total']; VS=TL['verses']
MEAN=[q.replace('«','').replace('»','') for q in ["هجرتنا «جنوب»؛ صعدنا نحن، ومال بها وادي قضيب","لم أرَ مثلها صباح «براق ثجر»، ولستُ آثماً في قولي","ولا مثلها عند «أنيف فرع»، وعليّ نذرُ ناقةٍ إن كذبت","ولا مثلها في «وحاف لُبن»، يزيد حُسنَها كرمٌ وطيب","ومع ذلك سخرت وقالت: أبهِ جنون؟","إن كبرتُ فأقراني كبروا معي، وشبابُ جنوب جديد","وإن كبرتُ، فقَسَماً لا يفارق السيفُ عاتقي","ورُبّ شامخ النظرة، ربيبِ ثروةٍ وعددٍ يُهاب","أخذتُ ثأري منه ولم أُبطئ","ولولا ما أُجرّعه من الغيظ لبانت في وجهه ندوبي","إن شابت الرؤوس فذاك الزمن، والصغار مصيرهم المشيب","كأن سحائب الصيف الرائحة «جنوب» وغصنُها الغضّ","ورُبّ ناقةٍ سريعة سيّرتُها على طريقٍ أبيض كشقق الكتان","إذا تعبت المطايا اتّقدت هي وأسرعت","وفرسٍ قصير الشعر، صلبٍ كالعصا، أملس الظهر","دفعتُه على وحوشٍ نافرة، في رياضٍ تحفّها الحجارة والحِرار","فتركتُ الرمح كأنّ عليه عبيراً بلّ كعوبه","ووصلتُ القريب والصاحب حين خذل الأصحاب","لم يُضعفني هلاكُ المال ولا عامُ الجدب"]]
V=[(a.replace(":",""),b) for a,b in V]
def tx(s,f,size,col,maxw=960):
    F_=ImageFont.truetype(f,size,layout_engine=ImageFont.Layout.RAQM); w=F_.getlength(s,direction='rtl')
    if w>maxw: size=int(size*maxw/w); F_=ImageFont.truetype(f,size,layout_engine=ImageFont.Layout.RAQM); w=F_.getlength(s,direction='rtl')
    h=int(size*2.6); im=Image.new('L',(W,h)); ImageDraw.Draw(im).text((W/2,h*.62),s,255,font=F_,anchor='ms',direction='rtl'); a=np.asarray(im,np.float32)/255; g=cv2.GaussianBlur(a,(0,0),size*.06); g2=cv2.GaussianBlur(a,(0,0),size*.28)
    c=np.ones((h,W,3),np.float32)*np.array(col,np.float32); v=np.linspace(-1,1,h)[:,None,None]; c=c*(1-.10*v); return a,np.clip(g*.75+g2*.85,0,.85),c,w
def put(img,T,y,p,al=1,dy=0):
    """p: rtl reveal 0..1"""
    a,sh,c,w=T; h=a.shape[0]; y=int(y-h*.62+dy)
    x=np.arange(W,dtype=np.float32); R_=540+w/2+40; e=R_-(w+160)*p; m=ss(e-0,e+110,x)[None]*al; r=slice(max(y,0),y+h); o=max(y,0)-y
    s=(sh[o:]*m*.62)[...,None]; k=(a[o:]*m)[...,None]; b=img[r]; g=np.exp(-((x-e-55)/60)**2)[None]*(0<p<1)*al; b=b*(1-s); b=b*(1-k)+c[o:]*k+(a[o:]*g)[...,None]*np.array([.9,.7,.35],np.float32); img[r]=b
def orn(img,y,p,al):
    w=int(190*p); 
    if w<4: return
    x=np.arange(W); m=np.clip(1-np.abs(x-540)/w,0,1)**.6*al; img[y:y+2]=img[y:y+2]*(1-m[None,:,None])+np.array([.93,.72,.36],np.float32)*m[None,:,None]
    L=np.zeros((40,40),np.float32); cv2.fillPoly(L,[np.array([[20,8],[32,20],[20,32],[8,20]],np.int32)],1.,cv2.LINE_AA); q=(L*al*p)[...,None]; img[y-19:y+21,520:560]=img[y-19:y+21,520:560]*(1-q)+np.array([.95,.75,.38],np.float32)*q
GOLD=(1.,.80,.42); WHT=(1.,.985,.95)
def verse_text(img,i,t):
    v=VS[i]; 
    if t<v['a'][0]-.3 or t>v['e']+.1: return
    T=cached(('tx',i),lambda:(tx(V[i][0],'ab.ttf',88,WHT),tx(V[i][1],'ab.ttf',88,GOLD),tx(MEAN[i],'ar.ttf',45,(.95,.92,.86),900)))
    out=1-float(ss(v['e']-.45,v['e']-.02,t)); pa=np.clip((t-v['a'][0]+.12)/(v['a'][1]-v['a'][0]),0,1); pb=np.clip((t-v['b'][0]+.12)/(v['b'][1]-v['b'][0]-.1),0,1); dy=-14*(1-out)
    g=np.exp(-((np.arange(H)-420)/250)**2)*.36*float(ss(v['a'][0]-.3,v['a'][0]+.4,t))*out; img*=(1-g[:,None,None].astype(np.float32))
    put(img,T[0],340,pa,out,dy); orn(img,412,float(ss(0,1,(t-v['a'][0])/.9)),out); put(img,T[1],515,pb,out,dy); put(img,T[2],625,1,out*float(ss(v['b'][0]+.2,v['b'][0]+1.1,t))*.95,dy)
# ---------- palettes
SUN=(1,.66,.30)
def P_(name,fc,fd,**k): return cached(('pl',name,tuple(fc),fd,str(k)),lambda:Plate(name,fc,fd,**k))
def comp(st,P,t,cam,skypan=0):
    s=sky(st,t,dx=-cam[0]*3); p=P.draw(*cam); return s*(1-p[...,3:])+p[...,:3]
sm=lambda u:float(ss(0,1,u))
def W1(l,D,t): # dunes, caravan
    st=dict(top=(.20,.24,.42),mid=(.72,.45,.38),hor=(1.0,.66,.36),sun=(800,1010,1.0,SUN),disc=46,cl=.55,clit=(1,.70,.48),csh=(.42,.30,.40),ca=.8,cv=10)
    P=P_('dunes',(.98,.62,.36),260,gain=1.12); u=l/D; cam=(.5*u,1.1*u,.05*u); im=comp(st,P,t,cam); rays(im,800,1000,.16,t)
    f=l*24; sp=1.15
    for k,(n,x,d,o) in enumerate([('camel',-7.6,24,9),('camel',-.6,22.5,20),('howdah',-4.3,19,0)]): x_,y,q=actor(im,P,n,f+o,x+sp*l*(1 if k else 1),d,cam); trail(im,t,x_,y,q,(.95,.66,.42),.25,14,.16,3,.35,k)
    actor(im,P,'man',f*.7,-1.12,8.2,cam); motes(im,t,50); return im,{}
def W2(l,D,t):
    st=dict(top=(.36,.46,.66),mid=(.86,.66,.60),hor=(1.,.80,.60),sun=(640,960,.70,(1,.70,.42)),disc=40,cl=.42,clit=(1,.84,.74),csh=(.62,.50,.60),ca=.75,cs=1)
    P=P_('dawn',(1.,.76,.58),230,gain=1.35,tint=(1.05,.98,.92)); u=l/D; cam=(-.35+.7*u,.2+.9*u,0); im=comp(st,P,t,cam); rays(im,640,960,.20,t,(1,.82,.6)); actor(im,P,'woman',l*17,.35,7.6,cam,shade=(1.15,1.05,1.)); motes(im,t,60,(1,.88,.7)); return im,{}
def W3(l,D,t):
    st=dict(top=(.24,.42,.66),mid=(.55,.66,.76),hor=(.95,.84,.70),sun=(930,860,.35,(1,.80,.5)),cl=.62,clit=(1,.95,.88),csh=(.62,.62,.70),ca=.9,cs=1,cv=14)
    P=P_('spur',(.80,.74,.70),620,gain=1.15); u=l/D; cam=(.3-.5*u,1.6*u,.1*u); im=comp(st,P,t,cam); actor(im,P,'woman',l*17,1.2,50,cam,scale=1.7,shadow=None,g=-8.45); actor(im,P,'cstand',l*14,.75,13.5,cam); actor(im,P,'point',l*15,-1.05,8.6,cam); motes(im,t,30); return cv2.warpAffine(im.astype(np.float32),np.float32([[1,0,0],[0,1,125]]),(W,H),borderMode=cv2.BORDER_REFLECT),{}
def W4(l,D,t):
    st=dict(top=(.10,.09,.24),mid=(.46,.24,.42),hor=(.98,.50,.40),sun=(330,1060,.8,(1,.46,.34)),cl=.52,clit=(1,.50,.44),csh=(.24,.16,.32),ca=.85,cs=2,stars=.6)
    P=P_('harra',(.72,.36,.40),300,gain=1.5,tint=(1.1,.9,1.05)); u=l/D; cam=(.25-.4*u,.8*u,0); im=comp(st,P,t,cam); x,y,k=540-60,1180,0; im+=np.exp(-(((xx-560)/330)**2+((yy-1230)/430)**2))[...,None]*np.array([.42,.20,.12],np.float32)*(.7+.3*sm(l/3)); actor(im,P,'woman',l*17,.18,6.7,cam,shade=(1.25,1.0,.95)); motes(im,t,150,(1,.62,.42),.9,14,-34,5,1.25); return im,{}
def W5(l,D,t):
    st=dict(top=(.26,.34,.54),mid=(.86,.60,.46),hor=(1.,.76,.48),sun=(200,1000,.9,SUN),disc=44,cl=.45,clit=(1,.80,.60),csh=(.56,.42,.48),ca=.75,cs=3)
    P=P_('camp',(.98,.68,.44),240,gain=1.25); u=l/D; cam=(-.3+.5*u,.9*u,0); im=comp(st,P,t,cam); actor(im,P,'man',l*15,-1.9,13.5,cam); actor(im,P,'mock',l*18,.05,7.8,cam,shade=(1.1,1,1)); actor(im,P,'woman',l*17+9,1.12,8.3,cam,flip=True,shade=(.55,.8,1.35)); actor(im,P,'mock',l*18+13,-.85,9.6,cam,shade=(1.2,1.1,.6)); motes(im,t,50); return im,{}
def W6(l,D,t):
    st=dict(top=(.16,.18,.36),mid=(.62,.36,.38),hor=(1.,.58,.34),sun=(760,1000,1.05,(1,.58,.28)),disc=62,cl=.5,clit=(1,.60,.42),csh=(.34,.22,.34),ca=.8,cs=2)
    P=P_('ridge',(.92,.52,.36),200,gain=1.2); u=l/D; cam=(.4-.6*u,.5*u,0); im=comp(st,P,t,cam); rays(im,760,1000,.15,t); 
    for n,x,d,o,f in(('man',-1.25,8.6,0,0),('spear',-.45,9.3,7,0),('man',-1.95,10.2,15,0)): actor(im,P,n,l*15+o,x,d,cam,bool(f),shade=(.8,.75,.8))
    actor(im,P,'woman',l*17,1.75,17,cam,shade=(1.4,1.2,1.1)); motes(im,t,60); return im,{}
def hero_l(n,ws): a=[cached(('h',f'{n}{i}'),lambda:rgba(f'hero/{n}{i}.png')) for i in range(len(ws))]; o=a[0]*0; o[...,3]=a[0][...,3]; 
def relit(n,ws):
    o=None
    for i,w in enumerate(ws):
        a=cached(('h',n,i),lambda:rgba(f'hero/{n}{i}.png'))
        if o is None: o=a.copy(); o[...,:3]*=w
        elif w>.004: o[...,:3]+=a[...,:3]*w
    return o
def smoke(t,c1,c2,seed=5,v=16):
    N=cached(('sm',seed),lambda:noise(1024,1024,300,6,seed)); a=cv2.remap(N,((xx*.42+t*v)%1024),((yy*.42-t*v*.6)%1024),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); b=cv2.remap(N,((xx*.27-t*v*.7+300)%1024),((yy*.27+200)%1024),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); n=ss(.34,.66,a*.55+b*.45)[...,None]; return np.array(c1,np.float32)*(1-n)+np.array(c2,np.float32)*n
def W7(l,D,t):
    u=l/D; im=smoke(t,(.03,.026,.036),(.26,.15,.10)); im+=np.exp(-(((xx-640)/420)**2+((yy-1080)/620)**2))[...,None]*np.array([.20,.10,.05],np.float32); p=(l*.62)%6.2-.6; ws=[.11+.62*math.exp(-((p-i)/.62)**2) for i in range(5)]; sp=relit('sword',ws); s=.74*(1+.08*u); a=math.radians(38+7*u); c,q=math.cos(a)*s,math.sin(a)*s; cx,cy=560,1265
    over(im,sp,np.array([[c,-q,cx-c*400+q*950],[q,c,cy-q*400-c*950]],np.float32)); motes(im,t,90,(1,.72,.42),.8,20,-26); gx,gy=cx+c*20-q*(-1*(p*330-700)),0; return im,dict(bloom=.7,vig=.55)
def W8(l,D,t):
    v=VS[7]; c=v['b'][0]-.25-v['s']
    if l<c:
        u=l/c; st=dict(top=(.16,.12,.16),mid=(.52,.26,.18),hor=(.98,.52,.26),sun=(860,900,1.,(1,.50,.24)),cl=.6,clit=(.95,.50,.32),csh=(.28,.16,.18),ca=.85,cs=2,cv=20); im=sky(st,t); img=im; face_(im,'rival',560+20*u,1330,.90*(1+.08*u),t); trail(im,t,1300,1900,250,(.72,.42,.26),1.2,20,.30,4,.7,2); motes(im,t,90,(1,.6,.35),.8,-60,-12); return im,{}
    return army(l-c,t,D-c),{}
def face_(im,n,x,y,s,t,flip=False,mixb=None,shade=1.):
    sp=cached(('f',n),lambda:rgba(f'hero/{n}.png')); 
    if mixb: b=cached(('f',mixb[0]),lambda:rgba(f'hero/{mixb[0]}.png')); sp=sp*(1-mixb[1])+b*mixb[1]
    sp=sp.copy(); sp[...,:3]*=shade; h,w=sp.shape[:2]; f=-1 if flip else 1; br=1+.004*math.sin(t*1.5); r=.006*math.sin(t*.8); q=s*br; over(im,sp,np.array([[f*q,r*q,x-f*q*w/2-r*q*h/2],[-r*q*f,q,y-q*h/2+r*q*f*w/2]],np.float32)); return q,f
WST=dict(top=(.20,.13,.15),mid=(.62,.30,.19),hor=(1.,.56,.26),sun=(560,1040,1.1,(1,.50,.22)),disc=80,cl=.55,clit=(1,.55,.33),csh=(.34,.18,.18),ca=.8,cs=3,cv=16)
def army(l,t,D,far=0):
    P=P_('war',(.95,.50,.27),120,gain=1.15,tint=(1.1,.95,.85)); cam=(-.4+.12*l,.25*l,0); im=comp(WST,P,t,cam); r=np.random.default_rng(12); q=sorted([(15+far+r.random()*26,r.uniform(-1,1),r.random(),r.random()) for _ in range(44)],key=lambda a:-a[0])
    for i,(d,x,o,s) in enumerate(q):
        if i%7==0: trail(im,t,540+x*500,HY+F*1.7/d,F/d,(.95,.55,.32),.5,12,.20,3,.9,i)
        actor(im,P,'spear' if s<.86 else 'sword',l*15+o*32,x*d*.225,d,cam,scale=.95+.12*o,shade=(.55,.48,.5),shadow=(-.3,.2,.45))
    motes(im,t,90,(1,.62,.36),.7,60,-8); return im
def W9(l,D,t):
    v=VS[8]; c=v['b'][0]-.3-v['s']
    if l<c: 
        im=army(l,t,D,8); P=P_('war',(.95,.50,.27),120,gain=1.15,tint=(1.1,.95,.85)); cam=(0,0,0); X=-5.2+2.5*l; g=1.75; y=HY+F*g/10.5; trail(im,t,540+F*(X-.9)/10.5,y,F/10.5,(.95,.58,.34),1.6,22,.42,11,.42,4); actor(im,P,'ride',l*22,X,10.5,cam,g=g,shade=(.85,.72,.68)); return im,{}
    m=l-c; P=P_('war',(.95,.50,.27),120,gain=1.0); cam=(0,.5*m,0); st={**WST,'disc':170,'sun':(560,1000,1.3,(1,.48,.2))}; im=comp(st,P,t,cam); a=.10*math.sin(m*2.6); 
    actor(im,P,'sword',m*20,-.72+a,8.2,cam,shade=(.34,.27,.28)); actor(im,P,'sword',m*20+11,.98+a*.5,8.2,cam,flip=True,shade=(.40,.24,.24)); 
    for k,h in enumerate((.35,1.75,3.1)):
        w=m-h
        if 0<=w<.6:
            r=np.random.default_rng(k); L=np.zeros((H,W),np.float32); sx,sy=555,900+k*14
            for _ in range(46): an=r.uniform(0,6.28); sp_=r.uniform(150,820); q=1-w/.6; x1,y1=sx+math.cos(an)*sp_*w,sy+math.sin(an)*sp_*w+500*w*w; cv2.line(L,(int(x1),int(y1)),(int(x1-math.cos(an)*26*q),int(y1-math.sin(an)*26*q)),float(q),2,cv2.LINE_AA)
            im+=(L+cv2.GaussianBlur(L,(0,0),7)*2)[...,None]*np.array([1.4,.9,.4],np.float32)+np.exp(-w*16)*np.exp(-((xx-sx)**2+(yy-sy)**2)/(2*150**2))[...,None]*1.1
    trail(im,t,560,1760,320,(.9,.5,.28),.15,26,.32,5,.55,3); trail(im,t,900,1850,320,(.9,.5,.28),.5,26,.30,5,.6,9); motes(im,t,120,(1,.6,.34),.9,70,-20); return im,{}
def W10(l,D,t):
    u=l/D; im=smoke(t,(.05,.018,.016),(.36,.12,.07),6,22); im+=np.exp(-(((xx-250)/420)**2+((yy-1000)/600)**2))[...,None]*np.array([.52,.20,.08],np.float32); q,f=face_(im,'rival',520-24*u,1330,.98*(1+.10*u),t,True,shade=np.array([1.12,.92,.86],np.float32)); 
    s=sm((l-(VS[9]['b'][0]-VS[9]['s']))/1.4)
    if s>0:
        L=np.zeros((H,W),np.float32); 
        for (x0,y0,x1,y1) in((752,640,800,745),(716,652,772,780),(690,682,738,800)):
            p=lambda x,y:(int(8*(520-24*u+f*q*(x-650))),int(8*(1330+q*(y-750)))); a,b=p(x0,y0),p(x0+(x1-x0)*s,y0+(y1-y0)*s); cv2.line(L,a,b,1.,3,cv2.LINE_AA,3)
        im+=(cv2.GaussianBlur(L,(0,0),1.2)*.5+cv2.GaussianBlur(L,(0,0),9)*.8)[...,None]*np.array([1.2,.34,.12],np.float32)*(.8+.2*math.sin(t*3))
    motes(im,t,110,(1,.45,.2),.9,-26,-44); return im,dict(vig=.55)
def W11(l,D,t):
    u=l/D; tt=l*l*3+l*16; sx=900-760*u; k=u; mx=lambda a,b:tuple(np.array(a)*(1-k)+np.array(b)*k); st=dict(top=mx((.24,.36,.60),(.07,.08,.20)),mid=mx((.70,.62,.62),(.40,.24,.36)),hor=mx((1,.82,.58),(.95,.46,.32)),sun=(sx,620+520*(2*u-1)**2,.9,mx((1,.80,.5),(1,.46,.26))),disc=44,cl=.55,clit=mx((1,.92,.82),(.95,.50,.42)),csh=mx((.60,.54,.62),(.22,.16,.30)),ca=.85,cs=1,cv=10,stars=.9*sm((u-.6)/.4)); im=sky(st,tt*2.2); face_(im,'young',540,1340,.96*(1+.05*u),t,mixb=('old',sm((l-2.4)/4.4)),shade=1.05-.12*u); motes(im,t,60,(1,.8,.6),.6); return im,{}
def bough(im,t,x0,y0,s,col,seed=0,dirn=1):
    r=np.random.default_rng(seed); A=np.zeros((H,W,4),np.float32); sw=.05*math.sin(t*1.1+seed)+.025*math.sin(t*2.3+1)
    def br(x,y,a,L,w,dep):
        n=14; pts=[(x,y)]
        for i in range(n): a+=(.045*dirn+sw*.10*(i/n))+r.normal()*.03; x+=math.cos(a)*L/n; y+=math.sin(a)*L/n; pts.append((x,y))
            
        for i in range(n): cv2.line(A,tuple(int(q*8) for q in pts[i]),tuple(int(q*8) for q in pts[i+1]),(*[c*.5 for c in(.32,.22,.12)],1),max(1,int(w*(1-i/n*.7))),cv2.LINE_AA,3)
        for i in range(2,n+1):
            for sd in(1,-1):
                if dep and i%4==0 and sd==(1 if i%8 else -1): st=r.bit_generator.state; br(*pts[i],a+sd*.75,L*.48,w*.5,dep-1); continue
                px,py=pts[i]; an=a+sd*(.75+.25*r.random())+.16*math.sin(t*2.6+i+seed); ln=s*(44+26*r.random()); q=.75+.5*r.random(); tip=(px+math.cos(an)*ln,py+math.sin(an)*ln); nx,ny=-math.sin(an)*ln*.17,math.cos(an)*ln*.17; mid=(px+math.cos(an)*ln*.45,py+math.sin(an)*ln*.45); P=np.array([[px,py],[mid[0]+nx,mid[1]+ny],tip,[mid[0]-nx,mid[1]-ny]])*8; cv2.fillPoly(A,[P.astype(np.int32)],(*[min(1,c*q) for c in col],1),cv2.LINE_AA,3); cv2.line(A,(int(px*8),int(py*8)),(int(tip[0]*8),int(tip[1]*8)),(*[min(1,c*q*1.35) for c in col],1),1,cv2.LINE_AA,3)
    br(x0,y0,math.pi*.86 if dirn<0 else math.pi*.14,620*s,13*s,1); A=cv2.GaussianBlur(A,(0,0),1.6); im[:]=im*(1-A[...,3:])+A[...,:3]
def W12(l,D,t):
    st=dict(top=(.20,.40,.68),mid=(.52,.68,.84),hor=(.88,.82,.70),sun=(860,800,.30,(1,.84,.55)),cl=.72,clit=(.96,.93,.89),csh=(.46,.52,.64),ca=.95,cs=0,cv=34); P=P_('rawda',(.82,.84,.80),420,gain=1.35,tint=(1.02,1.05,.95)); u=l/D; cam=(-.4+.8*u,.7*u,0); im=comp(st,P,t,cam); rays(im,860,740,.12,t,(1,.95,.8)); actor(im,P,'woman',l*18,-.55,8.4,cam,shade=(1.15,1.05,1)); bough(im,t,1120,820,1.0,(.36,.56,.16),3,-1); motes(im,t,45,(1,1,.85),.55); return im,dict(sat=1.12)
def W13(l,D,t):
    st=dict(top=(.22,.40,.64),mid=(.58,.62,.68),hor=(.94,.76,.54),sun=(870,900,.34,(1,.80,.48)),cl=.45,clit=(1,.94,.86),csh=(.70,.66,.70),ca=.7,cs=3); P=P_('road',(.96,.80,.62),330,gain=1.2); u=l/D; cam=(.9-.9*u,2.2*u,.5*u); im=comp(st,P,t,cam); X=-4.7+1.15*l; x,y,k=540+F*(X-cam[0])/(20-cam[1]),0,F/(20-cam[1]); g=P.ground(1.2,20); y=HY+F*(g+cam[2])/(20-cam[1]); trail(im,t,x-.8*k,y,k,(1,.84,.64),1.3,20,.34,8,.4,2); actor(im,P,'crun',l*15,X,20,cam,g=g); motes(im,t,40); return im,{}
def trk(k): return cached('tr'+k,lambda:Track('gnd_desert',(.96,.66,.42),150,['td0','td1','td0','ac0','ac1'],1.75,dens=110,seed=4,tint=(1.12,.98,.86)) if k=='d' else Track('gnd_rawda',(.86,.82,.70),260,['tg0','tg1','tg2','tg0','tg1','tg2','ac0','ac1'],1.75,dens=230,seed=6,tint=(1.12,1.08,.95)))
def W14(l,D,t):
    st=dict(top=(.22,.24,.42),mid=(.80,.50,.38),hor=(1.,.72,.42),sun=(900,960,1.05,SUN),disc=60,cl=.5,clit=(1,.72,.50),csh=(.48,.32,.40),ca=.8,cs=0); T=trk('d'); X=5.6*l; im=sky(st,t,dx=0).copy(); hillstrip(im,51,((.72,.44,.36),(.95,.64,.42)),HY+2,150,X*4+600); hillstrip(im,52,((.55,.33,.27),(.90,.58,.37)),HY+3,64,X*11); T.base(im,X,.12); T.props(im,X,.10,12.5,200); 
    for i,(d,x0) in enumerate(((19,1.6),(16.5,.2),(14.5,2.9))): actor(im,T,'camel',l*(24-i*3)+i*11,x0-(1.05+.12*i)*l,d,shade=(.8,.76,.76)); trail(im,t,540+F*(x0-(1.05+.12*i)*l)/d,HY+F*1.75/d,F/d,(.95,.68,.44),1,10,.18,4,.35,i)
    d=11.6; bx=-.45+.05*l; trail(im,t,540+F*(bx-.6)/d,HY+F*1.75/d,F/d,(1,.74,.48),4.2,26,.42,12,.32,5); actor(im,T,'crun',l*25,bx,d); T.props(im,X,.10,0,11); motes(im,t,70,(1,.8,.5),.8,-260,-6); return im,{}
def W15(l,D,t):
    v=VS[14]; c=v['b'][0]-.3-v['s']
    if l<c:
        st=dict(top=(.18,.20,.38),mid=(.74,.42,.36),hor=(1.,.64,.34),sun=(700,960,1.1,SUN),disc=120,cl=.5,clit=(1,.66,.44),csh=(.38,.26,.36),ca=.8,cs=1); P=P_('ridge',(.96,.58,.36),220,gain=1.25); u=l/D; cam=(-.2+.5*u,.9*u,0); im=comp(st,P,t,cam); rays(im,700,960,.16,t); actor(im,P,'hstand',l*13,-.05,8.6,cam,shade=(.82,.74,.72)); motes(im,t,60); return im,{}
    st=dict(top=(.18,.20,.38),mid=(.74,.44,.36),hor=(1.,.66,.36),sun=(260,980,1.05,SUN),disc=70,cl=.5,clit=(1,.68,.46),csh=(.42,.28,.38),ca=.8,cs=2); T=trk('d'); m=l-c; X=40+4.4*m; im=sky(st,t).copy(); hillstrip(im,53,((.66,.40,.36),(.95,.62,.40)),HY+2,170,X*4); T.base(im,X,.11); T.props(im,X,.09,9.6,200); d=8.7; bx=-.12; trail(im,t,540+F*(bx-.5)/d,HY+F*1.75/d,F/d,(1,.72,.46),3.4,24,.36,11,.26,6); actor(im,T,'trot',m*25,bx,d,shade=(1.3,1.12,1.0)); T.props(im,X,.09,0,8.2); motes(im,t,70,(1,.8,.5),.8,-240,-6); return im,{}
def W16(l,D,t):
    st=dict(top=(.24,.44,.66),mid=(.54,.64,.70),hor=(.92,.78,.56),sun=(930,880,.36,(1,.82,.50)),cl=.55,clit=(1,.97,.90),csh=(.66,.66,.70),ca=.85,cs=3); T=trk('r'); X=8.6*l; im=sky(st,t).copy(); hillstrip(im,54,((.40,.38,.38),(.80,.76,.66)),HY+2,190,X*3+900); hillstrip(im,55,((.16,.15,.15),(.60,.57,.48)),HY+3,60,X*9); T.base(im,X,.16); T.props(im,X,.12,14.5,300)
    gain=.17*l
    for i,(d,x) in enumerate(((25,3.6),(22,.9),(19.5,4.6),(17,2.6))): X_=x-gain*.6+.25*math.sin(l*1.3+i*2); trail(im,t,540+F*(X_-.4)/d,HY+F*1.75/d,F/d,(.80,.72,.52),4,12,.22,9,.28,i); actor(im,T,'oryx',l*24+i*5,X_,d)
    d=13.; X_=-1.75+gain*.8; trail(im,t,540+F*(X_-.8)/d,HY+F*1.75/d,F/d,(.84,.74,.54),6,26,.42,13,.32,7); T.props(im,X,.12,13.,14.5); actor(im,T,'ride',l*25,X_,d,shade=(1.15,1.05,1)); T.props(im,X,.12,0,11.8); motes(im,t,60,(1,.95,.7),.7,-420,-6); j=math.sin(t*31)*2.2; return cv2.warpAffine(im,np.array([[1.012,0,-6],[0,1.012,-11+j]],np.float32),(W,H),borderMode=cv2.BORDER_REFLECT),dict(sat=1.1)
def W17(l,D,t):
    u=l/D; im=smoke(t,(.03,.022,.022),(.24,.12,.07),7); im+=np.exp(-(((xx-420)/440)**2+((yy-1080)/640)**2))[...,None]*np.array([.40,.18,.07],np.float32); p=(l*.42)%3.6-.4; ws=[.16+.55*math.exp(-((p-i)/.6)**2) for i in range(3)]; sp=relit('spear',ws); s=.95*(1+.10*u); a=math.radians(40-6*u); c,q=math.cos(a)*s,math.sin(a)*s; cx,cy=470,1370-30*u; over(im,sp,np.array([[c,-q,cx-c*380+q*950],[q,c,cy-q*380-c*950]],np.float32)); motes(im,t,150,(1,.50,.18),1.,16,-40,9,1.2); return im,dict(bloom=.6,vig=.55)
NST=dict(top=(.015,.025,.075),mid=(.04,.06,.15),hor=(.12,.12,.22),sun=(170,520,.28,(.6,.7,1)),stars=1.,cl=.25,clit=(.16,.18,.30),csh=(.05,.06,.12),ca=.5)
def night(l,t,who,cam,fx_=0.05,fd=9.):
    P=P_('night',(.07,.08,.16),160,gain=1.9); im=comp(NST,P,t,cam); g=P.ground(fx_,fd); x=540+F*(fx_-cam[0])/(fd-cam[1]); y=HY+F*g/(fd-cam[1]); d=np.sqrt(((xx-x)/620)**2+((yy-y)/300)**2); fl=.85+.15*math.sin(t*13)+.08*math.sin(t*23.7); im*=(1+np.exp(-d*1.5)[...,None]*np.array([1.55,.72,.26],np.float32)*fl)
    for n,X,dd,f,o,sink in sorted(who,key=lambda a:-a[2]):
        if dd<=fd and not getattr(night,'x',0): pass
        actor(im,P,n,l*13+o,X,dd,cam,flip=f,sink=sink,shade=np.array([1.0,.56,.34])*(.62 if dd<fd else 1.05)*fl,shadow=(0,.01,0.))
    fire(im,t,x,y+12,1.0); embers(im,t,x,y-120,60,1.1,820); return im
def I0(l,D,t): return night(l,t,[('point',-1.15,9.4,False,0,0),('man',1.10,9.9,True,9,.62),('man',1.75,9.3,True,20,.62),('man',-1.95,10.2,False,14,.62),('man',.75,11.2,True,4,.62)],(.15-.05*l,.22*l,0)),dict(vig=.6,lift=(.004,.005,.012))
def W18(l,D,t): return night(l,t,[('give',-.98,9.2,False,0,0),('man',1.02,9.3,True,9,0),('man',1.65,10.4,True,20,.62),('man',-1.85,10.4,False,14,.62)],(-.2+.04*l,.15*l,0)),dict(vig=.55,lift=(.004,.005,.012))
def W19(l,D,t):
    st=dict(top=(.42,.44,.50),mid=(.70,.57,.44),hor=(.95,.74,.50),sun=(620,820,.55,(1,.82,.54)),disc=52,cl=.4,clit=(1,.86,.68),csh=(.72,.58,.48),ca=.6,cs=2,cv=30); P=P_('drought',(.98,.78,.55),170,gain=1.12); u=l/D; cam=(.3-.4*u,1.0*u,0); im=comp(st,P,t,cam); actor(im,P,'cstand',l*12,-2.3,21,cam); actor(im,P,'spear',l*17,.05,8.0,cam); 
    for i in range(3): trail(im,t,-150,1230+i*130,170+i*70,(1,.82,.60),-.0-2.6,34,.16,5,1.0,i+20,dirn=-1)
    motes(im,t,130,(1,.88,.66),.7,240,-14); return im,{}
def E0(l,D,t): im,f=I0(l*.6,D,t); return im*(1-.45*sm(l/1.5)),f
SC_=[W1,W2,W3,W4,W5,W6,W7,W8,W9,W10,W11,W12,W13,W14,W15,W16,W17,W18,W19]
SEG=[(0,INTRO,I0)]+[(v['s'],v['e'],f) for v,f in zip(VS,SC_)]+[(VS[-1]['e'],TOT,E0)]
XF=.42
def shot(k,t): a,b,f=SEG[k]; im,o=f(max(t-a,0),b-a,t); return finish(im.astype(np.float32),t,**o)
def frame(t):
    k=max(i for i,s in enumerate(SEG) if s[0]<=t); im=shot(k,t); a,b,_=SEG[k]
    if k and t-a<XF/2: q=float(ss(0,1,.5+(t-a)/XF)); im=shot(k-1,t)*(1-q)+im*q
    elif k+1<len(SEG) and b-t<XF/2: q=float(ss(0,1,.5-(b-t)/XF)); im=im*(1-q)+shot(k+1,t)*q
    for i in range(19): verse_text(im,i,t)
    def title(a0,b0,L):
        al=float(ss(a0,a0+.8,t)*(1-ss(b0-.7,b0,t)))
        if al<=0: return
        for j,(s,f,z,c,y) in enumerate(L): put(im,cached(('ti',s),lambda:tx(s,f,z,c)),y,float(ss(a0+j*.35,a0+j*.35+1.7,t))*1.0,al)
        orn(im,L[0][4]+78,float(ss(a0+.5,a0+1.8,t)),al)
    title(.9,INTRO-.1,[("عبدالله بن سلمة الغامدي",'rq.ttf',104,GOLD,430),("قصيدةٌ من عيون الشعر الجاهلي",'ar.ttf',56,WHT,600)])
    title(VS[-1]['e']+.5,TOT-.1,[("عبدالله بن سلمة الغامدي",'rq.ttf',104,GOLD,430),("المفضّليات",'ar.ttf',60,WHT,600)])
    f=float(ss(0,.9,t)*(1-ss(TOT-1.1,TOT-.1,t))); return np.clip(im*f,0,1)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        for a in sys.argv[2:]:
            t=None if a.startswith('v') else float(a)
            if a.startswith('v'): i,u=a[1:].split(':'); v=VS[int(i)-1]; t=v['s']+float(u)*(v['e']-v['s'])
            cv2.imwrite(f"tst/{a.replace(':','_')}.png",(frame(t)[...,::-1]*255).astype(np.uint8))
    else:
        import subprocess; a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-threads','1',o],stdin=subprocess.PIPE)
        for i in range(a,b): 
            if i%24==0 and sum(k[0]=='s' for k in _c if isinstance(k,tuple))>130: [_c.pop(k) for k in list(_c) if isinstance(k,tuple) and k[0]=='s']
            p.stdin.write((frame(i/FPS)*255+.5).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait(); print('done',o)
