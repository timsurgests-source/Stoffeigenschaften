// Eine Begegnung ansehen (Stoffmon ansprechen, „fangen“ waehlen, Bild der Kamera daneben):
//   node bau/pruefung/stueck.js 1100 700 6 "bild|3|const ART='kupfi';$(cat bau/pruefung/begegnung.js)"
const K=A.B,ev=s=>K.ev(s);ev('KART5.forEach(x=>S.c5.kart[x.id]=1);save();0');const d=stell(ART);window.H=spiel.tu(d);H.catch(e=>console.log('FEHLER',e.stack));
await warteAuf(()=>O.offen(),9000,'Ansprechen');await pause(300);vor(.4);[...O.rede.querySelectorAll('.wahl button:not(:disabled)')][0].click();await warteAuf(()=>K.fenster()==='enc',12000,'Begegnung');vor(2.2);
