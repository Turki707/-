#!/usr/bin/env python3
"""
يلقي القصيدة بصوت سعودي (edge-tts / ar-SA-HamedNeural) ويركّبها على صورة أو فيديو،
مع ظهور كل بيت بالضبط وقت ما ينقال.

الاستخدام:
    pip install edge-tts          # + ffmpeg وخط عربي (Amiri)
    python3 make_poem_video.py --poem poem.txt --bg photo.jpg  --out poem.mp4
    python3 make_poem_video.py --poem poem.txt --bg clip.mp4   --out poem.mp4

الفكرة: كل بيت يتولّد بملف صوت لحاله، فنعرف مدته بالضبط، وبعدين نلصقها
مع وقفة قصيرة بين الأبيات ونبني ملف ترجمة ASS بنفس التوقيتات.
"""
import argparse
import asyncio
import json
import os
import subprocess
import sys
import tempfile

import edge_tts

W, H = 1080, 1920  # فيديو طولي (ريلز/تيك توك/سناب)


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "json", path])
    return float(json.loads(out)["format"]["duration"])


def iw_over_ih(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "json", path])
    st = json.loads(out)["streams"][0]
    return st["width"] / st["height"]


def read_poem(path):
    verses = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|")]
            verses.append(parts)
    return verses


async def tts(text, out, voice, rate, pitch, proxy):
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=proxy)
    await comm.save(out)


def ass_time(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(verses, timings, path, font):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Verse,{font},104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,3,2,50,50,250,1
Style: Gold,{font},104,&H0037AFD4,&H0037AFD4,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,3,2,50,50,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for parts, (start, end) in zip(verses, timings):
        # الشطر الأول أبيض والثاني ذهبي (نفس لون تطريز البشت)
        if len(parts) >= 2:
            txt = parts[0] + r"\N{\c&H37AFD4&}" + parts[1]
        else:
            txt = parts[0]
        fade = r"{\fad(350,350)}"
        lines.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Verse,,0,0,0,,{fade}{txt}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--poem", default="poem.txt")
    ap.add_argument("--bg", required=True, help="صورة أو فيديو")
    ap.add_argument("--out", default="poem.mp4")
    ap.add_argument("--voice", default="ar-SA-HamedNeural")
    ap.add_argument("--rate", default="-12%", help="سرعة الإلقاء")
    ap.add_argument("--pitch", default="-4Hz")
    ap.add_argument("--gap", type=float, default=0.9, help="وقفة بين الأبيات (ثانية)")
    ap.add_argument("--intro", type=float, default=1.0, help="صمت قبل أول بيت")
    ap.add_argument("--font", default="Amiri")
    ap.add_argument("--proxy", default=os.environ.get("HTTPS_PROXY"))
    ap.add_argument("--audio-out", default=None, help="احفظ ملف الصوت لحاله (mp3)")
    a = ap.parse_args()

    verses = read_poem(a.poem)
    if not verses:
        sys.exit("القصيدة فاضية")

    tmp = tempfile.mkdtemp(prefix="poem_")
    # 1) صوت لكل بيت + مدته
    clips = []
    for i, parts in enumerate(verses):
        # فاصلة بين الشطرين = وقفة طبيعية في الإلقاء
        text = "، ".join(parts) + "."
        mp3 = os.path.join(tmp, f"v{i:02d}.mp3")
        asyncio.run(tts(text, mp3, a.voice, a.rate, a.pitch, a.proxy))
        wav = os.path.join(tmp, f"v{i:02d}.wav")
        run(["ffmpeg", "-y", "-i", mp3, "-ar", "48000", "-ac", "2", wav])
        clips.append((wav, duration(wav)))
        print(f"  بيت {i + 1}: {clips[-1][1]:.2f}s")

    # 2) نلصق الأبيات مع وقفات ونحسب التوقيت
    silence = os.path.join(tmp, "gap.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-t", str(a.gap), silence])
    intro = os.path.join(tmp, "intro.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-t", str(a.intro), intro])

    concat_list = os.path.join(tmp, "list.txt")
    timings, t = [], a.intro
    with open(concat_list, "w") as f:
        f.write(f"file '{intro}'\n")
        for i, (wav, d) in enumerate(clips):
            f.write(f"file '{wav}'\n")
            # البيت يبقى ظاهر خلال الوقفة اللي بعده
            timings.append((max(0, t - 0.15), t + d + a.gap * 0.8))
            t += d
            f.write(f"file '{silence}'\n")
            t += a.gap
    total = t + 0.6
    voice = os.path.join(tmp, "voice.wav")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
         "-c", "copy", voice])
    if a.audio_out:
        run(["ffmpeg", "-y", "-i", voice, "-b:a", "192k", a.audio_out])

    # 3) ملف الترجمة
    ass = os.path.join(tmp, "verses.ass")
    build_ass(verses, timings, ass, a.font)

    # 4) الفيديو
    is_image = a.bg.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    fps = 30
    frames = int(total * fps) + 1
    shade = ("drawbox=x=0:y=ih*0.70:w=iw:h=ih*0.30:color=black@0.40:t=fill")
    if is_image:
        # خلفية مغبّشة تملأ الإطار + الصورة بالنص مع تقريب بطيء (Ken Burns)
        # zoompan ياخذ الصورة مرة وحدة (بدون loop) ويطلّع منها كل الفريمات
        fw = int(H * iw_over_ih(a.bg) / 2) * 2
        vf = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=30:3,eq=brightness=-0.15[bg];"
            f"[1:v]scale={fw * 2}:{H * 2},zoompan=z='1+0.07*on/{frames}':"
            f"x='iw/2-(iw/zoom/2)':y='ih/4-(ih/zoom/4)':d={frames}:s={fw}x{H}:fps={fps}[fg];"
            f"[bg][fg]overlay=(W-w)/2:0:shortest=1,{shade},"
            f"ass='{ass}',format=yuv420p[v]"
        )
        inputs = ["-loop", "1", "-framerate", str(fps), "-i", a.bg, "-i", a.bg]
        audio_idx = 2
    else:
        vf = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"fps={fps},{shade},ass='{ass}',format=yuv420p[v]"
        )
        inputs = ["-stream_loop", "-1", "-i", a.bg]
        audio_idx = 1

    run(["ffmpeg", "-y", *inputs, "-i", voice,
         "-filter_complex", vf, "-map", "[v]", "-map", f"{audio_idx}:a",
         "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out])
    print(f"تم: {a.out}  ({total:.1f} ثانية)")


if __name__ == "__main__":
    main()
