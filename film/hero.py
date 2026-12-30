import sys,os; from plates import *; import creat as K; from materials import M; from sdf import *
def strands(v,f,n,L,down,seed=0,w=.0011,amt=.35):
    q=np.random.default_rng(seed); t=v[f]; nr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(nr,axis=1); nr/=A[:,None]+1e-12; i=q.choice(len(f),n,p=A/A.sum()); r=q.random((n,3)); r/=r.sum(1,keepdims=True); p=(t[i]*r[:,:,None]).sum(1); d=nr[i]*amt+np.array(down)+q.normal(size=(n,3))*.16; d/=np.linalg.norm(d,axis=1)[:,None]
    V=[];F=[]; l=L*(.5+.8*q.random(n)); s=np.cross(d,q.normal(size=(n,3))); s/=np.linalg.norm(s,axis=1)[:,None]; cu=q.normal(size=(n,3))*.25+np.array([0,0,-.45])
    for k in range(4): u=k/3; c=p+d*(l*u)[:,None]+cu*(l*u*u*.5)[:,None]; ww=w*(1-.85*u); V+= [c-s*ww,c+s*ww]
    V=np.stack(V,1).reshape(-1,3); b=np.arange(n)*8
    for k in range(3): F.append(np.stack([b+2*k,b+2*k+1,b+2*k+3,b+2*k+2],1))
    return V,np.concatenate(F)
def face(s=1):
    c=(0,0,0); x=0
    P=[cap((-.025,0,.03),.098,k=.05,sy=.84),cap((.012,0,.035),.076,k=.05,sy=.88),cap((.035,0,-.045),.062,k=.05,sy=.88),cap((.055,0,-.090),.030,k=.04),
       cap((.088,0,.028),.0105,(.112,0,-.014),.0125,.018),cap((.114,0,-.018),.0115,(.098,0,-.027),.010,.010),cap((.097,.011,-.024),.008,(.097,-.011,-.024),.008,.010),
       cap((.083,.034,.040),.0135,(.090,-.0,.037),.012,.016),cap((.083,-.034,.040),.0135,(.090,0,.037),.012,.016),cap((.055,.05,-.012),.022,k=.035),cap((.055,-.05,-.012),.022,k=.035),
       cap((.094,.012,-.050),.0085,(.094,-.012,-.050),.0085,.010),cap((.092,.011,-.064),.0095,(.092,-.011,-.064),.0095,.010),cap((.082,0,-.092),.018,k=.02),
       cap((-.03,0,-.05),.052,(-.055,0,-.22),.060,.04),cap((-.02,.083,.0),.020,(-.03,.085,-.035),.014,.012),cap((-.02,-.083,.0),.020,(-.03,-.085,-.035),.014,.012)]
    return P
