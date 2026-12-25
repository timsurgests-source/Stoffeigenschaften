// Textur-Schichten: 24 gescannte Oberflaechen in zwei komprimierten Textur-Stapeln (Farbe+Rauheit, Normale)
import * as T from 'three/webgpu';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {texture,uniformArray,vec2,vec3} from 'three/tsl';
import {W,lade,schritt} from './welt.js';
export const NAMEN=['granit','wiese','platten','asphalt','sechseck','kies','salz','erde','ziegel','ziegel2','beton','putz','rippen','staebe','wellblech','streifen','planken','mosaik','lack','quader','salzfels','eisen','kacheln','riffel'];
export const METER=[2.4,2.4,2.0,3.0,2.0,2.0,2.6,2.0,1.6,2.0,3.0,2.0,2.4,2.0,1.2,2.4,2.0,1.2,2.0,3.0,3.2,1.5,1.6,0.6];
// Mittlere Farbe jeder Schicht (bau/schichten.py): fuer das vereinfachte Spiegelbild
export const MITTEL=[[.082,.086,.098],[.06,.078,.022],[.15,.148,.15],[.05,.052,.058],[.19,.172,.15],[.33,.30,.255],[.74,.70,.71],[.085,.058,.036],[.088,.057,.045],[.225,.078,.045],[.30,.29,.28],[.60,.58,.53],[.105,.107,.119],[.11,.128,.118],[.30,.31,.31],[.15,.088,.066],[.105,.066,.044],[.33,.30,.26],[.42,.42,.42],[.30,.28,.254],[.694,.614,.624],[.084,.058,.043],[.60,.60,.58],[.149,.151,.157]];
export const S={};let ktx;
export function ktxLader(){if(!ktx){ktx=new KTX2Loader().setTranscoderPath(new URL('../webgpu/lib/basis/',document.baseURI).href).setWorkerLimit(4);ktx.detectSupport(W.R)}return ktx}
export async function ktxBild(name,gewicht=1){const b=await lade(name,'arrayBuffer',gewicht);return new Promise((ok,f)=>ktxLader().parse(b,ok,f))}
export function stapel(l,farbraum,wrap=true){
 const n=l.length,m=l[0].mipmaps.map((p,i)=>{const g=p.data.byteLength,d=new Uint8Array(g*n);l.forEach((t,k)=>d.set(new Uint8Array(t.mipmaps[i].data.buffer,t.mipmaps[i].data.byteOffset,g),k*g));return{data:d,width:p.width,height:p.height}});
 const t=new T.CompressedArrayTexture(m,l[0].image.width,l[0].image.height,n,l[0].format,l[0].type);
 t.colorSpace=farbraum;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;if(wrap)t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;t.generateMipmaps=false;t.needsUpdate=true;l.forEach(x=>x.dispose());return t;
}
export async function schichtenLaden(){
 const nr=i=>String(i).padStart(2,'0'),alle=(e,n)=>Promise.all([...Array(n).keys()].map(i=>ktxBild(`schicht/${nr(i)}_${e}.ktx2`)));
 const [a,n,h]=await Promise.all([alle('a',24),alle('n',24),alle('h',8)]);
 S.a=texture(stapel(a,T.SRGBColorSpace));S.n=texture(stapel(n,T.NoColorSpace));S.h=texture(stapel(h,T.NoColorSpace));S.meter=uniformArray(METER,'float');
}
// Normale aus x (rgb) und y (alpha) auspacken
export const nPack=(s,st=1)=>{const xy=vec2(s.r,s.a).mul(2).sub(1).mul(st);return vec3(xy,xy.dot(xy).oneMinus().max(.04).sqrt())};
// Rauschbild fuer grosse Farbunterschiede (kachelbar, 4 Kanaele mit verschiedenen Wellenlaengen)
export function rauschBild(){
 const n=256,d=new Uint8Array(n*n*4),r=(s=>()=>(s=Math.imul(s^s>>>15,2246822519)+0x9E3779B9|0,((s^s>>>13)>>>0)/4294967296))(77);
 const feld=f=>{const g=[...Array(f*f)].map(r);return(x,y)=>{const u=x*f/n,v=y*f/n,i=u|0,j=v|0,a=u-i,b=v-j,s=a*a*(3-2*a),t=b*b*(3-2*b),q=(p,o)=>g[(o%f)*f+p%f];return(q(i,j)*(1-s)+q(i+1,j)*s)*(1-t)+(q(i,j+1)*(1-s)+q(i+1,j+1)*s)*t}};
 for(let k=0;k<4;k++){const f=[[4,8,16,32],[8,16,32,64],[16,32,64,128],[32,64,128,128]][k].map(feld);for(let y=0;y<n;y++)for(let x=0;x<n;x++){let s=0,w=.5;for(const q of f){s+=q(x,y)*w;w*=.55}d[(y*n+x)*4+k]=Math.max(0,Math.min(255,((s/1.0-.5)*1.7+.5)*255))}}
 const t=new T.DataTexture(d,n,n,T.RGBAFormat);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;S.r=texture(t);
}
