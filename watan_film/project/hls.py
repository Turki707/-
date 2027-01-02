import sys,re,requests,subprocess,urllib.parse as U
from concurrent.futures import ThreadPoolExecutor
S=requests.Session(); S.headers['User-Agent']='film-asset-fetcher/1.0'
i=sys.argv[1]; t=open(f'build/web/{i}.m3u8').read().split('\n'); u=[t[k+1] for k,l in enumerate(t) if 'RESOLUTION=1920x1080' in l][0].strip()
m=S.get(u,timeout=60).text; seg=[U.urljoin(u,l.strip()) for l in m.split('\n') if l.strip() and l[0]!='#']
with ThreadPoolExecutor(6) as ex: d=list(ex.map(lambda s:S.get(s,timeout=120).content,seg))
ts=f'build/{i}.ts'; open(ts,'wb').write(b''.join(d)); subprocess.run(['ffmpeg','-v','error','-y','-i',ts,'-c','copy',f'../assets/video/dvids/{i}.mp4'],check=True); print(i,len(seg),'ok')
