id=$1; U="film-asset-fetcher/1.0"; f=build/web/dv_$id
[ -s $f ] || curl -s -L -m 40 -A $U -o $f https://www.dvidshub.net/video/$id
t=$(grep -oP '<title>\K[^<]+' $f|head -1); l=$(grep -A2 'Length:' $f|grep -oE '[0-9:]{8}'|head -1); pd=$(grep -c 'class="public-domain"' $f); by=$(grep -oP 'Video by \K.{0,120}' $f|sed 's/<[^>]*>//g'|head -1)
m=$(grep -oE 'https://[^"]+\.mp4' $f|head -1); curl -s -L -m 30 -A $U -o build/web/$id.m3u8 https://www.dvidshub.net/video/$id.m3u8
echo "$id | $l | PD=$pd | $t | $by | $(basename "$m") | $(grep -oE 'RESOLUTION=[0-9x]+' build/web/$id.m3u8|sort -t= -k2 -n|tail -1) $(grep -m1 -oE 'https?://[^/]+' build/web/$id.m3u8)"