SC=float(os.environ.get('SC','1'))
def portrait(kind):
    reset(int(1300*SC),int(1500*SC),36 if SC==1 else 24,True,2); m=M(); white=kind=='old'
    if kind=='rival': m['turban']=mat('t2',(.10,.02,.02),.9,bump=.35,scale=300,var=.12,sheen=.3); m['cloak']=mat('c2',(.05,.05,.055),.9,bump=.3,scale=300,sheen=.4)
    sk=mat('sk',(.36,.19,.10),.48,bump=.12,scale=220,var=.10); obj('f',*mesh(face(),.0032),sk)
    for q in(1,-1):
        v,f=ico(3,0,0); obj('e',v*.0125,f,mat('ey',(.55,.5,.45),.15,var=.03),loc=(.0815,q*.037,.019)); v,f=ico(3,0,0); obj('i',v*.0066,f,mat('ir',(.02,.01,.006),.08,var=0),loc=(.0884,q*.0385,.0195))
        obj('lid',*mesh([cap((.0835,q*.022,.0285),.0058,(.0770,q*.047,.0265),.0055,.006),cap((.083,q*.022,.0085),.0045,(.0765,q*.047,.0100),.0045,.006)],.0018),sk)
    hc=(.86,.84,.80) if white else (.012,.009,.008); hm=mat('hm',hc,.5,var=.25 if white else .2,scale=60)
    B=[cap((.066,0,-.092),.026,(.082,0,-.165),.020,.03),cap((-.005,.066,-.03),.014,(.045,.036,-.105),.026,.03),cap((-.005,-.066,-.03),.014,(.045,-.036,-.105),.026,.03)]
    bm=mesh(B,.004); obj('bb',*bm,hm); obj('bs',*strands(*bm,15000,.040,(.25,0,-.95)),hm)
    mu=mesh([cap((.101,0,-.036),.0055,(.080,q*.034,-.066),.0075,.006) for q in(1,-1)],.002); obj('mu',*mu,hm); obj('ms',*strands(*mu,3200,.020,(.1,0,-1),1,.0009),hm)
    for q in(1,-1): br=mesh([cap((.097,q*.008,.046),.0035,(.084,q*.044,.050),.003,.004)],.0016); obj('brs',*strands(*br,900,.012,(-.1,q*.8,.35),2,.0008),hm)
    sb=mesh([cap((.0,q*.074,.03),.012,(-.005,q*.070,-.03),.014,.02) for q in(1,-1)],.004); obj('sb',*strands(*sb,3500,.018,(0,0,-1),4,.0009),hm)
    hs=mesh([cap((-.055,0,.03),.082,(-.075,0,-.10),.052,.03)],.005); obj('hb',*hs,hm); obj('hh',*strands(*hs,12000,.045,(-.15,0,-.9),7),hm)
    # layered turban
    T=[];q=np.random.default_rng(2)
    for i in range(9):
        z=.082+.0145*i; rr=.106*(1-(i/11)**2.4); tl=[.10,-.26,.22,-.12,.30,-.28,.12,-.2,.1][i]; pts=[]
        for a in np.linspace(0,2*pi,41): pts.append((rr*1.12*cos(a)-.016,rr*.95*sin(a),z+tl*rr*cos(a+i*.9)+.10*rr*cos(a)+.004*sin(a*7+i),.0165+.003*sin(a*3+i)))
        T+=chain(pts,.006)
    T+=[cap((-.016,0,.135),.080,k=.02)]+chain([(-.125,.02,.06,.024),(-.15,.03,-.02,.028),(-.16,.03,-.12,.034),(-.18,.02,-.24,.038),(-.21,.0,-.40,.04)],.02)
    m['turban'].node_tree.nodes['Noise Texture'].inputs['Scale'].default_value=420; m['turban'].node_tree.nodes['Bump'].inputs['Distance'].default_value=.004; m['cloak'].node_tree.nodes['Bump'].inputs['Distance'].default_value=.004; m['cloak'].node_tree.nodes['Noise Texture'].inputs['Scale'].default_value=260; obj('t',*mesh(T,.004),m['turban'])
    # draped shoulders
    def cl(u,a):
        aa=pi+(a-pi)*.86; z=-.165-.62*u+.05*cos(aa)*-1*(1-u); r=.075+.25*u**.62; ry=.085+.34*u**.55; fo=(.010+.028*u)*sin(aa*11+2*sin(u*4))+.012*sin(aa*23+u*9)*u; return ((r+fo)*cos(aa)-.06,(ry+fo)*sin(aa),z)
    def rb(u,a): z=-.150-.6*u; fo=.012*sin(a*9+u*3); return ((.066+.16*u**.7+fo)*cos(a)-.045,(.070+.25*u**.6+fo)*sin(a),z)
    obj('rb',*tube_(rb),m['robe']); obj('c',*tube_(cl,True),m['cloak'])
    world((.42,.46,.60),.13); sun(38,16,(1,.60,.30),8,2); sun(-60,25,(1,.72,.5),.30,25); sun(150,30,(.5,.65,1),3.0,8)
    cam((.25,-6,.12),(-.01,0,-.075),ortho=.72); render(f'hero/{kind}.png')
def tube_(fn,op=False,nz=70,na=220):
    v,f=K.tube(fn,nz,na); return (v,np.array([q for q in f if q[0]%na!=na-1]) if op else f)
