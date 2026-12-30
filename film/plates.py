import sys,os,math; from bl import *
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(5); PT=[rng.random((256,256)) for _ in range(4)]
def vn(x,y,s=0):
    xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi;fx=fx**3*(fx*(fx*6-15)+10);fy=fy**3*(fy*(fy*6-15)+10);T=PT[s%4]
    g=lambda a,b:T[(a+s*37)&255,(b+s*91)&255]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,o=6,s=0,g=.5):
    a=1;t=0;n=0
    for i in range(o): t=t+a*vn(x,y,s+i);n+=a;a*=g;x,y=x*1.62+y*1.18+3.1,-x*1.18+y*1.62+7.7
    return t/n
def ridg(x,y,o=7,s=0):
    a=1;t=0;n=0;w=1
    for i in range(o): r=(1-abs(2*vn(x,y,s+i)-1))**2;t=t+a*r*w;w=np.clip(r*1.6,0,1);n+=a;a*=.5;x,y=x*1.62+y*1.18+3.1,-x*1.18+y*1.62+7.7
    return t/n
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def dune(x,y,L,s): # sharp crest dunes
    p=(y*.55+x*.83)/L+1.3*fbm(x/L*.35,y/L*.35,3,s); f=p-np.floor(p); prof=np.where(f<.72,(f/.72)**1.35,((1-f)/.28)**1.1)
    return prof*(.35+.95*vn(x/L*.45,y/L*.45,s+2))
