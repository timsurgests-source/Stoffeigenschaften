// Laufkarte (bau/karte.py): wo man stehen kann, wie hoch, und wie hoch Bauten sind
import {entpacke,misch} from './welt.js';
import {hoehe} from './gelaende.js';
import {stadt} from './stadt.js';
export const karte={v:null,d:null};
export async function karteLaden(){const a=await entpacke('karte',.3);karte.v=new Uint16Array(a.buffer??a,a.byteOffset??0,1<<20);karte.d=new Uint8Array(a.buffer??a,(a.byteOffset??0)+(1<<21))}
const zelle=(x,z)=>{const i=(x+128)*4|0,j=(z+128)*4|0;return x>-128&&z>-128&&i<1024&&j<1024?karte.v[j*1024+i]:0};
export const frei=(x,z)=>zelle(x,z)>0,gebaut=(x,z)=>zelle(x,z)>=1000;   // gebaut: Treppe, Bruecke, Podeste (feste Hoehe in cm)
export function steh(x,z){ // Hoehe der Standflaeche, zwischen den Zellen gemittelt
 const u=(x+128)*4-.5,w=(z+128)*4-.5,i=Math.floor(u),j=Math.floor(w),a=u-i,b=w-j;let s=0,g=0;
 for(const [p,q,k] of [[i,j,(1-a)*(1-b)],[i+1,j,a*(1-b)],[i,j+1,(1-a)*b],[i+1,j+1,a*b]]){const v=p>=0&&q>=0&&p<1024&&q<1024?karte.v[q*1024+p]:0;if(!v||k<1e-4)continue;s+=k*(v>=1000?(v-1000)/100:hoehe(x,z)+(v-1)*.01);g+=k}
 return g>0?s/g:hoehe(x,z);
}
const dach=(x,z)=>{const i=(x+128)*2|0,j=(z+128)*2|0;return x>-128&&z>-128&&i<512&&j<512?karte.d[j*512+i]*.2:0};
// Decken: im Stollen und im Schmuckladen bleibt die Kamera unter dem Gewoelbe
const LADEN=[-29.2,-22,6.3,15.7,13.25];let gang;
function decke(x,z){
 if(x>LADEN[0]&&x<LADEN[1]&&z>LADEN[2]&&z<LADEN[3])return LADEN[4];
 if(x<-62||x>-46||z>-61.6||z<-77.6)return 1e3;
 gang??=stadt.info?.stollen;if(!gang)return 1e3;let b=1e9,y=0;for(const p of gang){const d=(p[0]-x)**2+(p[2]-z)**2;if(d<b){b=d;y=p[1]}}
 return b>9.6?1e3:y+Math.min(2.92,1.8+Math.sqrt(Math.max(0,4.4-b)));
}
// Wie weit reicht der Blick von a in Richtung d (Laenge l), ohne in Boden, Haeuser oder Decken zu geraten?
export function sicht(a,d,l){for(let t=.35;t<l;t+=.22){const x=a.x+d.x*t,y=a.y+d.y*t,z=a.z+d.z*t,v=zelle(x,z),h=v>=1000?(v-1000)/100:hoehe(x,z);if(y<h+.32||y<h+dach(x,z)+.15&&dach(x,z)>0||y>decke(x,z))return Math.max(.5,t-.4)}return l}
