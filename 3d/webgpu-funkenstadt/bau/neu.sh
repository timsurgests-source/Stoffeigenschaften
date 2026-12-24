#!/bin/bash
# Baut einen Teil neu, uebernimmt ihn ins Spiel und buendelt:  bau/neu.sh <Arbeitsordner> gelaende|stadt|baeume|labor|figuren|tiere|seite     (PY = Python des Arbeitsordners)
set -e; B=$(cd -P "$(dirname "$0")" && pwd); cd "${1:?Arbeitsordner fehlt}"; A=$PWD; PY=${PY:-python3}; cp "$B"/*.mjs .
stadt(){ $PY bau/stadt.py | tail -n 1; (node packen.mjs welt_roh/stadt fertig/stadt.netz & node packen.mjs welt_roh/scan fertig/scan.netz & (node schattennetz.mjs | tail -n 1; node packen.mjs welt_roh/schatten fertig/schatten.netz) & wait); $PY bau/karte.py | tail -n 1; $PY bau/blick.py; }
L1="buerg lena berta kommissar ferda volta flora rita"; L2="eddi inert paula jo bodo_hafen tr_f1 tr_f2 tr_f3"; S="funki gluehli kuehli blaeschi rostel zuendel akkuli karamello fenix energeon"
G="funkaro glueharon kuehlaron blaeschaton rostodon zuendaron akkuron karamelion feuerfenix energeonis"; M="$B/../../models"; mit(){ for f in $1; do echo $f:$2; done; }
case "$2" in
 gelaende) $PY bau/gelaende.py | tail -n 1; node gelaende_netz.mjs; $PY bau/gelaende_webp.py; stadt;;
 baeume) $PY bau/baeume.py; $PY bau/karte.py | tail -n 1;;
 stadt) stadt;;
 labor) $PY bau/labor.py; node packen.mjs labor_roh/labor fertig/labor.netz;;
 figuren) (node figuren.mjs $M forscher:26000:3600 & node figuren.mjs $M $(mit "$L1" 9000:2000) & node figuren.mjs $M $(mit "$L2" 9000:2000) & node figuren.mjs $M $(mit "$S" 7500:1600) $(mit "$G" 9000:2000) & wait)
  ($PY bau/figuren.py forscher $L1 $L2 $S & $PY bau/figuren.py ziel=figuren_gross $G & wait); for f in figuren figuren_gross; do node packen.mjs welt_roh/$f fertig/$f.netz; done;;
 tiere) $PY bau/tiere.py; node figuren.mjs tier_roh moewe:1700:420 taube:1500:360 erpel:1300:300 ente:1300:300 katze_sitzt:1900:420 katze_schlaeft:1500:340 hase:1500:360 fisch:700:200; $PY bau/figuren.py ziel=tiere moewe taube erpel ente katze_sitzt katze_schlaeft hase fisch; node packen.mjs welt_roh/tiere fertig/tiere.netz;;
 seite) ;;
 *) echo "gelaende, stadt, baeume, labor, figuren, tiere oder seite?"; exit 1;;
esac
"$B/uebernehmen.sh" "$A"; NODE_ORT="$A" node "$B/buendeln.mjs"
