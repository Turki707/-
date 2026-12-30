import sys,os,time,json; from bl import *; import creat as K; from materials import M
def hr(ph,g,**k): h,b,p=K.horse(ph,g); return {**h,**{'r_'+n:v for n,v in K.rider(b,p,ph,**k).items()}}
def cm(ph,g,ex=None):
    c,b,p=K.camel(ph,g); o={'camel':c['body']}
    if ex=='how': o.update(K.howdah(b,ph))
    if ex=='rid': o.update({'r_'+n:v for n,v in K.rider((b[0]+.02,0,b[2]-.02,0),p,ph,False,.12,.75).items()})
    return o
def ox(ph): h,b,p=K.horse(ph,'gallop','oryx'); h['oryx']=h.pop('body'); return h
S={ # name:(fn,frames,(cx,cz,scale m),(w,h))
'ride':(lambda p:hr(p,'gallop'),20,(.25,1.35,4.7),(1000,680)),
'trot':(lambda p:K.horse(p,'trot')[0],24,(.1,1.15,3.1),(960,820)),
'hstand':(lambda p:K.horse(p,'stand')[0],24,(.15,1.15,2.9),(900,820)),
'oryx':(ox,18,(.15,1.35,3.2),(760,740)),
'howdah':(lambda p:cm(p,'walk','how'),36,(.45,1.85,4.1),(860,820)),
'camel':(lambda p:cm(p,'walk'),36,(.45,1.35,3.6),(760,640)),
'crun':(lambda p:cm(p,'run','rid'),24,(.45,1.8,4.1),(1000,960)),
'cstand':(lambda p:cm(p,'stand'),24,(.45,1.35,3.6),(760,640)),
'man':(lambda p:K.man(p,.45),32,(-.15,.98,2.15),(560,560)),
'spear':(lambda p:K.man(p,.5,'spear',2),32,(-.1,1.33,2.75),(560,620)),
'sword':(lambda p:K.man(p,.6,'sword',1),32,(.0,1.33,2.8),(620,640)),
'give':(lambda p:K.man(p,.3,'give',3),32,(.0,.98,2.15),(560,560)),
'point':(lambda p:K.man(p,.5,'point',1),32,(.0,.98,2.15),(560,560)),
'woman':(lambda p:K.man(p,.55,'down',4,True),32,(-.25,.95,2.3),(640,560)),
'mock':(lambda p:K.man(p,.4,'mock',4,True),32,(-.2,.95,2.15),(600,560)),
}
def do(name,i):
    fn,n,(cx,cz,sc),(w,h)=S[name]; out=f'spr/{name}_{i:02d}.png'
    if os.path.exists(out): return
    s=reset(w,h,12,True,1); s.cycles.use_denoising=False; m=M()
    world((.50,.46,.50),.42); sun(24,26,(1,.68,.40),7.0,2.5); sun(-120,35,(.75,.8,1),.8,20)
    for nm,(v,f) in fn(i/n).items(): obj(nm,v,f,m[nm.replace('r_','')])
    c=cam((cx+3,-40,cz+2.2),(cx,0,cz),ortho=sc); render(out)
if __name__=='__main__':
    k,N=int(sys.argv[1]),int(sys.argv[2]); jobs=[(n,i) for n in S for i in range(S[n][1])]
    if len(sys.argv)>3: jobs=[(n,0) for n in S]
    jobs.sort(key=lambda j:j[1]%4*0+(j[1]>0))
    for q,j in enumerate(jobs):
        if q%N==k: do(*j)
    print('DONE')
