import numpy as np
from math import sin,cos,pi,radians as R
from sdf import *
def swing(p,A,d,flex):
    """angle(+fwd), flexion for phase p; stance duty d"""
    p%=1
    if p<d: return A*(1-2*p/d),0.
    s=(p-d)/(1-d); e=s*s*(3-2*s)
    return A*(-1+2*e),flex*sin(pi*s)**1.2*(1 if s<.55 else 1)
def leg(o,segs):
    """o: start; segs:(len,angle deg from down +fwd,radius)"""
    P=[o]; x,y,z,r=o
    for L,a,r in segs:
        x+=L*sin(R(a)); z-=L*cos(R(a)); P.append((x,y,z,r))
    return P
def rot(P,c,ang):
    ca,sa=cos(ang),sin(ang)
    return [(c[0]+(x-c[0])*ca-(z-c[1])*sa,y,c[1]+(x-c[0])*sa+(z-c[1])*ca,r) for x,y,z,r in P]
def ribbon(pts,w,seed=0,t=0,ny=5):
    pts=np.array(pts,float); n=len(pts); V=[];F=[]
    for i,p in enumerate(pts):
        for j in range(ny):
            u=j/(ny-1)-.5; ww=w[i] if hasattr(w,'__len__') else w
            V.append((p[0],p[1]+u*ww,p[2]+.02*sin(u*9+i*.7+t+seed)))
    for i in range(n-1):
        for j in range(ny-1):
            a=i*ny+j; F.append((a,a+1,a+ny+1,a+ny))
    return np.array(V),np.array(F)
