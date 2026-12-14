#!/usr/bin/env bash
# Rebuild everything from the repo: audio, frames, edit.mp4 / final.mp4 / framed.mp4.
# usage: tools/build.sh [BUILD_DIR] ; needs node (+ playwright with chromium), python3 + opencv + numpy, ffmpeg
set -euo pipefail
M=$(cd "$(dirname "$0")/.." && pwd); B=${1:-$M/build}; PORT=${PORT:-8812}
mkdir -p "$B" && cd "$B"
[ -d node_modules/three ] || { npm init -y >/dev/null; npm i --silent gsap@3 three@0.170.0; }
cp node_modules/gsap/dist/gsap.min.js .
ln -sfn "$M/assets/fonts" fonts; ln -sfn "$M/assets/footage" foot
ln -sf "$M/src/edit.html" edit.html; ln -sf "$M/src/framed.html" framed.html
# sound: synth, then two-pass loudnorm to -14 LUFS / -1.5 dBTP
python3 "$M/tools/audio.py" raw.wav
J=$(ffmpeg -hide_banner -i raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
get(){ python3 -c "import json,sys;print(json.loads(sys.argv[1])['$1'])" "$J"; }
ffmpeg -y -loglevel error -i raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true" -ar 48000 -ac 2 -c:a pcm_s16le mix.wav
python3 "$M/tools/framedata.py" "$M/assets/corners.json" mix.wav framedata.json
python3 -m http.server "$PORT" >/dev/null 2>&1 & SRV=$!; trap 'kill $SRV' EXIT; sleep 1
node "$M/tools/render.js" "http://localhost:$PORT/edit.html" frames 0 242
node "$M/tools/render.js" "http://localhost:$PORT/framed.html" fframes 0 242
enc(){ ffmpeg -y -loglevel error -framerate 30 -i "$1/%03d.png" -i mix.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "$2"; }
enc frames "$M/edit.mp4"; cp "$M/edit.mp4" "$M/final.mp4"; enc fframes "$M/framed.mp4"
python3 "$M/tools/jitter.py" frames fframes "$M/qc/jitter.txt"
python3 "$M/tools/qc_colour.py" frames > "$M/qc/colour.txt"
node "$M/tools/qc_overlap.js" "http://localhost:$PORT/edit.html" | tail -1 > "$M/qc/overlap.txt"
node "$M/tools/qc_words.js" "http://localhost:$PORT/edit.html" "$M/assets/lines.txt" "#stage" > "$M/qc/words_edit.txt"
echo done
