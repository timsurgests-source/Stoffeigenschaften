// Laufkarte (bau/karte.py): wo man stehen kann, wie hoch, und wie hoch Bauten sind
import {entpacke,misch} from './welt.js';
import {hoehe} from './gelaende.js';
export const karte={v:null,d:null};
export async function karteLaden(){const a=new Uint8Array(await entpacke('karte',.3));karte.v=a.subarray(0,1<<20);karte.d=a.subarray(1<<20)}
const zelle=(x,z)=>{const i=(x+128)*4|0,j=(z+128)*4|0;return x>-128&&z>-128&&i<1024&&j<1024?karte.v[j*1024+i]:0};
export const frei=(x,z)=>zelle(x,z)>0,gebaut=(x,z)=>zelle(x,z)>=100;   // gebaut: Bruecken ueber dem Kanal
export function steh(x,z){ // Hoehe der Standflaeche, zwischen den Zellen gemittelt
 const u=(x+128)*4-.5,w=(z+128)*4-.5,i=Math.floor(u),j=Math.floor(w),a=u-i,b=w-j;let s=0,g=0;
 for(const [p,q,k] of [[i,j,(1-a)*(1-b)],[i+1,j,a*(1-b)],[i,j+1,(1-a)*b],[i+1,j+1,a*b]]){const v=p>=0&&q>=0&&p<1024&&q<1024?karte.v[q*1024+p]:0;if(!v||k<1e-4)continue;s+=k*(v>=100?2+(v-100)/60:hoehe(x,z)+(v-1)*.01);g+=k}
 return g>0?s/g:hoehe(x,z);
}
const dach=(x,z)=>{const i=(x+128)*2|0,j=(z+128)*2|0;return x>-128&&z>-128&&i<512&&j<512?karte.d[j*512+i]*.2:0};
// Wie weit reicht der Blick von a in Richtung d (Laenge l), ohne in Boden oder Haeuser zu geraten?
export function sicht(a,d,l){for(let t=.35;t<l;t+=.22){const x=a.x+d.x*t,y=a.y+d.y*t,z=a.z+d.z*t,h=hoehe(x,z);if(y<Math.max(h+.32,1.85)||y<h+dach(x,z)+.15&&dach(x,z)>0||gebaut(x,z)&&y<steh(x,z)+.25)return Math.max(.5,t-.4)}return l}
