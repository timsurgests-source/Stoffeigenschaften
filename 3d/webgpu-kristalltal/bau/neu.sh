#!/bin/bash
# Baut einen Teil neu, uebernimmt ihn ins Spiel und buendelt:  bau/neu.sh <Arbeitsordner> gelaende|stadt|baum|laub|labor|figuren|tiere|seite     (PY = Python des Arbeitsordners)
set -eo pipefail; B=$(cd -P "$(dirname "$0")" && pwd); cd "${1:?Arbeitsordner fehlt}"; A=$PWD; PY=${PY:-python3}; cp "$B"/*.mjs .
stadt(){ $PY bau/stadt.py | tail -n 1; (node packen.mjs welt_roh/stadt fertig/stadt.netz .045,.15 & node packen.mjs welt_roh/scan fertig/scan.netz .06,.15 & (node schattennetz.mjs | tail -n 1; node packen.mjs welt_roh/schatten fertig/schatten.netz .18) & wait); $PY bau/karte.py | tail -n 1; }
L="halina kris ina gitta konrad sola mina bernd salvatore lotta jonas bodo_hafen tr_i1 tr_i2 tr_i3 lea ida emma"; K="wuerfli solix streuli katio anio gitti leiti halitor"; G="wuerfelix solimar streumax kationix anionix gittaron leitron halitron"; M="$B/../../models"
zahl(){ local z=$1; shift; for f in $@; do echo $f:$z; done; }
gelaende(){ $PY bau/gelaende.py | tail -n 1; (node gelaende_netz.mjs & $PY bau/gelaende_webp.py & wait); }
baum(){ $PY bau/baeume.py | tail -n 1; node packen.mjs welt_roh/baum fertig/baum.netz; $PY bau/karte.py | tail -n 1; }
# Frischer Arbeitsordner: Vorlagen werden einmal geladen und vereinfacht, und die Stadt entsteht zweimal, weil sie die Schatten der Baeume braucht (die Baeume wiederum die Stadt)
modelle(){ [ -e scan_roh/fass3.json ] || { python3 -I bau/hole.py scans; node scans.mjs; }; }
moebel(){ [ -e roh_labor/12_m.png ] || { python3 -I bau/hole.py labor; LISTE=bau/labor_scans.json node scans.mjs; $PY bau/labor_tex.py; }; }
laub(){ mkdir -p alt roh_tex ktx/baum; for t in a n; do [ -e alt/zweig_$t.png ] || node bau/pruefung/ktx_lesen.mjs "$B/../../webgpu-glutheim/assets/baum/zweig_$t.ktx2=alt/zweig_$t.png"; done   # Fichte, Farn und Strauch: Bilder aus Glutheim
 [ -e roh_tex/23_n.png ] || { python3 -I bau/hole.py 1k sakura_bark; NUR=rinde $PY bau/schichten.py; }; $PY bau/zweige.py kristalltal; $PY bau/baeume.py bilder; (for i in 0 1 2; do node ktx.mjs auftrag_baum.json $i/3 & done; wait); }
stadt_ganz(){ stadt; [ -e welt_roh/baumschatten.npy ] || { baum; stadt; }; }
case "$2" in
 gelaende) modelle; gelaende; stadt_ganz;;
 stadt) modelle; [ -e welt_roh/h.npy ] || gelaende; stadt_ganz;;
 baum) modelle; [ -e welt_roh/platz.npy ] || { gelaende; stadt; }; baum;;   # danach stadt noch einmal, damit die Baumschatten im Boden landen
 laub) laub; baum;;                                                             # Bilder der Zweige, Rinde und fernen Baeume (2 Minuten), danach die Baeume
 labor) moebel; $PY bau/labor.py; node packen.mjs labor_roh/labor fertig/labor.netz;;
 figuren) (node figuren.mjs $M forscher:26000:3600 & node figuren.mjs $M $(zahl 9500:2300 $L) & node figuren.mjs $M $(zahl 8000:1700 $K) & node figuren.mjs $M $(zahl 9500:2100 $G) & wait) | tail -n 3
  $PY bau/figuren.py forscher $L $K; $PY bau/figuren.py ziel=figuren_gross $G; for f in figuren figuren_gross; do node packen.mjs welt_roh/$f fertig/$f.netz; done;;
 tiere) $PY bau/tiere.py; node figuren.mjs tier_roh gaemse:4900:900 kuh:6400:1100 kuh_grau:6400:1100 dohle:1700:420 schneehase:1500:360 erpel:1300:300 ente:1300:300 katze_schlaeft:1500:340; $PY bau/figuren.py ziel=tiere dohle gaemse kuh kuh_grau schneehase erpel ente katze_schlaeft; node packen.mjs welt_roh/tiere fertig/tiere.netz;;
 seite) ;;
 *) echo "gelaende, stadt, baum, laub, labor, figuren, tiere oder seite?"; exit 1;;
esac
"$B/uebernehmen.sh" "$A"; NODE_ORT="$A" node "$B/buendeln.mjs"
