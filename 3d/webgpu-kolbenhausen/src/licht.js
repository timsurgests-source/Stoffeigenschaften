// Tageszeiten: Sonnenstand (Welt: x Osten, z Sueden), Lichtfarben, Nebel (dunst = flache Schicht ueber See und Meer), Belichtung, Farbstimmung. az wie SONNE_AZ in bau/plan.py
export const ZEITEN={
 morgen:{name:'Frühlingsmorgen',az:40,hoehe:22,sonne:[11.4,9.0,6.1],himmel:.66,hub:.22,umgebung:.98,belichtung:.55,
  nebel:{dichte:.00060,hoehe:60,farbe:[.56,.62,.74],sonne:[.80,.58,.34],dunst:.008,dunstHoehe:3},strahlen:.5,nass:.46,lampen:0,fenster:.18,see:[.010,.052,.060],scheibe:.8,
  grad:{kontrast:1.09,satt:1.16,warm:[1.02,1.0,.975],schatten:[.975,1.0,1.03]}},
 mittag:{name:'Heller Mittag',az:80,hoehe:50,sonne:[9.9,9.1,7.8],himmel:1.4,umgebung:2.15,belichtung:.60,
  nebel:{dichte:.00062,hoehe:70,farbe:[.52,.61,.74],sonne:[.9,.85,.72],dunst:.003,dunstHoehe:3},strahlen:.3,nass:.16,lampen:0,fenster:0,see:[.008,.058,.070],scheibe:1,
  grad:{kontrast:1.07,satt:1.20,warm:[1.015,1.0,.985],schatten:[.99,1.0,1.02]}},
 abend:{name:'Goldener Abend',az:158,hoehe:11,sonne:[10.2,5.9,2.7],himmel:1,umgebung:1.95,belichtung:.47,
  nebel:{dichte:.0011,hoehe:42,farbe:[1.02,.79,.66],sonne:[1.7,.82,.30],dunst:.008,dunstHoehe:3},strahlen:1,nass:.40,lampen:.60,fenster:.8,see:[.011,.034,.040],scheibe:0,
  grad:{kontrast:1.12,satt:1.12,warm:[1.03,1.0,.955],schatten:[.96,.995,1.05]}},
 nacht:{name:'Sternennacht',az:128,hoehe:27,sonne:[.34,.44,.62],himmel:.13,umgebung:.17,belichtung:2.1,lava:2.6,
  nebel:{dichte:.0012,hoehe:40,farbe:[.045,.060,.085],sonne:[.10,.13,.18],dunst:.008,dunstHoehe:3},strahlen:.8,nass:.45,lampen:.86,fenster:1.3,see:[.003,.009,.014],scheibe:0,
  grad:{kontrast:1.06,satt:1.05,warm:[1.0,1.0,1.0],schatten:[.96,.99,1.05]}},
};
export const REIHE=['morgen','mittag','abend','nacht'];