H={}
H['dunes']=lambda x,y:14*dune(x,y,95,0)*sm(22,110,y)+42*dune(x+90,y,330,1)*sm(160,700,y)+1.1*fbm(x/9,y/9,3)*sm(3,20,y)+.5*fbm(x/30,y/30,2)
H['valley']=lambda x,y:420*ridg(x/820+3.3,y/820+.4,8)*sm(260,1500,y+abs(x)*1.1)*(.45+.75*sm(100,800,abs(x)))+.9*fbm(x/11,y/11,5)+.10*fbm(x/.6,y/.6,3)
H['spur']=lambda x,y:np.maximum(520*ridg(x/900+1.7,y/900+5.2,8)*sm(300,1700,y),0)+13*np.clip(1-((x-3.2)/21)**2-((y-52)/25)**2,0,1)**.9*(.62+.5*ridg(x/15,y/15,6))+.9*fbm(x/9,y/9,5)
H['harra']=lambda x,y:170*ridg(x/360+7.1,y/360+2.4,8)**1.3*sm(120,700,y)+16*np.clip(fbm(x/50,y/50,4,1)-.5,0,1)*sm(18,60,y)*4+.7*fbm(x/4,y/4,5)
H['plain']=lambda x,y:190*ridg(x/900+9.2,y/900+1.1,7)*sm(700,2600,y)+.9*fbm(x/14,y/14,5)+.05*fbm(x/.5,y/.5,3)
H['rawda']=lambda x,y:260*ridg(x/800+4.2,y/800+8.1,8)*sm(400,1800,y)+2.2*fbm(x/40,y/40,4)*sm(6,50,y)
H['dry']=lambda x,y:120*ridg(x/700+2.2,y/700+6.1,7)*sm(500,2200,y)+.35*fbm(x/14,y/14,4)
H['ridge']=lambda x,y:-.55*np.maximum(y-24,0)+1.2*fbm(x/8,y/8,5)-.02*x+260*ridg(x/800+6.2,y/800+3.1,8)*sm(400,1800,y)+.55*np.maximum(y-140,0)
def ground(col,col2,rockcol,kind):
    m=bpy.data.materials.new('g'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.12
    geo=N.new('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
    def noise(sc,det=8,st=(1,1,1)):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; L.new(pos,mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=.62; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
    def ramp(f,a,b_,c1,c2):
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a;e[1].position=b_;e[0].color=(*c1,1);e[1].color=(*c2,1); L.new(f,r.inputs[0]); return r.outputs[0]
    def mix(f,a,b_):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(f,x.inputs['Factor']); L.new(a,x.inputs[6]); L.new(b_,x.inputs[7]); return x.outputs[2]
    c=mix(noise(6),ramp(noise(.13),.35,.65,col,col2),ramp(noise(2.2),.3,.7,tuple(q*.72 for q in col),tuple(q*1.1 for q in col2)))
    sx=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],sx.inputs[0])
    if rockcol: 
        rk=ramp(noise(.05,10,(1,1,5)),.35,.65,tuple(q*.5 for q in rockcol),tuple(q*1.25 for q in rockcol)); c=mix(ramp(sx.outputs[2],.80,.93,(1,1,1),(0,0,0)),c,rk)
    L.new(c,b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.06
    if kind=='sand':
        w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=1.25; w.inputs['Distortion'].default_value=11; w.inputs['Detail'].default_value=2; w.inputs['Detail Scale'].default_value=.45; w.bands_direction='Y'; wm=N.new('ShaderNodeMapping'); wm.inputs['Rotation'].default_value=(0,0,.45); L.new(pos,wm.inputs[0]); L.new(wm.outputs[0],w.inputs['Vector']); L.new(w.outputs['Fac'],bp.inputs['Height']); bp.inputs['Strength'].default_value=.32
    elif kind=='crack':
        mp=N.new('ShaderNodeVectorMath'); nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=1.2; L.new(pos,nn.inputs['Vector']); mp.operation='ADD'; L.new(pos,mp.inputs[0]); L.new(nn.outputs['Color'],mp.inputs[1])
        v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.voronoi_dimensions='2D'; v.inputs['Scale'].default_value=1.35; L.new(mp.outputs[0],v.inputs['Vector'])
        r=ramp(v.outputs['Distance'],.0,.055,(0,0,0),(1,1,1)); L.new(r,bp.inputs['Height']); bp.inputs['Distance'].default_value=.16; bp.inputs['Strength'].default_value=1
        c=mix(ramp(v.outputs['Distance'],.005,.045,(1,1,1),(0,0,0)),c,ramp(noise(5),0,1,(.03,.018,.01),(.05,.03,.018))); L.new(c,b.inputs['Base Color'])
    else: L.new(noise(9,12),bp.inputs['Height'])
    L.new(bp.outputs[0],b.inputs['Normal']); return m
def terrain(h,m,near=2.5,far=5200,nx=560,ny=900,spread=.75):
    d=near*(far/near)**np.linspace(0,1,ny); u=np.linspace(-1,1,nx); X=(d[:,None]*spread+2)*u[None]; Y=np.repeat(d[:,None],nx,1); Z=h(X,Y); V=np.stack([X,Y,Z],-1).reshape(-1,3)
    i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); F=np.stack([i,i+1,i+nx+1,i+nx],1); return obj('ter',V,F,m)
def ico(s=3,seed=0,rough=.5):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=s,radius=1); v=np.array([p.co[:] for p in bm.verts]); f=np.array([[q.index for q in g.verts] for g in bm.faces]); bm.free()
    r=1+rough*(fbm(v[:,0]*1.4+seed*3.3+9,v[:,1]*1.4+v[:,2]*1.1+seed+9,5)-.5)*2; q=np.random.default_rng(seed)
    for _ in range(9): n=q.normal(size=3); n/=np.linalg.norm(n); dd=v@n; r=np.where(dd>.62,r*.62/np.maximum(dd,.62),r)
    return v*r[:,None],f
def scatter(meshes,h,m,n,dr,size,seed=0,spread=.62,flat=.7,avoid=None,sink=.25):
    q=np.random.default_rng(seed); ms=[]
    for v,f in meshes:
        me=bpy.data.meshes.new('i'); fast(me,v,f); me.update(); me.polygons.foreach_set('use_smooth',[False]*len(f)); me.materials.append(m); ms.append(me)
    for i in range(n):
        y=dr[0]*(dr[1]/dr[0])**q.random(); x=(y*spread+1)*(q.random()*2-1)
        if avoid and avoid(x,y): continue
        s=size[0]*(size[1]/size[0])**(q.random()**2.2); o=bpy.data.objects.new('i',ms[i%len(ms)]); o.location=(x,y,float(h(np.array(x),np.array(y)))-s*sink*(flat if sink>0 else 0)); o.scale=(s*(.8+.5*q.random()),s*(.8+.5*q.random()),s*flat); o.rotation_euler=(0,0,q.random()*6.28); bpy.context.scene.collection.objects.link(o)
