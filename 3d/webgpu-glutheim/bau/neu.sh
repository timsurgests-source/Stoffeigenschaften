#!/bin/bash
# Baut einen Teil neu, uebernimmt ihn ins Spiel und buendelt:  bau/neu.sh <Arbeitsordner> gelaende|stadt|baum|labor|figuren|tiere|seite     (PY = Python des Arbeitsordners)
set -eo pipefail; B=$(cd -P "$(dirname "$0")" && pwd); cd "${1:?Arbeitsordner fehlt}"; A=$PWD; PY=${PY:-python3}; cp "$B"/*.mjs .
stadt(){ $PY bau/stadt.py | tail -n 1; (node packen.mjs welt_roh/stadt fertig/stadt.netz & node packen.mjs welt_roh/scan fertig/scan.netz & (node schattennetz.mjs | tail -n 1; node packen.mjs welt_roh/schatten fertig/schatten.netz) & wait); $PY bau/karte.py | tail -n 1; }
L="feo oskar lu elementa gustav dalia wanda fred phlogo tim mia_glutheim bodo_hafen tr_g1 tr_g2 tr_g3"; K="glimmi oxi knalli kalki lufti brandi kugeli oxygenia"; G="glimmaron oxidon knallaron kalkaron luftikon brandor kugelion oxygenix"; M="$B/../../models"
zahl(){ local z=$1; shift; for f in $@; do echo $f:$z; done; }
gelaende(){ $PY bau/gelaende.py | tail -n 1; (node gelaende_netz.mjs & $PY bau/bach.py | tail -n 1 & $PY bau/gelaende_webp.py & wait); }
baum(){ $PY bau/baeume.py | tail -n 1; node packen.mjs welt_roh/baum fertig/baum.netz; $PY bau/karte.py | tail -n 1; }
# Frischer Arbeitsordner: Vorlagen werden einmal geladen und vereinfacht, und die Stadt entsteht zweimal, weil sie die Schatten der Baeume braucht (die Baeume wiederum die Stadt)
modelle(){ [ -e scan_roh/ofen.json ] || { python3 -I bau/hole.py scans; node scans.mjs; }; }
moebel(){ [ -e roh_labor/12_m.png ] || { python3 -I bau/hole.py labor; LISTE=bau/labor_scans.json node scans.mjs; $PY bau/labor_tex.py; }; }
stadt_ganz(){ stadt; [ -e welt_roh/baumschatten.npy ] || { baum; stadt; }; }
case "$2" in
 gelaende) modelle; gelaende; stadt_ganz;;
 stadt) modelle; [ -e welt_roh/h.npy ] || gelaende; stadt_ganz;;
 baum) modelle; [ -e welt_roh/platz.npy ] || { gelaende; stadt; }; baum;;   # danach stadt noch einmal, damit die Baumschatten im Boden landen
 labor) moebel; $PY bau/labor.py; node packen.mjs labor_roh/labor fertig/labor.netz;;
 figuren) (node figuren.mjs $M forscher:26000:3600 & node figuren.mjs $M $(zahl 9500:2300 $L) & node figuren.mjs $M $(zahl 8000:1700 $K) & node figuren.mjs $M $(zahl 9500:2100 $G) & wait) | tail -n 3
  $PY bau/figuren.py forscher $L $K; $PY bau/figuren.py ziel=figuren_gross $G; for f in figuren figuren_gross; do node packen.mjs welt_roh/$f fertig/$f.netz; done;;
 tiere) $PY bau/tiere.py; node figuren.mjs tier_roh dohle:1700:420 hund:5200:900 salamander:1800:360 katze_schlaeft:1500:340 hase:1500:360; $PY bau/figuren.py ziel=tiere dohle hund salamander katze_schlaeft hase; node packen.mjs welt_roh/tiere fertig/tiere.netz;;
 seite) ;;
 *) echo "gelaende, stadt, baum, labor, figuren, tiere oder seite?"; exit 1;;
esac
"$B/uebernehmen.sh" "$A"; NODE_ORT="$A" node "$B/buendeln.mjs"