def sword(k):
    reset(760,1900,24,True,2); st=mat('st',(.72,.73,.76),.17,1,bump=.10,scale=28,var=.10,stretch=(1,1,.15)); go=mat('go',(.80,.50,.16),.28,1,bump=.25,scale=70); le=mat('le',(.05,.022,.012),.6,bump=.6,scale=60)
    n=120;V=[];F=[]
    for i in range(n):
        u=i/(n-1); z=u*.86; x=.10*u*u*1.0; w=.021*(1-.10*u) if u<.86 else .021*.914*(1-((u-.86)/.14)**1.8)+.0002; th=.0038*(1-.4*u); 
        P=[(-w,0),(-w*.55,-th*.55),(-w*.30,-th*.9),(-w*.12,-th*.45),(w*.12,-th*.45),(w*.30,-th*.9),(w*.62,-th*.6),(w,0),(w*.62,th*.6),(0,th),(-w*.55,th*.55)]
        V+=[(x+a,b,z) for a,b in P]
    k_=11
    for i in range(n-1):
        for j in range(k_): F.append((i*k_+j,i*k_+(j+1)%k_,(i+1)*k_+(j+1)%k_,(i+1)*k_+j))
    obj('bl',V,F,st,False); obj('g',*mesh(chain([(-.075,0,.012,.008),(-.045,0,-.002,.011),(0,0,-.004,.014),(.045,0,-.002,.011),(.075,0,.012,.008)],.006)+[cap((-.078,0,.014),.012,k=.004),cap((.078,0,.014),.012,k=.004)],.0022),go)
    obj('gr',*mesh([cap((0,0,-.01),.0135,(-.004,0,-.115),.0125,.004)],.002),le); obj('po',*mesh(chain([(-.004,0,-.118,.017),(.018,0,-.132,.014)],.01),.002),go)
    obj('wr',*mesh(sum([chain([(-.004*z_/.115+.0145*cos(a),.0145*sin(a),-z_+.0012*a,.0016) for a in np.linspace(0,6.3,17)],.001) for z_ in np.linspace(.018,.112,15)],[]),.0012),go)
    a=[-150,-120,-95,-70,-40][k]; world((.35,.45,.7),.10); sun(a,[10,22,28,18,8][k],[(1,.7,.4),(1,.85,.65),(1,.95,.85),(1,.8,.55),(1,.6,.3)][k],6,14); cam((0,-6,.36),(.04,0,.36),ortho=1.10); render(f'hero/sword{k}.png')
def spear(k):
    reset(760,1900,24,True,2); st=mat('st',(.66,.66,.68),.24,1,bump=.03,scale=60,var=.12); wd=mat('wd',(.30,.17,.07),.45,bump=.35,scale=60,stretch=(1,1,.06),var=.35); red=mat('rd',(.20,.032,.008),.22,var=.35,scale=60,bump=.1); le=mat('le',(.06,.03,.018),.7,bump=.5,scale=100)
    def bl(s=1,z0=.42,z1=.80,o=0):
        n=80;V=[];F=[]
        for i in range(n):
            u=i/(n-1); w=(.012+.030*sin(min(u*1.9,1)*pi/2)**1.2)*(1-max(0,(u-.35)/.65)**1.5)+.0003; t=.010*(1-u)+.001; V+=[(-w*s,0,z0+u*(z1-z0)),(-w*.2*s,-t*s-o,z0+u*(z1-z0)),(w*.2*s,-t*s-o,z0+u*(z1-z0)),(w*s,0,z0+u*(z1-z0)),(0,t,z0+u*(z1-z0))]
        for i in range(n-1):
            for j in range(5): F.append((i*5+j,i*5+(j+1)%5,(i+1)*5+(j+1)%5,(i+1)*5+j))
        return V,F
    obj('b',*bl(),st,False); obj('so',*mesh([cap((0,0,.32),.0165,(0,0,.44),.012,.01)],.0025),st)
    knots=[-.02,-.30]; sh=chain([(0,0,-.75,.0135),(0,0,.34,.0125)],.01)+[cap((0,0,z),.0185,k=.014) for z in knots]; obj('w',*mesh(sh,.0024),wd); obj('lw',*mesh(sum([chain([(.0145*cos(a),.0145*sin(a),.26+.004*j+.0006*a,.0023) for a in np.linspace(0,6.3,15)],.001) for j in range(14)],[]),.0014),le)
    q=np.random.default_rng(4); R=[]
    for i in range(6):
        x=q.uniform(-.026,.026); zt=.72-abs(x)*4-q.random()*.12; L=q.uniform(.08,.30); yy=-.0105*(1-abs(x)/.045); R+=chain([(x,yy*.5,zt,.0010),(x*.9,yy*.85,zt-L*.5,.0014),(x*.7,yy,max(zt-L,.36),.0024)],.006)
    for i in range(4):
        a=q.uniform(3.6,5.8); zt=.30+q.random()*.1; L=q.uniform(.15,.62); r=.0145; R+=chain([(r*cos(a),r*sin(a),zt,.0014),(r*cos(a+.2),r*sin(a+.2),zt-L*.5,.0013),(r*cos(a+.1),r*sin(a+.1),zt-L,.0026)],.005)
    for z in knots: R+=chain([(.0185*cos(a),.0185*sin(a),z+.006*sin(a*3),.0030) for a in np.linspace(3.2,6.2,9)],.006)
    obj('r',*mesh(R,.0018),red)
    a=[-150,-95,-35][k]; world((.4,.45,.6),.14); sun(a,[14,26,12][k],[(1,.65,.35),(1,.9,.75),(1,.6,.3)][k],5,14); cam((0,-6,.20),(0,0,.20),ortho=1.36); render(f'hero/spear{k}.png')
