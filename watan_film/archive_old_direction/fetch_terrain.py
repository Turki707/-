#!/usr/bin/env python3
"""يجهز تضاريس المواقع: لون من Sentinel-2 L2A (القنوات الخام B04/B03/B02 بدقة 10m) وارتفاع من Copernicus DEM 30m، عبر AWS Open Data."""
import os,re,sys,json,math,requests,numpy as np,rasterio,mgrs
from rasterio.windows import Window
from rasterio.warp import reproject,Resampling,transform,transform_bounds
from rasterio.merge import merge
from concurrent.futures import ThreadPoolExecutor
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES',GDAL_HTTP_MAX_RETRY='4',GDAL_CACHEMAX='256')
if os.path.exists('/root/.ccr/ca-bundle.crt'): os.environ.setdefault('CURL_CA_BUNDLE','/root/.ccr/ca-bundle.crt')
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'; OUT='../assets/terrain'; os.makedirs(OUT,exist_ok=True)
# الاسم: (عرض، طول، كم)
P=dict(alula=(26.70,37.90,44),tuwaiq=(24.93,46.05,44),riyadh=(24.74,46.68,40),makkah=(21.42,39.83,32),madinah=(24.47,39.61,32),jeddah=(21.56,39.17,40),
 asir=(18.22,42.35,44),empty_quarter=(19.6,50.9,44),redsea=(25.60,36.75,44),khaybar=(25.68,39.95,40),hisma=(28.20,35.55,44))
def best(t):
    z,l,s=t[:-3],t[-3],t[-2:]; c=[]
    for y,m in((2023,1),(2023,2),(2024,2),(2023,11)):
        x=requests.get(B,params={'list-type':2,'delimiter':'/','prefix':f'sentinel-s2-l2a-cogs/{int(z)}/{l}/{s}/{y}/{m}/'},timeout=30).text
        c+=re.findall(r'<Prefix>([^<]+_L2A/)</Prefix>',x)
    def cc(p):
        n=p.rstrip('/').split('/')[-1]
        try: q=requests.get(B+p+n+'.json',timeout=30).json()['properties']; return q.get('eo:cloud_cover',99)+q.get('s2:nodata_pixel_percentage',q.get('sentinel:data_coverage') and 100-q['sentinel:data_coverage'] or 0),p
        except Exception: return 999,p
    with ThreadPoolExecutor(8) as ex: return sorted(ex.map(cc,c))
def go(n):
    f=f'{OUT}/{n}.npz'
    if os.path.exists(f): return
    la,lo,km=P[n]; t=mgrs.MGRS().toMGRS(la,lo,MGRSPrecision=0); cand=best(t); score,p=cand[0]
    for score,p in cand:
        with rasterio.open(B+p+'TCI.tif') as s:
            x,y=transform('EPSG:4326',s.crs,[lo],[la]); r,c=s.index(x[0],y[0]); w=int(km*100); r0=min(max(r-w//2,0),s.height-w); c0=min(max(c-w//2,0),s.width-w)
            q=s.read(window=Window(c0,r0,w,w),out_shape=(3,128,128))
            if (q.sum(0)==0).mean()<.001 and (q.min(0)>235).mean()<.02: break
    with rasterio.open(B+p+'TCI.tif') as s:
        x,y=transform('EPSG:4326',s.crs,[lo],[la]); r,c=s.index(x[0],y[0]); w=int(km*100)
        r0=min(max(r-w//2,0),s.height-w); c0=min(max(c-w//2,0),s.width-w); win=Window(c0,r0,w,w)
        tr=s.window_transform(win); crs=s.crs
    def band(k):
        with rasterio.open(B+p+k+'.tif') as s: return s.read(1,window=win)
    with ThreadPoolExecutor(3) as ex: rgb=np.stack(list(ex.map(band,['B04','B03','B02'])),2)
    b=transform_bounds(crs,'EPSG:4326',*rasterio.transform.array_bounds(w,w,tr)); g=w//3
    dem=np.zeros((g,g),'f4'); dt=tr*rasterio.Affine.scale(3)
    for a in range(math.floor(b[1]),math.floor(b[3])+1):
        for o in range(math.floor(b[0]),math.floor(b[2])+1):
            k=f'Copernicus_DSM_COG_10_N{a:02d}_00_E{o:03d}_00_DEM'
            try:
                with rasterio.open(f'https://copernicus-dem-30m.s3.amazonaws.com/{k}/{k}.tif') as d:
                    z=np.full((g,g),np.nan,'f4'); reproject(rasterio.band(d,1),z,dst_transform=dt,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.cubic); dem=np.where(np.isnan(z),dem,z)
            except rasterio.errors.RasterioIOError: pass
    np.savez(f,rgb=rgb,dem=dem,km=km,src=B+p)
    import cv2; cv2.imwrite(f'build/t_{n}.jpg',cv2.resize((np.clip(rgb[:,:,::-1]/7000,0,1)**.6*255).astype('u1'),(700,700),interpolation=cv2.INTER_AREA))
    print(n,t,p.split('/')[-2],f'score={score:.1f} shift=({r0-(r-w//2)},{c0-(c-w//2)}) dem {dem.min():.0f}..{dem.max():.0f} black={(rgb.sum(2)==0).mean():.3f}',flush=True)
with ThreadPoolExecutor(3) as ex:
    for n,e in [(n,ex.submit(go,n)) for n in(sys.argv[1:] or P)]:
        try: e.result()
        except Exception as x: print(n,'ERR',repr(x)[:200])
