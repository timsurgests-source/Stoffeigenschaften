// Tageszeiten: Sonnenstand (Welt: x Osten, z Sueden), Lichtfarben, Nebel (dunst = Talnebel, lichtet sich mit den Kapiteln), Belichtung, Farbstimmung
export const ZEITEN={
 morgen:{name:'Nebelmorgen',az:19,hoehe:10.5,sonne:[11.6,7.2,3.6],himmel:1.0,hub:.50,umgebung:2.15,belichtung:.52,
  nebel:{dichte:.0016,hoehe:30,farbe:[.86,.80,.80],sonne:[.82,.50,.23],dunst:.034,dunstHoehe:13},strahlen:.5,nass:.72,lampen:.60,fenster:.75,see:[.014,.030,.032],scheibe:.6,
  grad:{kontrast:1.12,satt:1.06,warm:[1.025,1.0,.965],schatten:[.965,.995,1.045]}},
 mittag:{name:'Goldener Herbsttag',az:74,hoehe:33,sonne:[10.2,8.7,6.5],himmel:1.25,umgebung:2.0,belichtung:.60,
  nebel:{dichte:.0011,hoehe:44,farbe:[.60,.62,.68],sonne:[1.0,.82,.58],dunst:.0125,dunstHoehe:16},strahlen:.4,nass:.30,lampen:0,fenster:0,see:[.012,.040,.044],scheibe:1,
  grad:{kontrast:1.08,satt:1.10,warm:[1.02,1.0,.975],schatten:[.985,1.0,1.025]}},
 abend:{name:'Abendglut',az:160,hoehe:9.5,sonne:[10.4,5.2,2.1],himmel:.95,umgebung:1.85,belichtung:.49,
  nebel:{dichte:.0016,hoehe:28,farbe:[1.02,.74,.60],sonne:[1.75,.78,.26],dunst:.017,dunstHoehe:12},strahlen:1,nass:.55,lampen:.70,fenster:.9,see:[.012,.028,.034],scheibe:0,
  grad:{kontrast:1.12,satt:1.08,warm:[1.03,1.0,.955],schatten:[.96,.995,1.05]}},
 nacht:{name:'Mondnacht',az:128,hoehe:27,sonne:[.34,.44,.62],himmel:.13,umgebung:.17,belichtung:2.1,
  nebel:{dichte:.0022,hoehe:24,farbe:[.045,.060,.085],sonne:[.10,.13,.18],dunst:.022,dunstHoehe:11},strahlen:.8,nass:.70,lampen:.86,fenster:1.3,see:[.003,.008,.013],scheibe:0,
  grad:{kontrast:1.06,satt:1.02,warm:[1.0,1.0,1.0],schatten:[.96,.99,1.05]}},
};
export const REIHE=['morgen','mittag','abend','nacht'];