def prop(n):
    sz={'ac0':(1300,1100),'ac1':(1300,1100)}.get(n,(600,500)); reset(*sz,20,True,2); world((.45,.5,.7),.5); sun(28,24,(1,.72,.45),6,2)
    if n[:2]=='ac': t=acacia([3,5][int(n[2])]); obj('b',*t[0],mat('bk',(.10,.065,.04),.9,bump=.6,scale=12,stretch=(1,1,.2))); obj('l',*t[1],mat('lf',(.10,.13,.045),.7,trans=.4,var=.4,scale=3),False); cam((0,-40,3.6),(0,0,2.9),ortho=8.6)
    if n[:2]=='td': obj('t',*tuft(int(n[2]),90,1,.55,.022),mat('dg',(.42,.31,.14),.8,trans=.3,var=.3,scale=2)); cam((0,-20,1.6),(0,0,.45),ortho=2.0)
    if n[:2]=='tg': obj('t',*tuft(int(n[2])+7,170,1,.6,.022),mat('gr',(.17,.24,.055),.7,trans=.35,var=.4,scale=3)); cam((0,-20,1.6),(0,0,.45),ortho=2.0)
    if n[:2]=='rb': v,f=ico(4,int(n[2])); obj('r',v*np.array([1,1,.72]),f,mat('bs',(.05,.042,.042),.85,bump=.6,scale=5,var=.4),False); cam((0,-20,1.6),(0,0,.1),ortho=2.3)
    if n[:2]=='rk': v,f=ico(4,int(n[2])); obj('r',v*np.array([1,1,.7]),f,mat('rk',(.33,.22,.14),.9,bump=.6,scale=5,var=.35),False); cam((0,-20,1.6),(0,0,.1),ortho=2.3)
    render(f'prop/{n}.png')
if __name__=='__main__':
    J=[('p','young'),('p','old'),('p','rival')]+[('s',i) for i in range(5)]+[('r',i) for i in range(3)]+[('o',n) for n in 'ac0 ac1 td0 td1 tg0 tg1 tg2 rb0 rb1 rk0 rk1'.split()]
    if len(sys.argv)>1: J=[j for j in J if j[0]+str(j[1]) in sys.argv[1:]]
    J=[j for j in J if not os.path.exists({"p":f"hero/{j[1]}.png","s":f"hero/sword{j[1]}.png","r":f"hero/spear{j[1]}.png","o":f"prop/{j[1]}.png"}[j[0]])]
    for a,b in J: dict(p=portrait,s=sword,r=spear,o=prop)[a](b); print('ok',a,b,flush=True)