def horse(ph,gait='gallop',kind='horse'):
    T=2*pi*ph
    if gait=='gallop': d,Af,Ah,off,fl=.27,40,38,dict(LH=0,RH=.12,LF=.38,RF=.52),95; bob=.06*sin(T+.6); pit=.075*sin(T+2.2); nk=.10*sin(T+2.4)
    elif gait=='trot': d,Af,Ah,off,fl=.45,24,24,dict(LH=0,RF=0,RH=.5,LF=.5),70; bob=.03*sin(2*T); pit=0; nk=.02*sin(2*T)
    else: d,Af,Ah,off,fl=1,0,0,dict(LH=0,RH=.0,LF=0,RF=0),0; bob=0;pit=0;nk=.03*sin(T)
    ox=kind=='oryx'
    s=.86 if ox else 1
    body=[(.54,0,1.20,.24),(.30,0,1.18,.295),(-.02,0,1.18,.275),(-.34,0,1.25,.245),(-.60,0,1.27,.25)]
    if ox: body=[(a,b,c,r*.9) for a,b,c,r in body]
    top=[(.38,0,1.44,.09),(-.02,0,1.40,.09),(-.45,0,1.47,.08)]
    base=(.60,1.30)
    ext=-.32 if gait=='gallop' else (-.05 if gait=='trot' else .02)
    if ox: neck=[(.55,0,1.28,.20),(.80,0,1.53,.135),(1.0,0,1.76,.10)]; head=[(1.02,0,1.80,.095),(1.17,0,1.70,.08),(1.36,0,1.57,.05)]
    else: neck=[(.50,0,1.24,.25),(.79,0,1.60,.18),(1.0,0,1.90,.12)]; head=[(1.05,0,1.95,.10),(1.20,0,1.78,.088),(1.40,0,1.53,.060)]
    jaw=[(1.11,0,1.81,.108)]; 
    hr=lambda P:rot(rot(P,base,ext+nk),(0,1.2),pit)
    b=lambda P:[(x,y,z+bob,r) for x,y,z,r in P]
    body=b(rot(body,(0,1.2),pit)); top=b(rot(top,(0,1.2),pit)); neck=b(hr(neck)); head=b(hr(head)); jaw=b(hr(jaw))
    pr=chain(body,.12,.86)+chain(top,.12,.7)+chain(neck,.10,.62)+chain(head,.05,.72)+[cap(jaw[0][:3],jaw[0][3]*.95,k=.06,sy=.62)]
    ears=b(hr([(1.02,.055,2.0,.028),(1.02,.075,2.14,.008),(1.02,-.055,2.0,.028),(1.02,-.075,2.14,.008)] if not ox else [(1.0,.055,1.87,.028),(.92,.12,1.96,.008),(1.0,-.055,1.87,.028),(.92,-.12,1.96,.008)]))
    pr+=chain(ears[:2],.02)+chain(ears[2:],.02)
    if not ox: pr+=[cap(b(hr([(1.405,.035,1.54,.022)]))[0][:3],.03,k=.03),cap(b(hr([(1.36,0,1.46,.04)]))[0][:3],.042,k=.04)]
    k=.82 if ox else 1; hoofs=[]
    for n,o in off.items():
        sd=.15 if n[0]=='L' else -.15; p=ph-o
        if n[1]=='F':
            a,f=swing(p,Af,d,fl)
            st=b(rot([(.50,sd,1.17,.17)],(0,1.2),pit))[0]
            if gait=='stand': a=3 if sd>0 else -2
            P=leg(st,[(.24,a*.35-14,.115*k),(.40,a+f*.45,.062*k),(.31,a-f*1.0,.042*k),(.11,a+16-f*1.25,.046*k),(.07,a+20-f*1.35,.058*k)])
        else:
            a,f=swing(p,Ah,d,fl)
            st=b(rot([(-.56,sd,1.24,.21)],(0,1.2),pit))[0]
            if gait=='stand': a=0 if sd>0 else -5
            P=leg(st,[(.38,a*.75+20+f*.35,.13*k),(.40,a-26-f*.40,.062*k),(.37,a+3-f*.15-(8 if f else 0),.043*k),(.11,a+20-f*.9,.046*k),(.07,a+22-f*1.1,.058*k)])
        pr+=chain(P[:-1],.045)+[cap(P[-2][:3],.045*k,P[-1][:3],.06*k,.02)]
    # tail / mane
    out={'body':mesh(pr,.017)}
    tb=b(rot([(-.82,0,1.40,.05)],(0,1.2),pit))[0]
    w=1 if gait=='gallop' else .45 if gait=='trot' else .08
    if ox:
        out['dark']=mesh(chain([tb,(tb[0]-.16,0,tb[2]-.12,.025),(tb[0]-.26-.1*w,0,tb[2]-.45,.05)],.03)
          +sum([chain(b(hr([(1.03,q,1.90,.028),(.93,q*1.7,2.25,.02),(.76,q*2.4,2.72,.006)])),.01) for q in(.045,-.045)],[]),.012)
    else:
        tl=[];
        for q in range(7):
            yy=(q-3)*.028; pts=[tb]
            for i in range(1,8):
                u=i/7; pts.append((tb[0]-u*(.25+.62*w)-.02,yy*(1+u*1.6)+.04*u*sin(T+u*5+q),tb[2]+.10*w*sin(u*3)-u*u*(.85-.5*w)-.03*q*u+.05*u*sin(T*1-u*6+q*.6),.045*(1-u*.72)*(1.2 if .2<u<.7 else 1)))
            tl+=chain(pts,.03)
        mn=[]
        for q in range(13):
            u=q/12; bx=.52+(1.03-.52)*u; bz=1.51+(2.02-1.51)*u
            r0=b(hr([(bx-.05,0,bz,.03)]))[0]; L=.20+.05*sin(q*2.1)
            pts=[r0]+[(r0[0]-L*v*(w+.25),.05*v+.02*sin(q),r0[2]+.10*w*sin(v*2.6)*(1+.4*sin(T-v*3+q*.8))-L*v*(1-.72*w),.032*(1-v*.8)) for v in(.33,.66,1)]
            mn+=chain(pts,.03)
        out['hair']=mesh(tl+mn,.013)
    back=b(rot([(.08,0,1.50,0)],(0,1.2),pit))[0]
    return out,back,pit
