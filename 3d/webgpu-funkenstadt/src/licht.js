// Tageszeiten: Sonnenstand (Welt: x Osten, z Sueden), Lichtfarben, Nebel, Belichtung, Farbstimmung
export const ZEITEN={
 abend:{name:'Blaue Stunde',az:187,hoehe:11,sonne:[.80,.45,.40],himmel:.125,himmelTon:[.81,.93,1.19],umgebung:.21,belichtung:1.05,
  nebel:{dichte:.0019,hoehe:26,farbe:[.058,.057,.088],sonne:[.10,.04,.025]},strahlen:.6,nass:.52,lampen:.52,strom:.56,fenster:1,see:[.004,.009,.013],scheibe:0,
  grad:{kontrast:1.10,satt:1.12,warm:[1.03,1.0,.97],schatten:[.95,.985,1.07]}},
 abendrot:{name:'Sonnenuntergang',az:190,hoehe:5,sonne:[7.5,2.9,1.0],himmel:.42,himmelTon:[1.09,.78,.64],hub:.45,umgebung:1.05,belichtung:.60,
  nebel:{dichte:.0022,hoehe:24,farbe:[.75,.40,.32],sonne:[.85,.27,.07]},strahlen:.7,nass:.6,lampen:.62,strom:.60,fenster:.9,see:[.012,.022,.030],scheibe:0,
  grad:{kontrast:1.08,satt:1.12,warm:[1.03,.99,.97],schatten:[1.0,.985,1.04]}},
 mittag:{name:'Tag',az:128,hoehe:44,sonne:[9.6,9.0,8.0],himmel:1.4,umgebung:2.1,belichtung:.64,
  nebel:{dichte:.0011,hoehe:40,farbe:[.52,.60,.72],sonne:[.9,.85,.75]},strahlen:.35,nass:.25,lampen:0,strom:0,fenster:0,see:[.010,.045,.048],scheibe:1,
  grad:{kontrast:1.07,satt:1.2,warm:[1.015,1.0,.985],schatten:[.99,1.0,1.02]}},
 nacht:{name:'Sternennacht',az:150,hoehe:34,sonne:[.34,.44,.62],himmel:.13,umgebung:.17,belichtung:2.1,
  nebel:{dichte:.0022,hoehe:22,farbe:[.045,.060,.085],sonne:[.10,.13,.18]},strahlen:.7,nass:.72,lampen:.62,strom:.62,fenster:1.3,see:[.003,.008,.012],scheibe:0,
  grad:{kontrast:1.06,satt:1.04,warm:[1.0,1.0,1.0],schatten:[.96,.99,1.05]}},
};
export const REIHE=['abend','nacht','mittag','abendrot'];
