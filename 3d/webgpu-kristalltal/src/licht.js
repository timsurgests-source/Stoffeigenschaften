// Tageszeiten: Sonnenstand (Welt: x Osten, z Sueden; Himmelsrichtungen wie SONNE_AZ in bau/plan.py), Lichtfarben, Nebel (dunst = Seerauch), Belichtung, Farbstimmung
export const ZEITEN={
 morgen:{name:'Frostmorgen',az:56,hoehe:11,sonne:[11.8,7.0,4.4],spaeter:{hoehe:25,sonne:[13.0,9.9,7.2],sonnig:.7,lampen:.16,fenster:.40},himmel:1.0,hub:.42,umgebung:1.5,belichtung:.40,sonnig:.4,
  nebel:{dichte:.00042,hoehe:90,farbe:[.62,.66,.86],sonne:[.62,.36,.24],dunst:.012,dunstHoehe:2.4},strahlen:.5,nass:.5,lampen:.60,fenster:.80,see:[.012,.030,.036],scheibe:.7,
  grad:{kontrast:1.12,satt:1.12,warm:[1.02,1.0,.985],schatten:[.965,.990,1.05]}},
 mittag:{name:'Glitzermittag',az:82,hoehe:27,sonne:[13.6,12.4,10.6],himmel:1.25,hub:.40,umgebung:1.15,belichtung:.33,
  nebel:{dichte:.00030,hoehe:120,farbe:[.52,.62,.80],sonne:[.70,.66,.60],dunst:0},strahlen:.3,nass:.5,lampen:0,fenster:0,see:[.010,.038,.048],scheibe:1,
  grad:{kontrast:1.10,satt:1.14,warm:[1.01,1.0,.99],schatten:[.975,.995,1.035]}},
 abend:{name:'Alpenglühen',az:166,hoehe:8,sonne:[11.4,4.9,3.0],himmel:.95,umgebung:1.45,belichtung:.42,sonnig:.25,
  nebel:{dichte:.00050,hoehe:80,farbe:[.70,.56,.72],sonne:[1.10,.52,.32],dunst:.004,dunstHoehe:2.2},strahlen:.7,nass:.5,lampen:.80,fenster:1.0,see:[.012,.026,.036],scheibe:0,
  grad:{kontrast:1.12,satt:1.12,warm:[1.03,.995,.975],schatten:[.965,.985,1.055]}},
 nacht:{name:'Winternacht',az:82,hoehe:30,sonne:[.30,.40,.60],himmel:.13,umgebung:.15,belichtung:1.65,
  nebel:{dichte:.0006,hoehe:60,farbe:[.045,.060,.095],sonne:[.10,.13,.18],dunst:.004,dunstHoehe:2.2},strahlen:.5,nass:.5,lampen:.86,fenster:1.3,see:[.003,.008,.013],scheibe:0,
  grad:{kontrast:1.06,satt:1.06,warm:[1.0,1.0,1.0],schatten:[.96,.99,1.05]}},
};
export const REIHE=['morgen','mittag','abend','nacht'];
// Hoehe der Schattengrenze in der Stadtmitte (m): morgens je Kapitel, am Abend liegt nur noch der Berg im Licht
export const GRENZE={morgen:[40,40,32,24,18,14,-40],mittag:[-100],abend:[27],nacht:[-100]};
// Mit der Geschichte wird es spaeter am Morgen: So weit ist die Sonne vom Stand oben zum Stand spaeter geklettert (0 bis 1). Erst zum Schluss scheint sie ueber die Daecher auf den Markt
const STAND=[0,0,.04,.08,.13,.20,1];
export const stand=(zeit,kap)=>zeit==='morgen'?STAND[Math.min(kap,6)]:0;
export const grenze=(zeit,kap)=>{const g=GRENZE[zeit];return g[Math.min(kap,g.length-1)]};
