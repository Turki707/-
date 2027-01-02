#!/usr/bin/env bash
# دمج المقاطع مع الصوت وضبط الجهارة على -14 LUFS
set -e; cd "$(dirname "$0")"; mkdir -p ../output
M=$(ffmpeg -hide_banner -i build/mix.wav -af loudnorm=I=-14:TP=-1.2:LRA=14:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
v(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -f concat -safe 0 -i build/segs.txt -i build/mix.wav -c:v copy -af "loudnorm=I=-14:TP=-1.2:LRA=14:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" -c:a aac -b:a 320k -movflags +faststart -metadata title="السعودية.. وطن لا ينكسر" ../output/saudi_watan_la_yankasir.mp4