def camel(ph,gait='walk'):
    T=2*pi*ph
    if gait=='walk': d,A,off,fl=.62,21,dict(LH=0,LF=.16,RH=.5,RF=.66),48; bob=.02*sin(2*T); nk=.04*sin(2*T)
    elif gait=='run': d,A,off,fl=.40,33,dict(LH=0,LF=.08,RH=.5,RF=.58),75; bob=.05*sin(2*T); nk=.06*sin(2*T+1)
    else: d,A,off,fl=1,0,dict(LH=0,LF=0,RH=0,RF=0),0; bob=0; nk=.03*sin(T)
    b=lambda P:[(x,y,z+bob,r) for x,y,z,r in P]
    pr=chain(b([(.66,0,1.62,.29),(.25,0,1.62,.375),(-.18,0,1.64,.36),(-.58,0,1.68,.27),(-.76,0,1.62,.20)]),.14,.84)
    pr+=chain(b([(.30,0,1.95,.13),(-.02,0,2.18,.13),(-.10,0,2.20,.12),(-.42,0,1.94,.13)]),.20,.8)
    e=.0 if gait!='run' else -.22
    nkf=lambda P:b(rot(P,(.8,1.6),e+nk))
    pr+=chain(nkf([(.78,0,1.58,.235),(1.06,0,1.44,.185),(1.32,0,1.50,.155),(1.52,0,1.76,.13),(1.62,0,2.08,.11),(1.66,0,2.28,.10)]),.09,.72)
    pr+=chain(nkf([(1.67,0,2.36,.10),(1.82,0,2.33,.09),(2.0,0,2.24,.068),(2.09,0,2.20,.058)]),.04,.8)+chain(nkf([(1.76,0,2.25,.05),(2.03,0,2.15,.038)]),.04,.8)
    for q in(.07,-.07): pr+=chain(nkf([(1.62,q,2.42,.028),(1.57,q*1.4,2.50,.012)]),.02)
    for n,o in off.items():
        sd=.17 if n[0]=='L' else -.17; a,f=swing(ph-o,A,d,fl)
        if gait=='stand': a=(2 if n[0]=='L' else -4)
        if n[1]=='F':
            st=b([(.56,sd,1.52,.17)])[0]
            P=leg(st,[(.28,a*.4-10,.12),(.50,a+f*.45,.066),(.02,a,.074),(.46,a-f*.9,.044),(.09,a+18-f*1.0,.05),(.08,a+55-f*.8,.07)])
        else:
            st=b([(-.58,sd,1.62,.19)])[0]
            P=leg(st,[(.46,a*.75+15+f*.3,.125),(.48,a-22-f*.32,.060),(.02,a,.066),(.46,a+4-f*.12-(6 if f else 0),.044),(.09,a+18-f*.8,.05),(.08,a+55-f*.8,.07)])
        pr+=chain(P,.045)
    pr+=chain(b([(-.90,0,1.76,.035),(-1.0,.02*sin(T),1.55,.022),(-1.0-.06*sin(T),.04*sin(T),1.22,.04)]),.03)
    # shaggy neck/hump fur
    return {'body':mesh(pr,.02)},b([(-.05,0,2.28,0)])[0],0
def turban(c,s=1.,tilt=.12,tail=True,t=0,fx=1):
    """c=head centre"""
    x,y,z=c; P=[]
    for i,(rz,rr,th,tt) in enumerate([(.045,.112,.040,.10),(.085,.112,.042,-.22),(.125,.098,.042,.26),(.155,.070,.040,-.1)]):
        pts=[]
        for a in np.linspace(0,2*pi,17):
            pts.append((x+s*(rr*cos(a)*1.12-.012),y+s*rr*sin(a)*.93,z+s*(rz+tt*rr*cos(a+i*1.3)+tilt*(-rr*cos(a))),s*th))
        P+=chain(pts,.012)
    P+=[cap((x-.01,y,z+.13*s),.07*s,k=.03)]
    if tail: P+=chain([(x-.12*s,y+.03,z+.05*s,.035*s),(x-.17*s,y+.04,z-.06*s,.035*s),(x-(.20+.03*sin(t))*s,y+.05,z-.22*s,.04*s),(x-(.26+.07*sin(t+1))*s,y+.05,z-.40*s,.03*s)],.02,1.5)
    return P
