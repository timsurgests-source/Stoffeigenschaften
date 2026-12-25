#!/bin/bash
# Kopiert die fertig gebauten Dateien aus dem Arbeitsordner ($1, enthaelt fertig/ und ktx/) nach ../assets
set -e; Q=${1:?Arbeitsordner fehlt}; A="$(cd -P "$(dirname "$0")/.." && pwd)/assets"; mkdir -p "$A"/{gelaende,himmel,schicht,schild,scan,baum,labor,klang}
kop(){ cmp -s "$1" "$A/../../webgpu/assets/${2#$A/}" && { rm -f "$2"; return 0; }; cmp -s "$1" "$2" || { cp -L "$1" "$2"; echo "neu: ${2#$A/}"; }; }
for f in stadt.json orte.json stadt.netz.gz scan.netz.gz schatten.netz.gz baum.json baum.netz.gz figuren.json figuren.netz.gz figuren_gross.json figuren_gross.netz.gz tiere.json tiere.netz.gz labor.json labor.netz.gz karte.gz; do kop "$Q/fertig/$f" "$A/$f"; done
for f in "$Q"/fertig/gelaende/* "$Q"/fertig/himmel/* "$Q"/fertig/klang/*; do b=$(basename "$f"); [ -e "$f" ] && [ "$b" != abend2.webp ] || continue; kop "$f" "$A/$(basename "$(dirname "$f")")/$b"; done
for o in schicht schild scan baum labor; do for f in "$Q"/ktx/$o/*.ktx2; do case "$f" in */k03_*|*/k04_*) continue;; esac; kop "$f" "$A/$o/$(basename "$f")"; done; done
