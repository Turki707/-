import asyncio,edge_tts,os,json,subprocess
from verses import V
P=os.environ.get("HTTPS_PROXY")
async def one(i,h,t):
    f=f"tts/{i:02d}{h}.mp3"
    for k in range(5):
        try:
            await edge_tts.Communicate(t,"ar-SA-HamedNeural",rate="-22%",pitch="-9Hz",proxy=P).save(f); return
        except Exception as e: print(f,repr(e)[:150]); await asyncio.sleep(2)
async def main():
    for i,(a,b) in enumerate(V):
        await asyncio.gather(one(i,'a',a+"،"),one(i,'b',b+"."))
asyncio.run(main())