def headp(c,s=1.,beard=1.):
    x,y,z=c
    P=[cap((x-.02*s,y,z+.03*s),.098*s,k=.04,sy=.85),cap((x+.03*s,y,z-.045*s),.068*s,k=.05,sy=.85),
       cap((x+.082*s,y,z+.012*s),.012*s,(x+.112*s,y,z-.028*s),.014*s,.018),   # nose
       cap((x+.080*s,y+.022*s,z+.028*s),.018*s,(x+.080*s,y-.022*s,z+.028*s),.018*s,.02), # brow
       cap((x+.088*s,y,z-.058*s),.013*s,k=.02),cap((x+.086*s,y,z-.076*s),.013*s,k=.02),
       cap((x-.03*s,y,z-.05*s),.055*s,(x-.05*s,y,z-.20*s),.062*s,.04)]
    B=[cap((x+.066*s,y,z-.098*s),.032*s,(x+.085*s,y,z-.165*s),.022*s,.03),cap((x+.0*s,y+.05*s,z-.055*s),.026*s,(x+.06*s,y+.012,z-.10*s),.034*s,.03),
       cap((x+.0*s,y-.05*s,z-.055*s),.026*s,(x+.06*s,y-.012,z-.10*s),.034*s,.03),cap((x+.088*s,y+.02*s,z-.055*s),.009*s,(x+.088*s,y-.02*s,z-.055*s),.009*s,.012)]
    return P,B
def tube(fn,nz=48,na=72):
    V=[];F=[]
    for i in range(nz):
        for j in range(na): V.append(fn(i/(nz-1),2*pi*j/na))
    for i in range(nz-1):
        for j in range(na): a=i*na+j;b=i*na+(j+1)%na;F.append((a,b,b+na,a+na))
    return np.array(V),np.array(F)
