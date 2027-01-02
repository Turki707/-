#!/usr/bin/env bash
# تنزيل المقاطع المستخدمة من DVIDS (ملكية عامة)
set -e; cd "$(dirname "$0")"; mkdir -p build/web ../assets/video/dvids
for id in 834405 857623 868470 868471 914070 685141 690264; do
  bash dvids_info.sh $id
  if grep -q 'RESOLUTION=1920x1080' build/web/$id.m3u8; then [ -s ../assets/video/dvids/$id.mp4 ] || python3 hls.py $id; else bash dl_dvids.sh $id; fi
done
