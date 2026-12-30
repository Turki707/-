import sys; from plates import *
def go(n):
    reset(4096,2048,14,False,4); s=bpy.context.scene; h=lambda x,y:.10*fbm(np.asarray(x)/2.2+50,np.asarray(y)/2.2+50,5)
    g={'desert':((.46,.32,.20),(.56,.40,.25)),'rawda':((.17,.19,.06),(.27,.25,.10)),}[n]; m=ground(*g,None,'gravel'); X,Y=np.meshgrid(np.linspace(-17,17,700),np.linspace(-9,9,380)); V=np.stack([X,Y,h(X,Y)],-1).reshape(-1,3); i=np.arange(379*700).reshape(379,700)[:,:-1].ravel(); obj('g',V,np.stack([i,i+1,i+701,i+700],1),m)
    r=mat('rk',(.30,.21,.14) if n=='desert' else (.07,.06,.06),.9,bump=.6,scale=6,var=.4); q=np.random.default_rng(1); R=[ico(2,i) for i in range(5)]; ms=[]
    for v,f in R: me=bpy.data.meshes.new('r'); fast(me,v,f); me.materials.append(r); ms.append(me)
    G=[tuft(i,40,1,.7,.05) for i in range(4)]; gm=mat('gr',(.20,.27,.07),.7,trans=.3,var=.4,scale=.8) if n!='desert' else mat('gr',(.45,.33,.16),.7,trans=.3,var=.3,scale=2); mg=[]
    for v,f in G: me=bpy.data.meshes.new('t'); fast(me,v,f); me.materials.append(gm); mg.append(me)
    for k in range(2600 if n=='desert' else 900): x,y=q.uniform(-16,16),q.uniform(-8,8); z=.012+.06*q.random()**5; o=bpy.data.objects.new('r',ms[k%5]); o.location=(x,y,float(h(x,y))); o.scale=(z,z*1.2,z*.7); o.rotation_euler=(0,0,q.random()*6); s.collection.objects.link(o)
    for k in range(60 if n=='desert' else 5200): x,y=q.uniform(-16,16),q.uniform(-8,8); z=(.08+.1*q.random()) if n=='desert' else .10+.13*q.random(); o=bpy.data.objects.new('t',mg[k%4]); o.location=(x,y,float(h(x,y))); o.scale=(z,)*3; o.rotation_euler=(0,0,q.random()*6); s.collection.objects.link(o)
    world((.5,.55,.75),.55); sun(28,22,(1,.70,.42),6,1.2); cam((0,0,30),(0,.0001,0),ortho=32); render(f'plate/g_{n}.png')
    import cv2; a=cv2.imread(f'plate/g_{n}.png').astype(np.float32); b=200
    for ax in(0,1): # seamless
        a=np.moveaxis(a,ax,0); w=np.linspace(0,1,b)[:,None,None]; head=a[:b]*w+a[-b:]*(1-w); a=np.concatenate([head,a[b:-b]]); a=np.moveaxis(a,0,ax)
    lo=cv2.GaussianBlur(a,(0,0),160); a=a-lo*.7+lo.mean((0,1))*.7; cv2.imwrite(f'plate/gnd_{n}.png',np.clip(a,0,255))
for n in sys.argv[1:]: go(n); print('ok',n)