def man(ph=0,wind=.5,arm='down',seed=0,woman=False,kneel=False):
    T=2*pi*ph; o={}
    H=1.60 if not woman else 1.52
    def robe(u,a):
        z=1.42*(1-u)+.03*u if not woman else 1.36*(1-u)+.02*u
        rx=.125+.10*u**.8; ry=.20-.03*sin(pi*u)+.05*u
        sh=max(0,1-u/.06); rx*=1-.55*sh; ry*=1-.55*sh
        fo=(.004+.028*u)*sin(a*9+seed+2.2*sin(u*2)+.6*sin(T+u*3))+(.02*u)*sin(a*5+1.3+seed)
        dx=-wind*.30*u**2*(1+.22*sin(T-u*4+a))
        return ((rx+fo)*cos(a)+dx,(ry+fo)*sin(a),z)
    o['robe']=tube(robe)
    def cloak(u,a):
        # opens at front
        aa=pi+(a-pi)*.80
        z=1.47-u*1.33; sh=max(0,1-u/.08)
        r=(.155+.13*u**.7); ry=(.245+.09*u)
        r*=1-.6*sh; ry*=1-.6*sh
        fo=(.006+.045*u)*sin(aa*8+seed*1.7+1.5*sin(u*2.5)+.8*sin(T-u*3))
        back=max(0,-cos(aa))
        dx=-wind*(.62*u**1.6)*(.35+back)*(1+.25*sin(T-u*5+aa))
        dz=wind*.24*u**2*back*(1+.3*sin(T-u*4))
        return ((r+fo)*cos(aa)+dx-.01,(ry+fo)*sin(aa),z+dz)
    v,f=tube(cloak); na=72; f=np.array([q for q in f if not (q[0]%na==na-1)]); o['cloak']=(v,f)
    hc=(.035,0,H)
    if woman:
        P=headp(hc,.95)[0]; o['skin']=mesh(P,.008)
        def veil(u,a):
            aa=pi+(a-pi)*.74; z=H+.125-u*.95; q=min(1,u/.16)
            r=.125*(1-(1-q)**2)**.5*(1)+.09*max(0,u-.2); ry=.112*(1-(1-q)**2)**.5+.16*max(0,min(1,(u-.18)/.2))**.8
            fo=(.03*u)*sin(aa*9+1.2*sin(T-u*3)); back=max(0,-cos(aa))
            return (hc[0]-.02+(r+fo)*cos(aa)-wind*.75*u**1.5*(.25+back)*(1+.25*sin(T-u*5)),(ry+fo)*sin(aa),z+wind*.35*u**2*back*(1+.3*sin(T-u*4)))
        v,f=tube(veil,56); f=np.array([q for q in f if not (q[0]%na==na-1)]); o['veil']=(v,f)
    else:
        P,B=headp(hc); o['skin']=mesh(P,.008); o['beard']=mesh(B,.007); o['turban']=mesh(turban(hc,1,t=T),.009)
    A=[];hand=[]
    def armc(s,e,h): A.extend(chain([(s[0],s[1],s[2],.075),(e[0],e[1],e[2],.07),(h[0],h[1],h[2],.062)],.04)); q_=np.array(h)-np.array(e); q_/=np.linalg.norm(q_); hand.append(cap(tuple(np.array(h)+q_*.05),.036,tuple(np.array(h)+q_*.15),.026,.02))
    if arm=='spear': armc((.0,.20,1.36),(.10,.30,1.12),(.34,.27,1.28)); o['shaft']=mesh(chain([(.40,.27,.02,.013),(.40,.27,2.35,.011)],.01),.009); o['steel']=mesh(chain([(.40,.27,2.33,.016),(.40,.27,2.42,.028),(.40,.27,2.62,.003)],.01,.5),.007)
    elif arm=='sword':
        w=.10*sin(T); armc((.02,.20,1.38),(.22,.28,1.50),(.42,.24,1.72)); h=(.46,.24,1.74); o['steel']=mesh(chain([(h[0]-.02,h[1],h[2],.018),(h[0]+.22,h[1],h[2]+.42,.026),(h[0]+.36,h[1],h[2]+.82,.006)],.01,.35),.008)
    elif arm=='give': armc((.02,.20,1.36),(.20,.24,1.12),(.50,.16,1.14)); armc((.02,-.20,1.36),(.20,-.24,1.12),(.50,-.10,1.14)); o['gift']=mesh([cap((.60,.03,1.20),.10,k=.03),cap((.60,.03,1.31),.035,k=.04)],.012)
    elif arm=='point': armc((.02,.20,1.38),(.28,.24,1.36),(.62,.22,1.46))
    elif arm=='mock': armc((.02,.18,1.32),(.20,.22,1.10),(.20,.10,1.36+.02*sin(T)))
    if A: o['sleeve']=mesh(A,.012); o['hand']=mesh(hand,.009)
    return o
