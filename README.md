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
