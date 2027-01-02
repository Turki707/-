#!/usr/bin/env python3
"""صوت لكل سطر (edge-tts) + موسيقى مولّدة بالكامل (طبول وأوتار) + ملف توقيتات."""
import asyncio, json, os, subprocess, sys, wave
import numpy as np, edge_tts
SR = 48000
D = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(D, "build"); os.makedirs(B, exist_ok=True)
VOICE = "ar-SA-HamedNeural"

async def say(key, i, text):
    p = f"{B}/{key}_{i:02d}.mp3"
    for k in range(4):
        try:
            await edge_tts.Communicate(text, VOICE, rate="-8%", pitch="-4Hz",
                                       proxy=os.environ.get("HTTPS_PROXY")).save(p); break
        except Exception:
            if k == 3: raise
            await asyncio.sleep(2 ** k)
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",p,"-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
        "-ar",str(SR),"-ac","1","-f","f32le","-"])
    return np.frombuffer(raw, np.float32)

def pluck(f, d=1.6):
    n, p = int(SR*d), int(SR/f)
    buf = np.random.default_rng(int(f)).uniform(-1, 1, p); buf = (buf+np.roll(buf,1)+np.roll(buf,2))/3
    out = np.empty(n)
    for s in range(0, n, p):           # Karplus-Strong، دورة كاملة كل مرة
        m = min(p, n-s); out[s:s+m] = buf[:m]; buf = .496*(buf+np.roll(buf,1))
    return out*np.minimum(1, np.arange(n)[::-1]/2000)

def drum(f0, f1, d, noise):
    t = np.arange(int(SR*d))/SR
    f = f1+(f0-f1)*np.exp(-t*28)
    x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*5.5/d)
    return x+noise*np.random.default_rng(3).normal(size=t.size)*np.exp(-t*70)

def add(a, x, at, g):
    s = int(at*SR)
    if 0 <= s < a.size: m = min(x.size, a.size-s); a[s:s+m] += x[:m]*g

def music(total, start):
    a = np.zeros(int(total*SR)); t = np.arange(a.size)/SR
    for f, g in ((73.4,.10),(110,.06),(146.8,.05),(220,.02)):
        a += g*np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*.13*t))*(.75+.25*np.sin(2*np.pi*.09*t+f))
    big, tak = drum(115,54,.6,.12), drum(330,210,.14,.5)
    for h in np.arange(.3, start-.5, 1.5):                     # نبض هادئ قبل الطبول
        add(a, big, h, .28); add(a, big, h+.28, .17)
    b = 60/100
    notes = {n: pluck(f) for n, f in dict(d=146.8,e=164.8,f=174.6,g=196,a=220,b=233.1,c=261.6,D=293.7).items()}
    phr = ["a.g","f.g","a..","gfe","f.d","e.f","g.e","d..","D.c","b.a","g.a","f..","gfe","f.e","d.e","d.."]
    for k, at in enumerate(np.arange(start, total-1.6, 3*b)):   # إيقاع ثلاثي
        lv = min(1, .55+k*.08)
        add(a,big,at,.62*lv); add(a,big,at+1.5*b,.34*lv)
        for o,g in ((1,.16),(2,.20),(2.5,.11)): add(a,tak,at+o*b,g*lv)
        for j,n in enumerate(phr[k%16]):
            if n != ".": add(a,notes[n],at+j*b,.30*lv)
    for k, at in enumerate(np.arange(.9, start-1.2, 2.4)): add(a, notes["dafe"[k%4]], at, .16)
    add(a, big, total-1.4, .8); add(a, notes["d"], total-1.4, .4)
    return a*np.minimum(1, t/.6)*np.minimum(1, (total-t)/1.1)

async def build(key, film):
    L = film["lines"]; v = await asyncio.gather(*(say(key,i,l["say"]) for i,l in enumerate(L)))
    t, tl = 0, []
    for l, x in zip(L, v):
        d = .45 + x.size/SR + l.get("hold", .5)
        tl.append(dict(s=l["s"], t=l["t"], start=round(t,3), end=round(t+d,3))); t += d
    voice = np.zeros(int(t*SR))
    for s, x in zip(tl, v): add(voice, x/np.abs(x).max(), s["start"]+.45, .8)
    k = int(.25*SR); env = np.convolve(np.abs(voice)[::64], np.ones(k//64)/(k//64), "same")
    duck = 1-.58*np.clip(np.interp(np.arange(voice.size), np.arange(env.size)*64, env)/.06, 0, 1)
    mix = np.tanh(voice + .62*music(t, tl[film["drums_from"]]["start"])[:voice.size]*duck)
    with wave.open(f"{B}/{key}.wav","wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix*.93*32767).astype("<i2").tobytes())
    json.dump(dict(total=round(t,3), scenes=tl), open(f"{B}/{key}.json","w"), ensure_ascii=False)
    print(key, round(t,1), "s")

async def main():
    F = json.load(open(f"{D}/films.json"))
    await asyncio.gather(*(build(k, F[k]) for k in (sys.argv[1:] or F)))
asyncio.run(main())
