#!/bin/bash
# Baut einen Teil neu, uebernimmt ihn ins Spiel und buendelt:  bau/neu.sh <Arbeitsordner> gelaende|stadt|baeume|labor|figuren|tiere|seite     (PY = Python des Arbeitsordners)
set -eo pipefail; B=$(cd -P "$(dirname "$0")" && pwd); cd "${1:?Arbeitsordner fehlt}"; A=$PWD; PY=${PY:-python3}; cp "$B"/*.mjs .
schild(){ [ -e auftrag_schild.json ] || $PY bau/plakate.py; for i in 0 1 2; do node ktx.mjs auftrag_schild.json $i/3 & done; wait; }
stadt(){ $PY bau/stadt.py | tail -n 1; schild; (node packen.mjs welt_roh/stadt fertig/stadt.netz .04 .004 & (node schattennetz.mjs | tail -n 1; node packen.mjs welt_roh/schatten fertig/schatten.netz) & wait); $PY bau/karte.py | tail -n 1; $PY bau/blick.py; }
boden(){ $PY bau/gelaende.py | tail -n 1; node gelaende_netz.mjs; $PY bau/gelaende_webp.py; }
baum(){ $PY bau/baeume.py; node packen.mjs welt_roh/baum fertig/baum.netz; }
# Frischer Arbeitsordner: was ein Schritt braucht und noch fehlt, entsteht vorher einmal (die Stadt braucht den Boden und die Schatten der Baeume)
vorher(){ [ -e welt_roh/h.npy ] || boden; [ -e welt_roh/baumschatten.npy ] || baum; }
moebel(){ [ -e scan_roh/l_uhr.json -a -e roh_labor/01_m.png ] || { python3 -I bau/hole.py labor; node scans.mjs; $PY bau/labor_tex.py; }; }
L1="dima kaya ordo lumi ruth niels greta"; L2="wirrwarr nils emma bodo_hafen tr_n1 tr_n2 tr_n3"; S="natri kali bromi chlori neoni argoni heli periodix"
G="natriax kalidor bromion chlorax neonix argonaut helion periodor"; M="$B/../../models"; mit(){ for f in $1; do echo $f:$2; done; }
case "$2" in
 gelaende) boden; vorher; stadt;;
 baeume) vorher; baum; [ -e welt_roh/stadt.json ] || stadt; $PY bau/karte.py | tail -n 1;;
 stadt) vorher; stadt;;
 labor) moebel; $PY bau/labor.py; node packen.mjs labor_roh/labor fertig/labor.netz;;
 figuren) (node figuren.mjs $M forscher:26000:3600 & node figuren.mjs $M $(mit "$L1" 9000:2000) & node figuren.mjs $M $(mit "$L2" 9000:2000) & node figuren.mjs $M $(mit "$S" 7500:1600) $(mit "$G" 9000:2000) & wait)
  ($PY bau/figuren.py forscher $L1 $L2 $S & $PY bau/figuren.py ziel=figuren_gross $G & wait); for f in figuren figuren_gross; do node packen.mjs welt_roh/$f fertig/$f.netz; done;;
 tiere) $PY bau/tiere.py; node figuren.mjs tier_roh igel:4200:600 taube:1500:360 katze_sitzt:1900:420 katze_rot:1900:420 katze_schlaeft:1500:340 fuchs:3200:600; $PY bau/figuren.py ziel=tiere igel taube katze_sitzt katze_rot katze_schlaeft fuchs; node packen.mjs welt_roh/tiere fertig/tiere.netz;;
 seite) ;;
 *) echo "gelaende, stadt, baeume, labor, figuren, tiere oder seite?"; exit 1;;
esac
"$B/uebernehmen.sh" "$A"; NODE_ORT="$A" node "$B/buendeln.mjs"
