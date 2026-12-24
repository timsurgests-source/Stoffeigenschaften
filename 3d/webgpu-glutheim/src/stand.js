// Spielstand im Browser. Speicherplaetze und Aufbau wie im alten Salzhafen und in den anderen Welten: man kann hier wie dort weiterspielen
const SAVE='stoffmon3d-salzhafen',KOLBE='stoffmon3d-kolbenhausen',PFLEGE='stoffmon3d-pflege',KERN='stoffmon3d-kern',NEU='stoffmon3d-salzhafen-neu';
const lies=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{return null}},schreib=(k,o)=>{try{localStorage.setItem(k,JSON.stringify(o))}catch{}}; // ohne Speicher (privates Fenster) laeuft das Spiel trotzdem
export const S={c2:{m:{},v:{},pa:{},steps:0,kf:0,vf:0,pf:0,medal:0},caught:{}};                  // Auftraege, Versuche, Fang
export const P={name:'',leute:new Set(),seen:new Set(),done:new Set(),metHanne:false};             // Name, Bekannte, gesehene Stoffmon
export const N={siegel:[],truhe:0,ort:null,zeit:null};                                             // nur in der neuen Welt: Weg des Salzes, Standort, Tageszeit
let alt={},geladen=false;
export function laden(){
 const o=lies(SAVE),n=lies(NEU);P.name=lies(KOLBE)?.name||'';
 if(o&&o.v===1){alt=o;for(const k of ['leute','seen','done'])for(const i of o[k]||[])P[k].add(i);P.metHanne=!!o.metHanne;if(o.name)P.name=o.name;if(o.lab?.c2)Object.assign(S.c2,o.lab.c2);if(o.lab?.caught)S.caught=o.lab.caught}
 if(n&&n.v===1)for(const k in N)if(n[k]!=null)N[k]=n[k];
 geladen=true;
}
export function sichern(){if(!geladen)return;schreib(SAVE,{...alt,v:1,name:P.name,lab:{...alt.lab,c2:S.c2,caught:S.caught},leute:[...P.leute],seen:[...P.seen],metHanne:P.metHanne,done:[...P.done]});schreib(NEU,{v:1,...N})}
export function vonVorn(){geladen=false;try{localStorage.removeItem(SAVE);localStorage.removeItem(NEU)}catch{}location.reload()}
// Futterbeutel: ein gemeinsamer Vorrat fuer alle 3D-Welten
export function beutel(n){let o=lies(PFLEGE);if(!o||typeof o!=='object')o={b:1};o.b=Math.max(0,(o.b|0)+(n||0));o.st=o.st||{};o.lv=o.lv||{};if(n)schreib(PFLEGE,o);return o.b}
// gefangenes Stoffmon ins gemeinsame Team schreiben (Fuettern, Arena und Begleiter laufen in Kolbenhausen)
export function teamAdd(sp){const o=lies(KOLBE)||{v:1,name:'',lab:{},proben:[],leute:[],seen:[],metProf:false,done:[]},L=o.lab||(o.lab={});L.team=L.team||[];L.caught=L.caught||{};if(!L.team.some(m=>m.sp===sp))L.team.push({sp,lvl:1});L.caught[sp]=1;schreib(KOLBE,o)}
export const team=()=>lies(KOLBE)?.lab?.team||[];
export const weiteste=()=>{const k=lies(KERN);for(let w=11;w>=3;w--)if(k?.['c'+w]?.arrived)return w;return 0}; // am weitesten erreichte Welt (fuer Bodos Linie 7)
