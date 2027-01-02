import sys,json,time
from search_commons import api,S
Q={'haram_timelapse':'Time lapse of Masjid al-Ḥarām (kaaba) & hajj rites.webm','tawaf2016':'Tawaf Ifadha 2016 with Amm Salim.webm','jeddah_fountain':"Jet d'eau of jeddah, saudi arabia.webm"}
for fn,t in Q.items():
    i=list(api(action='query',titles='File:'+t,prop='imageinfo',iiprop='url|size')['query']['pages'].values())[0]['imageinfo'][0]
    for a in range(25):
        r=S.get(i['url'],timeout=300)
        if r.ok: open(f'../assets/video/commons/{fn}.webm','wb').write(r.content); print(fn,'ok',len(r.content),flush=True); break
        w=int(r.headers.get('retry-after',20) or 20); print(fn,r.status_code,'retry',w,flush=True); time.sleep(max(w,15)+3)