def tuft(seed=0,n=46,ht=1,sp=.55,w=.035):
    q=np.random.default_rng(seed); V=[];F=[]
    for i in range(n):
        a=q.random()*6.28; r=q.random()**.5*.3; l=ht*(.5+.6*q.random()); le=sp*(.3+q.random()); x,y=r*cos(a),r*sin(a); pr=None
        for k in range(4):
            u=k/3; px=x+le*u**1.8*cos(a);py=y+le*u**1.8*sin(a);pz=l*u*(1-.25*u); ww=w*(1-u*.92); V+= [(px-ww*sin(a),py+ww*cos(a),pz),(px+ww*sin(a),py-ww*cos(a),pz)]
            if k: b=len(V); F.append((b-4,b-3,b-1,b-2))
    return np.array(V),np.array(F)
from math import sin,cos,pi
def acacia(seed=0,H_=5.,leaf=True,spreadc=3.2):
    from sdf import chain,mesh
    q=np.random.default_rng(seed); br=[];tips=[]
    def grow(p,d,l,r,dep):
        pts=[(*p,r)]
        for k in range(3): d=d+q.normal(size=3)*.16; d/=np.linalg.norm(d); p=p+d*l/3; pts.append((*p,r*(1-.12*(k+1))))
        br.extend(chain(pts,.04))
        if dep==0: tips.append(p); return
        for k in range(3 if dep>1 else 3):
            a=q.random()*6.28; dd=d*.75+np.array([cos(a),sin(a),.12+.1*dep])*.85; dd/=np.linalg.norm(dd); grow(p.copy(),dd,l*.68,r*.56,dep-1)
    grow(np.array([0,0,-.2]),np.array([.12,.05,1.]),H_*.42,.15,3); bark=mesh(br,.035)
    V=[];F=[]
    if leaf:
        for t in tips:
            for _ in range(330):
                c=t+q.normal(size=3)*np.array([.52,.52,.11]); s=.035+.03*q.random(); a=q.normal(size=3);a/=np.linalg.norm(a); b_=np.cross(a,q.normal(size=3)); b_/=np.linalg.norm(b_); n=len(V); V+=[c-a*s-b_*s*.4,c+a*s-b_*s*.4,c+a*s+b_*s*.4,c-a*s+b_*s*.4]; F.append((n,n+1,n+2,n+3))
    return bark,(np.array(V),np.array(F)) if leaf else None
def plant(tr,x,y,h,mb,ml,s=1,r=0):
    z=float(h(np.array(float(x)),np.array(float(y)))); obj('bk',*tr[0],mb,loc=(x,y,z-.1),rotz=r,scale=s)
    if tr[1] is not None: obj('lf',*tr[1],ml,False,loc=(x,y,z-.1),rotz=r,scale=s)
def tent(x,y,h,m,mp,W=4.2,D=3,Hh=2.3,r=0):
    nx,ny=60,40; X,Y=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny)); pk=np.max([np.exp(-3.2*np.abs(X-c)) for c in(-.62,0,.62)],0)
    Z=(Hh*.62+Hh*.42*pk*(1-np.abs(Y)**1.5*.6))*(1-np.abs(Y)**3*.72)-.12*(1-pk); z=float(h(np.array(float(x)),np.array(float(y))))
    V=np.stack([X*W,Y*D,Z],-1).reshape(-1,3); i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); obj('tn',V,np.stack([i,i+1,i+nx+1,i+nx],1),m,loc=(x,y,z),rotz=r)
    from sdf import chain,mesh
    obj('pl',*mesh(sum([chain([(c*W,-D*.98,-.1,.04),(c*W,-D*.80,Hh*.85,.035)],.01) for c in(-.95,-.62,0,.62,.95)]+[chain([(c*W,-D*.9,Hh*.60,.012),(c*W*1.35,-D*1.9,0,.012)],.01) for c in(-.9,0,.9)],[]),.03),mp,loc=(x,y,z),rotz=r)
