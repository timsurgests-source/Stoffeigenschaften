// Speicher im Browser. Der eigentliche Spielstand liegt beim 2D-Kern (stoffmon3d-kern) und gilt in allen 3D-Welten; hier liegen nur Standort und Tageszeit
// der neuen Stadt und die Alltagsfunde (gleicher Speicher wie im bisherigen Kristalltal).
export const lies=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{return null}};
const NEU='stoffmon3d-ort-webgpu-7',ALLTAG='stoffmon3d-alltag',schreib=(k,o)=>{try{localStorage.setItem(k,JSON.stringify(o))}catch{}};   // ohne Speicher (privates Fenster) laeuft das Spiel trotzdem
export const N={ort:null,zeit:null,...lies(NEU)};
export const sichern=()=>schreib(NEU,N);
const alles=()=>{const o=lies(ALLTAG);return o&&typeof o==='object'?o:{}};
export const funde=()=>alles().w7||{};
export const punkte=()=>Object.values(funde()).reduce((s,v)=>s+(+v||0),0);
export function fundDazu(id,p){const o=alles();(o.w7??={})[id]=p;schreib(ALLTAG,o)}
// Futterbeutel wie aus einer Urne ohne Zuruecklegen: 12 Kugeln, 4 Treffer; ist sie leer, wird sie neu gefuellt
export function urne(){const o=alles();let u=o.u7;if(!Array.isArray(u)||!(u[0]>0))u=[12,4];const hit=Math.random()*u[0]<u[1];u=[u[0]-1,u[1]-(hit?1:0)];if(u[0]<=0)u=[12,4];o.u7=u;schreib(ALLTAG,o);return hit}
// Stufen der Stoffmon zurueck nach Kolbenhausen schreiben, damit das Team ueberall gleich stark ist
export function teamZurueck(team){const K='stoffmon3d-kolbenhausen',o=lies(K);if(!o?.lab?.team)return;for(const m of team){const t=o.lab.team.find(t=>t.sp===m.sp);if(t&&m.lvl>t.lvl)t.lvl=m.lvl}schreib(K,o)}
