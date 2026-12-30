import numpy as np
from skimage.measure import marching_cubes
def cap(a,ra,b=None,rb=None,k=.05,sy=1.0): 
    if b is None: b=(a[0]+1e-4,a[1],a[2]); 
    return (np.array(a,float),ra,np.array(b,float),ra if rb is None else rb,k,sy)
def chain(pts,k=.05,sy=1.0):  # pts: [(x,y,z,r),...]
    return [cap(p[:3],p[3],q[:3],q[3],k,sy) for p,q in zip(pts[:-1],pts[1:])]
def mesh(prims,h=.02,pad=.06):
    lo=np.min([np.minimum(p[0]-p[1],p[2]-p[3]) for p in prims],0)-pad
    hi=np.max([np.maximum(p[0]+p[1],p[2]+p[3]) for p in prims],0)+pad
    n=np.ceil((hi-lo)/h).astype(int)+1
    ax=[(lo[i]+h*np.arange(n[i])).astype(np.float32) for i in range(3)]
    D=np.full(n,.3,np.float32)
    for a,ra,b,rb,k,sy in prims:
        m=max(.12,k*2)
        l=np.minimum(a-ra,b-rb)-m; u=np.maximum(a+ra,b+rb)+m
        i0=np.clip(((l-lo)/h).astype(int),0,n-1); i1=np.clip(np.ceil((u-lo)/h).astype(int)+1,1,n)
        s=tuple(slice(i0[j],i1[j]) for j in range(3))
        X,Y,Z=np.meshgrid(*[ax[j][s[j]] for j in range(3)],indexing='ij',sparse=True)
        d=b-a; L=max(d@d,1e-9)
        t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/L,0,1)
        dist=np.sqrt((X-a[0]-t*d[0])**2+((Y-a[1]-t*d[1])/sy)**2+(Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
        o=D[s]; hh=np.maximum(k-np.abs(o-dist),0)/k
        D[s]=np.minimum(o,dist)-hh*hh*k*.25
    v,f,_,_=marching_cubes(D,0,spacing=(h,h,h))
    return v+lo,f[:,::-1]
