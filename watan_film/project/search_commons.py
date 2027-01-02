#!/usr/bin/env python3
"""بحث Wikimedia Commons عبر الواجهة الرسمية. الاستخدام: search_commons.py video|image MINWIDTH "q1" "q2" ..."""
import requests,sys,time,json,re,os
S=requests.Session(); S.headers['User-Agent']='film-asset-fetcher/1.0 (python-requests)'
API='https://commons.wikimedia.org/w/api.php'
def api(**p):
    for a in range(60):
        r=S.get(API,params=dict(p,format='json'),timeout=40)
        if r.status_code==200:
            j=r.json()
            if 'error' not in j: return j
            print('API error',j['error'].get('code'),file=sys.stderr); time.sleep(6); continue
        w=int(r.headers.get('retry-after',5) or 5); print('HTTP',r.status_code,'wait',w,r.text[:120] if a==0 else '',file=sys.stderr); time.sleep(max(w,5)+2)
    sys.exit('commons refused')
if __name__=='__main__':
    kind,mw=sys.argv[1],int(sys.argv[2]); db='build/commons.json'; D=json.load(open(db)) if os.path.exists(db) else {}
    for q in sys.argv[3:]:
        ft='filetype:video' if kind=='video' else 'filetype:bitmap'
        j=api(action='query',generator='search',gsrnamespace=6,gsrlimit=40,gsrsearch=f'{q} {ft} filew:>{mw}',prop='imageinfo',iiprop='url|size|extmetadata|mime',iiextmetadatafilter='LicenseShortName|Artist|LicenseUrl')
        P=sorted(j.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']); print(f'## {q}: {len(P)}')
        for p in P:
            i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value','')).strip()
            new=p['title'] not in D; D[p['title']]=dict(url=i['url'],w=i['width'],h=i['height'],size=i['size'],dur=i.get('duration'),lic=g('LicenseShortName'),licurl=g('LicenseUrl'),artist=g('Artist'),page=i['descriptionurl'])
            if new: print(f"{p['title'][5:]} | {i['width']}x{i['height']} {i.get('duration',0) or 0:.0f}s {i['size']//1000000}MB | {g('LicenseShortName')} | {g('Artist')[:25]}")
        sys.stdout.flush(); json.dump(D,open(db,'w'),ensure_ascii=False,indent=1); time.sleep(5)
