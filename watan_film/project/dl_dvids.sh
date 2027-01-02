id=$1; V=../assets/video/dvids; U="film-asset-fetcher/1.0"; [ -s $V/$id.mp4 ] && exit
if false; then
 u=$(grep -A1 'RESOLUTION=1920x1080' build/web/$id.m3u8 | grep -v '^#' | head -1)
 ffmpeg -v error -y -user_agent "$U" -i "$u" -c copy $V/$id.mp4
else u=$(grep -oE 'https://[^"]+\.mp4' build/web/dv_$id|head -1); curl -sfL -A "$U" -o $V/$id.mp4 "$u"; fi
echo "$id $? $(ffprobe -v error -select_streams v -show_entries stream=width,height,avg_frame_rate,bit_rate,duration -of csv=p=0 $V/$id.mp4)"
