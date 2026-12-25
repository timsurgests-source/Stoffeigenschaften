#!/bin/bash
# Richtet den Arbeitsordner ein (einmal je Chat, wenige Minuten, etwa 2 GB; ausserhalb des Projekts):   bau/einrichten.sh <Arbeitsordner>
# Danach immer im Arbeitsordner arbeiten:   cd <Arbeitsordner>; ./bl/bin/python bau/hole.py ...; PY=./bl/bin/python bau/neu.sh "$PWD" seite
set -e; B=$(cd -P "$(dirname "$0")" && pwd); W=$(dirname "$B"); mkdir -p "${1:?Arbeitsordner fehlt}"; cd "$1"; mkdir -p ph welt_roh fertig ktx; ln -sfn "$B" bau; ln -sfn "$W/src" src
py(){ [ -e bl/fertig ] && return; uv venv -q --clear -p 3.13 bl; uv pip install -q -p bl/bin/python bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 opencv-python-headless==5.1.0.95 shapely==2.2.0 mapbox_earcut==2.1.0 embreex==4.4.0.post1 pillow==13.0.0 scikit-image==0.26.0; touch bl/fertig; }
js(){ [ -d node_modules/three ] && return; echo '{"private":true}' > package.json; npm i --silent --no-audit --no-fund three@0.188.0 @gltf-transform/core@4.5.1 @gltf-transform/extensions@4.5.1 @gltf-transform/functions@4.5.1 meshoptimizer@1.3.0 esbuild@0.28.2 ktx2-encoder@0.6.0 sharp@0.35.6 qrcode-generator@2.0.4; }
py & P=$!; js & J=$!; wait $P; wait $J; cp "$B"/*.mjs .
# Startfuellung: die fertigen Dateien aus dem Projekt, damit jeder Bauschritt fuer sich allein laeuft (erst Salzhafen, dann die eigenen der Stadt)
saat(){ for f in "$1"/*; do case "$(basename "$f")" in schicht|baum|labor) cp -rL "$f" ktx/;; klang|scan|scan.netz.gz|'*') ;; *) cp -rL "$f" fertig/;; esac; done; }
[ -e fertig/stadt.json ] || { saat "$W/../webgpu/assets"; [ "$W" -ef "$W/../webgpu" ] || saat "$W/assets"; }
./bl/bin/python -c "import bpy,numpy,scipy,cv2,shapely,mapbox_earcut,embreex,skimage;print('Blender',bpy.app.version_string)"; node -e "console.log('three.js',require('./node_modules/three/package.json').version)"; echo "Arbeitsordner bereit: $PWD"