def rider(back,pit,ph,spear=True,lean=.25,robew=1.,fig='man'):
    T=2*pi*ph; bx,_,bz,_=back; o={}
    sh=(bx+lean*.55,0,bz+.55); hd=(sh[0]+.07+lean*.12,0,sh[2]+.24)
    P=chain([(bx,0,bz+.08,.17),(bx+lean*.3,0,bz+.32,.155),(sh[0],0,sh[2]-.03,.13)],.08,1.15)
    P+=[cap((sh[0],.17,sh[2]-.03),.075,(sh[0],-.17,sh[2]-.03),.075,.06)]
    for q in(1,-1): P+=chain([(bx+.02,q*.15,bz+.04,.125),(bx+.34,q*.29,bz-.16,.10),(bx+.20,q*.33,bz-.52,.075)],.06); 
    ft=[cap((bx+.20,q*.33,bz-.55),.045,(bx+.31,q*.33,bz-.62),.035,.02) for q in(1,-1)]
    el=(sh[0]+.10,-.27,sh[2]-.24); h2=(sh[0]+.36,-.10,sh[2]-.26)
    P+=chain([(sh[0],-.18,sh[2]-.04,.07),(*el,.06),(*h2,.05)],.04)
    if spear:
        e1=(sh[0]-.10,.31,sh[2]-.18); h1=(sh[0]+.20,.30,sh[2]-.12+.02*sin(T))
        P+=chain([(sh[0],.18,sh[2]-.04,.07),(*e1,.06),(*h1,.05)],.04)
        a=-.10+.02*sin(T); L1,L2=1.55,.95
        tip=(h1[0]+L1*cos(a),.30,h1[2]+L1*sin(a)); bt=(h1[0]-L2*cos(a),.30,h1[2]-L2*sin(a))
        o['shaft']=mesh(chain([(*bt,.014),(*tip,.012)],.01),.011)
        o['steel']=mesh(chain([(*tip,.016),(tip[0]+.08*cos(a),.30,tip[2]+.08*sin(a),.03),(tip[0]+.30*cos(a),.30,tip[2]+.30*sin(a),.004)],.01,.5),.008)
        ft.append(cap(h1,.045,k=.02))
    else:
        e1=(sh[0]+.10,.27,sh[2]-.24); h1=(sh[0]+.36,.10,sh[2]-.26); P+=chain([(sh[0],.18,sh[2]-.04,.07),(*e1,.06),(*h1,.05)],.04)
    o['robe']=mesh(P,.016); o['skin']=mesh(headp(hd)[0]+ft,.011); o['beard']=mesh(headp(hd)[1],.008); o['turban']=mesh(turban(hd,1,t=T),.010)
    nz,na=30,22;V=[];F=[]  # flying cloak
    for i in range(nz):
        u=i/(nz-1)
        for j in range(na):
            v=j/(na-1)*2-1; W=robew
            y=v*(.20+.16*u); fo=.045*u*sin(v*8+1.3*sin(T-u*4))+.10*u*W*sin(T*1-u*6.5+v*.8)
            x=sh[0]-.10*(1-u)-.02-(u*(.35+.65*W))+.10*v*v*(1-u); z=sh[2]+.07-.05*v*v-u*(1.05-.72*W)+fo
            V.append((x,y,z))
    for i in range(nz-1):
        for j in range(na-1): a=i*na+j;F.append((a,a+1,a+na+1,a+na))
    o['cloak']=(np.array(V),np.array(F)); return o
def howdah(back,ph):
    T=2*pi*ph; bx,_,bz,_=back; sw=.05*sin(2*T); o={}
    def dome(u,a):
        q=u; r=.52*(sin(min(q/.42,1)*pi/2))**.8 if q<.42 else .52+.06*(q-.42)
        z=bz+1.28-1.35*q if q>.42 else bz+1.28-.567*(1-cos(q/.42*pi/2))
        c=np.sign(cos(a))*abs(cos(a))**.7; s=np.sign(sin(a))*abs(sin(a))**.7
        fo=.022*sin(a*14)*max(0,q-.3)+.02*max(0,q-.6)*sin(T*2+a*3)
        return (bx+(r+fo)*c+sw*(1-q),(r*.85+fo)*s,z)
    o['cloth']=tube(dome,50,112)
    def skirt(u,a):
        r=.60; fo=.03*sin(a*11+T)*u
        return (bx+(r+fo)*cos(a),(.47+.06*u+fo)*sin(a),bz-.05-u*(.72 if abs(sin(a))>.5 else .25+.4*abs(sin(a)))+.02*sin(2*T+a*4)*u)
    o['cloth2']=tube(skirt,16,96)
    o['trim']=mesh(sum([chain([(bx+.55*cos(a)+sw*.5,.47*sin(a),bz+.70,.022),(bx+.55*cos(b)+sw*.5,.47*sin(b),bz+.70,.022)],.01) for a,b in zip(np.linspace(0,2*pi,25)[:-1],np.linspace(0,2*pi,25)[1:])],[])+[cap((bx+sw,0,bz+1.30),.045,(bx+sw,0,bz+1.42),.012,.02)],.014)
    return o
