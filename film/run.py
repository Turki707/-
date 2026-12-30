# render segments listed, skipping finished ones
import sys,os,subprocess,scenes as S
for k in map(int,sys.argv[1:]):
    o=f'seg/{k:02d}.mp4'
    if os.path.exists(o): continue
    a=round(S.SEG[k][0]*24); b=round(S.SEG[k][1]*24)
    if subprocess.run([sys.executable,'scenes.py','r',str(a),str(b),o+'.tmp.mp4']).returncode==0: os.rename(o+'.tmp.mp4',o)
