# قصيدة بصوت سعودي على فيديو

```bash
pip install edge-tts
sudo apt install ffmpeg fonts-hosny-amiri
python3 make_poem_video.py --poem poem.txt --bg photo.jpg --out poem.mp4 --audio-out poem_voice.mp3
```

- `poem.txt`: بيت في كل سطر، والشطرين بينهم ` | `
- `--bg`: صورة (تتحرك بتقريب بطيء) أو فيديو
- `--voice`: الافتراضي `ar-SA-HamedNeural`، وفيه `ar-SA-ZariyahNeural` للصوت النسائي
- `--rate` / `--pitch` / `--gap`: سرعة الإلقاء ونبرة الصوت والوقفة بين الأبيات

كل بيت يتسجّل بملف صوت لحاله، فنعرف مدته بالضبط، وعشان كذا الكتابة تطلع مع الصوت.

## فيلم قصيدة عبدالله بن سلمة الغامدي (`film/`)

19 بيت، ولكل بيت مشهد متحرك مصيّر بـ Blender (Cycles) ومركّب بـ OpenCV، مع إلقاء وعود ومؤثرات مولّدة بالكود.

```bash
pip install bpy opencv-python-headless scikit-image scipy soundfile edge-tts pillow
cd film && mkdir -p tts spr plate hero prop seg aud
# خطوط Amiri وAref Ruqaa بأسماء ab.ttf (عريض) و ar.ttf (عادي) و rq.ttf
python3 tts.py && python3 audio.py                  # الإلقاء ثم المزج والتوقيت
python3 plates.py dunes dawn spur harra camp night war road rawda drought ridge
python3 gnd.py desert rawda && python3 hero.py && python3 sprites.py 0 1
python3 scenes.py still v9:0.4                       # معاينة لقطة
python3 run.py $(seq 0 20)                           # تصيير المقاطع
for i in $(seq -w 0 20); do echo "file seg/$i.mp4"; done > list.txt
ffmpeg -f concat -i list.txt -i aud/mix.wav -c:v libx264 -crf 19 -c:a aac -b:a 256k film.mp4
```
