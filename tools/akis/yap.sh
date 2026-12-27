#!/bin/sh
# Hakkında akışının betiğini üretir: tools/akis/*.js -> assets/akis.js. Yalnızca bu klasör değişince çalıştırılır.
# Bağımlılıklar geçici klasöre kurulur, repoya girmez.
set -e
D="$(cd "$(dirname "$0")" && pwd)"; T="${TMPDIR:-/tmp}/dc-akis"; mkdir -p "$T"
cp "$D"/motor.js "$D"/kartlar.js "$D"/film.js "$D"/yumak.js "$D"/goz.js "$D"/kurabiye.js "$D"/daktilo.js "$D"/akis.js "$T"/
cd "$T"; [ -d node_modules/perfect-freehand ] || npm i --silent --no-save esbuild@0.25 perfect-freehand@1.2
node_modules/.bin/esbuild akis.js --bundle --minify --charset=utf8 --format=iife --target=es2020 --log-level=error \
  --banner:js="/* Kaynak: tools/akis (yap.sh ile üretilir). İçerir: perfect-freehand, MIT, (c) 2021 Stephen Ruiz Ltd */" --outfile="$D/../../assets/akis.js"
