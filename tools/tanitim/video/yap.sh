#!/bin/sh
# Tanıtım filmini üretir (1080×1350, 60 kare/sn, ~45 sn; KPS=30 ile 30): sh tools/tanitim/video/yap.sh [klavye-kaydı]
# Çıktı ve ara dosyalar $TMPDIR/dc-tanitim altında kalır; repoya video ya da ses eklenmez (.gitignore).
# Yalnız ses değiştiyse: SES=1 sh tools/tanitim/video/yap.sh [klavye-kaydı]  (görüntü yeniden çekilmez)
set -e
D="$(cd "$(dirname "$0")" && pwd)"; O="${TMPDIR:-/tmp}/dc-tanitim"; B="${TMPDIR:-/tmp}/dc-akis"; mkdir -p "$O" "$B"
[ -d "$B/node_modules/perfect-freehand" ] || (cd "$B" && npm i --silent --no-save esbuild@0.25 perfect-freehand@1.2)
NODE_PATH="$B/node_modules" "$B/node_modules/.bin/esbuild" "$D/video.js" --bundle --format=iife --charset=utf8 --outfile="$O/v.js" --log-level=error
python3 "$D/cek.py" "$O" an
K=""; [ -z "$1" ] || { K="$O/klavye.wav"; ffmpeg -y -loglevel error -i "$1" -ac 1 -ar 48000 "$K"; }
python3 "$D/ses.py" "$O" $K
if [ -z "$SES" ]; then
  N=$(python3 -c "import json;print(round(json.load(open('$O/anlar.json'))['Z']['SON']*${KPS:-60}))"); Y=$((N/2))
  python3 "$D/cek.py" "$O" bir 0 $Y & P=$!
  python3 "$D/cek.py" "$O" iki $Y $N; wait $P
fi
printf "file 'bir.mp4'\nfile 'iki.mp4'\n" > "$O/liste.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$O/liste.txt" -i "$O/efekt.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$O/dailycompiler-tanitim.mp4"
echo "$O/dailycompiler-tanitim.mp4"
