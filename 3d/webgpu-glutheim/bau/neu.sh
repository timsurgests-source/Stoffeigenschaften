#!/bin/bash
# Baut einen Teil neu, uebernimmt ihn ins Spiel und buendelt:  bau/neu.sh <Arbeitsordner> gelaende|stadt|baum|labor|figuren|tiere|seite     (PY = Python des Arbeitsordners)
set -e; B=$(cd -P "$(dirname "$0")" && pwd); cd "${1:?Arbeitsordner fehlt}"; A=$PWD; PY=${PY:-python3}; cp "$B"/*.mjs .
stadt(){ $PY bau/stadt.py | tail -n 1; (node packen.mjs welt_roh/stadt fertig/stadt.netz & node packen.mjs welt_roh/scan fertig/scan.netz & (node schattennetz.mjs | tail -n 1; node packen.mjs welt_roh/schatten fertig/schatten.netz) & wait); $PY bau/karte.py | tail -n 1; }
L="hanne finn kira lotte jorge ole mia sami bodo_hafen"; M="$B/../../models"
case "$2" in
 gelaende) $PY bau/gelaende.py | tail -n 1; (node gelaende_netz.mjs & $PY bau/bach.py | tail -n 1 & $PY bau/gelaende_webp.py & wait); stadt;;
 stadt) stadt;;
 baum) $PY bau/baeume.py | tail -n 1; node packen.mjs welt_roh/baum fertig/baum.netz; $PY bau/karte.py | tail -n 1;;   # nach stadt; danach stadt noch einmal, damit Baumschatten im Boden landen
 labor) $PY bau/labor.py; node packen.mjs labor_roh/labor fertig/labor.netz;;
 figuren) (node figuren.mjs $M forscher:26000:3600 & node figuren.mjs $M $(for f in $L; do echo $f:9500:2300; done) & node figuren.mjs $M salzling:6500:1500 destillo:8000:1800 sandkrab:8000:2000 tropfi:8000:1700 ferrox:8000:1800 & node figuren.mjs $M salzkristor:8500:1900 destillaris:9500:2100 duenkrab:10500:2300 ferrodon:9000:2000 & wait)
  $PY bau/figuren.py forscher $L salzling destillo sandkrab tropfi ferrox; $PY bau/figuren.py ziel=figuren_gross salzkristor destillaris duenkrab ferrodon; for f in figuren figuren_gross; do node packen.mjs welt_roh/$f fertig/$f.netz; done;;
 tiere) $PY bau/tiere.py; node figuren.mjs tier_roh moewe:1700:420 taube:1500:360 erpel:1300:300 ente:1300:300 katze_sitzt:1900:420 katze_schlaeft:1500:340 hase:1500:360 fisch:700:200; $PY bau/figuren.py ziel=tiere moewe taube erpel ente katze_sitzt katze_schlaeft hase fisch; node packen.mjs welt_roh/tiere fertig/tiere.netz;;
 seite) ;;
 *) echo "gelaende, stadt, baum, labor, figuren, tiere oder seite?"; exit 1;;
esac
"$B/uebernehmen.sh" "$A"; NODE_ORT="$A" node "$B/buendeln.mjs"
