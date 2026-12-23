// Tageszeiten: Sonnenstand (Welt: x Osten, z Sueden), Lichtfarben, Nebel, Belichtung, Farbstimmung
export const ZEITEN={
 abend:{name:'Goldener Abend',az:161,hoehe:11.5,sonne:[10.0,6.0,2.8],himmel:1,umgebung:1.95,belichtung:.46,
  nebel:{dichte:.0015,hoehe:26,farbe:[1.02,.80,.66],sonne:[1.7,.85,.30]},strahlen:1,nass:.62,lampen:.55,fenster:.75,see:[.010,.034,.040],scheibe:0,
  grad:{kontrast:1.14,satt:1.12,warm:[1.03,1.0,.955],schatten:[.96,.995,1.05]}},
 abendrot:{name:'Abendrot',az:161,hoehe:4.2,sonne:[7.5,2.9,1.05],himmel:.62,umgebung:1.05,belichtung:.62,
  nebel:{dichte:.0026,hoehe:24,farbe:[1.35,.78,.62],sonne:[3.4,1.2,.35]},strahlen:1.2,nass:.7,lampen:1,fenster:1,see:[.010,.022,.034],scheibe:0,
  grad:{kontrast:1.08,satt:1.12,warm:[1.03,.99,.97],schatten:[1.0,.985,1.04]}},
 mittag:{name:'Mittag',az:196,hoehe:46,sonne:[9.6,9.0,8.0],himmel:1.25,umgebung:1.25,belichtung:.42,
  nebel:{dichte:.0011,hoehe:40,farbe:[.52,.60,.72],sonne:[.9,.85,.75]},strahlen:.35,nass:.25,lampen:0,fenster:0,see:[.008,.050,.062],scheibe:1,
  grad:{kontrast:1.10,satt:1.10,warm:[1.0,1.0,1.0],schatten:[1.0,1.0,1.0]}},
 nacht:{name:'Mondnacht',az:150,hoehe:24,sonne:[.34,.44,.62],himmel:.13,umgebung:.17,belichtung:2.1,
  nebel:{dichte:.0024,hoehe:22,farbe:[.045,.060,.085],sonne:[.10,.13,.18]},strahlen:.8,nass:.75,lampen:1.25,fenster:1.3,see:[.003,.008,.013],scheibe:0,
  grad:{kontrast:1.06,satt:1.02,warm:[1.0,1.0,1.0],schatten:[.96,.99,1.05]}},
};
export const REIHE=['mittag','abend','abendrot','nacht'];
