#!/usr/bin/env python3
"""تصفح تصنيفات Commons. browse_commons.py cats "Cat" ... | files video|image MINW "Cat" ..."""
import sys,json,re,os,time
from search_commons import api
db='build/commons.json'; D=json.load(open(db)) if os.path.exists(db) else {}
def files(c,kind,mw):
    j=api(action='query',generator='categorymembers',gcmtitle='Category:'+c,gcmtype='file',gcmlimit=200,prop='imageinfo',iiprop='url|size|extmetadata|mime',iiextmetadatafilter='LicenseShortName|Artist|LicenseUrl')
    P=j.get('query',{}).get('pages',{}).values(); print(f'## {c}: {len(P)}')
    for p in P:
        if 'imageinfo' not in p: continue
        i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value','')).strip()
        vid=i['mime'].startswith('video') or p['title'].endswith(('.webm','.ogv'))
        if (kind=='video')!=vid or i['width']<mw or (not vid and i['width']<i['height']): continue
        D[p['title']]=dict(url=i['url'],w=i['width'],h=i['height'],size=i['size'],dur=i.get('duration'),lic=g('LicenseShortName'),licurl=g('LicenseUrl'),artist=g('Artist'),page=i['descriptionurl'])
        print(f"{p['title'][5:]} | {i['width']}x{i['height']} {i.get('duration',0) or 0:.0f}s {i['size']//1000000}MB | {g('LicenseShortName')} | {g('Artist')[:22]}")
    json.dump(D,open(db,'w'),ensure_ascii=False,indent=1)
if sys.argv[1]=='cats':
    for c in sys.argv[2:]:
        j=api(action='query',list='categorymembers',cmtitle='Category:'+c,cmtype='subcat',cmlimit=300); print('##',c,':',' | '.join(x['title'][9:] for x in j['query']['categorymembers'])); time.sleep(2)
else:
    for c in sys.argv[4:]: files(c,sys.argv[2],int(sys.argv[3])); sys.stdout.flush(); time.sleep(2)