W_,H_=1240,2160
def scene(name,mode):
    dm=mode=='z'; reset(W_//(2 if dm else 1),H_//(2 if dm else 1),1 if dm else 18,True,4)
    bark=mat('bk',(.10,.065,.04),.9,bump=.6,scale=12,stretch=(1,1,.2)); leafm=mat('lf',(.10,.13,.045),.7,trans=.4,var=.4,scale=3); basalt=mat('bs',(.035,.03,.032),.85,bump=.6,scale=6,var=.4); rock=mat('rk',(.30,.20,.13),.9,bump=.6,scale=6,var=.35); gr=mat('gr',(.17,.24,.055),.7,trans=.35,var=.4,scale=.6); dryg=mat('dg',(.42,.31,.14),.8,trans=.3,var=.3,scale=2); goat=mat('gt',(.035,.024,.018),.95,bump=.5,scale=14,var=.5,stretch=(.2,3,1)); rocks=[ico(3,i) for i in range(5)]; h=H[{'camp':'plain','night':'plain','drought':'dry','dawn':'valley','war':'plain','road':'plain'}.get(name,name)]
    el,az=16,38; sc=(1,.62,.32); st=6; amb=(.45,.5,.75); cz,fov,pitch=1.75,46,0.0
    if name=='dunes': g=ground((.62,.36,.16),(.72,.45,.22),None,'sand'); terrain(h,g); scatter([tuft(i) for i in range(4)],h,dryg,34,(7,60),(.35,.8),3,sink=.05,flat=1); az,el=22,13; cz=2.6
    if name=='dawn': g=ground((.34,.24,.16),(.44,.32,.21),(.26,.17,.12),'gravel'); terrain(h,g); scatter(rocks,h,rock,900,(3.5,140),(.03,.5),1); scatter([tuft(i) for i in range(4)],h,dryg,120,(5,90),(.25,.6),3,sink=.05,flat=1); plant(acacia(3),-5.2,21,h,bark,leafm,1.1); plant(acacia(5),11,48,h,bark,leafm,1.2); plant(acacia(8),-17,70,h,bark,leafm,1.2); az,el=52,12; sc=(1,.60,.40)
    if name=='spur': g=ground((.36,.25,.16),(.46,.33,.21),(.27,.17,.11),'gravel'); terrain(h,g); scatter(rocks,h,rock,700,(4,120),(.04,.7),2); scatter([tuft(i) for i in range(4)],h,gr,160,(4,70),(.2,.5),3,sink=.05,flat=1); az,el=20,30; sc=(1,.80,.58)
    if name=='harra': g=ground((.045,.036,.036),(.075,.058,.052),(.04,.03,.032),'gravel'); terrain(h,g); scatter(rocks,h,basalt,1500,(3.5,160),(.05,.8),4); scatter([tuft(i) for i in range(4)],h,dryg,60,(5,60),(.2,.5),3,sink=.05,flat=1); az,el=30,14; sc=(1,.52,.42); st=8
    if name=='camp': g=ground((.44,.30,.18),(.54,.38,.23),(.26,.17,.12),'gravel'); terrain(h,g); scatter(rocks,h,rock,300,(4,90),(.03,.25),1); scatter([tuft(i) for i in range(4)],h,dryg,90,(6,80),(.2,.55),3,sink=.05,flat=1); tent(-5.2,20,h,goat,bark,r=.28); tent(8,34,h,goat,bark,r=-.3); tent(-12,46,h,goat,bark); plant(acacia(4),9,60,h,bark,leafm,1.3); az,el=30,13
    if name=='night': g=ground((.44,.30,.18),(.54,.38,.23),(.26,.17,.12),'gravel'); terrain(h,g); scatter(rocks,h,rock,260,(4,60),(.03,.25),7); tent(3.6,17,h,goat,bark,r=-.22); tent(-9,30,h,goat,bark,r=.2); az,el,sc,st=120,38,(.55,.68,1),1.0; amb=(.10,.15,.32)
    if name=='war': g=ground((.46,.31,.19),(.55,.38,.24),(.26,.17,.12),'gravel'); terrain(h,g); scatter(rocks,h,rock,400,(4,120),(.03,.3),9); scatter([tuft(i) for i in range(4)],h,dryg,70,(6,80),(.2,.5),5,sink=.05,flat=1); az,el=70,11; sc=(1,.48,.25)
    if name=='road':
        rd=lambda y:1.2+3.2*np.sin(y/26)*np.minimum(y/40,1.6)
        h0=h; h=lambda x,y:h0(x,y)-.10*np.exp(-((x-rd(y))/1.5)**2); g=ground((.40,.27,.17),(.50,.35,.22),(.26,.17,.12),'gravel')
        N=g.node_tree.nodes;L=g.node_tree.links;b=N['Principled BSDF'];old=b.inputs['Base Color'].links[0].from_socket; at=N.new('ShaderNodeAttribute');at.attribute_name='road'; mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[7].default_value=(.86,.78,.66,1);L.new(at.outputs['Fac'],mx.inputs['Factor']);L.new(old,mx.inputs[6]);L.new(mx.outputs[2],b.inputs['Base Color'])
        o=terrain(h,g); co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); r=np.zeros(len(co),np.float32); n=fbm(co[:,0]*1.2,co[:,1]*.25,4)
        for k in(-1.15,-.45,.35,1.05): r=np.maximum(r,np.exp(-((co[:,0]-rd(co[:,1])-k-(n-.5)*.7)/.19)**2)*(.55+.7*n))
        a=o.data.attributes.new('road','FLOAT','POINT'); a.data.foreach_set('value',np.clip(r*(co[:,1]<900),0,1)); av=lambda x,y:abs(x-rd(y))<2.0; scatter(rocks,h,rock,900,(3.5,140),(.03,.4),1,avoid=av); scatter([tuft(i) for i in range(4)],h,dryg,160,(5,90),(.2,.55),3,sink=.05,flat=1,avoid=av); plant(acacia(9),-9,42,h,bark,leafm,1.2); az,el=30,24; sc=(1,.78,.55); cz=3.0
    if name=='rawda': g=ground((.13,.17,.05),(.25,.24,.09),(.12,.10,.09),'gravel'); terrain(h,g); scatter([tuft(i,60,.8,.4,.03) for i in range(6)],h,gr,5200,(3.2,60),(.22,.55),3,sink=.05,flat=1); scatter(rocks,h,basalt,170,(7,120),(.12,1.1),4); plant(acacia(3),-6.5,30,h,bark,leafm,1.2); plant(acacia(5),13,55,h,bark,leafm,1.3); az,el=28,28; sc=(1,.85,.62)
    if name=='drought':
        g=ground((.50,.35,.22),(.60,.43,.28),(.30,.2,.13),'crack'); terrain(h,g); plant(acacia(12,5,False),3.1,15,h,bark,None,1.0); plant(acacia(14,5,False),-12,40,h,bark,None,1.2); az,el=60,28; sc=(1,.80,.55); st=6.5
        from creat import camel
        # bleached ribs
        from sdf import chain,mesh; bone=mat('bn',(.75,.68,.55),.7,bump=.2); P=[]
        for i in range(8):
            for s in(1,-1): P+=chain([(i*.17,0,.42,.03)]+[(i*.17+.05*a,s*.42*sin(a*1.35),.42*cos(a*1.6)+.02,.022-.003*a) for a in(.4,.9,1.4,1.9)],.02)
        P+=chain([(-.5,0,.18,.05),(0,0,.42,.05),(.7,0,.45,.05),(1.3,0,.40,.05),(1.8,0,.10,.04)],.02)+chain([(-.6,0,.14,.12),(-.95,.05,.08,.07)],.05); obj('bones',*mesh(P,.013),bone,loc=(-1.9,8.2,.12),rotz=.35)
    if name=='ridge': g=ground((.38,.26,.17),(.47,.33,.21),(.27,.17,.11),'gravel'); terrain(h,g); scatter(rocks,h,rock,900,(3.5,24),(.03,.6),2); scatter([tuft(i) for i in range(4)],h,dryg,90,(4,24),(.2,.5),3,sink=.05,flat=1); az,el=30,10; sc=(1,.55,.28)
    z0=float(h(np.array(0.),np.array(3.)))
    c=cam((0,0,z0+cz),(0,100,z0+cz+100*math.tan(math.radians(pitch))),fov); c.data.shift_y=.085
    if dm:
        m=bpy.data.materials.new('z');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();cd=N.new('ShaderNodeCameraData');lg=N.new('ShaderNodeMath');lg.operation='LOGARITHM';lg.inputs[1].default_value=10;L.new(cd.outputs['View Z Depth'],lg.inputs[0]);dv=N.new('ShaderNodeMath');dv.operation='DIVIDE';dv.inputs[1].default_value=4;L.new(lg.outputs[0],dv.inputs[0]);e=N.new('ShaderNodeEmission');L.new(dv.outputs[0],e.inputs[0]);ou=N.new('ShaderNodeOutputMaterial');L.new(e.outputs[0],ou.inputs[0])
        s=bpy.context.scene; bpy.context.view_layer.material_override=m; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.cycles.use_denoising=False; s.render.image_settings.color_depth='16'; world((0,0,0),0); render(f'plate/{name}_z.png')
    else: world(amb,.55); sun(az,el,sc,st,1.2); render(f'plate/{name}.png')
if __name__=='__main__':
    for n in sys.argv[1:]:
        if not os.path.exists(f'plate/{n}_z.png'): scene(n,'z')
        if not os.path.exists(f'plate/{n}.png'): scene(n,'c')
        print('ok',n,flush=True)
