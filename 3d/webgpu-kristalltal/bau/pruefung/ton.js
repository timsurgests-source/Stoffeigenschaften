// Lautstaerke messen (mit VOR=bau/pruefung/tonmesser.js in stueck.js, Kapitel 6):   "ton|0|$(cat bau/pruefung/ton.js)"      TEIL = 'orte' (Dauergeraeusche an vielen Orten) oder 'klang' (einzelne Ereignisse)
const TEIL=window.TEIL||'orte',aus=[],wart=ms=>new Promise(r=>setTimeout(r,ms));if(TEIL==='orte')for(const n of ['start','stop'])OscillatorNode.prototype[n]=()=>{};   // Orte ohne Melodie messen
dispatchEvent(new Event('pointerup'));for(let i=0;i<60&&!Ton.bereit;i++)await wart(200);if(!Ton.bereit)return 'Geraeusche nicht geladen';
const M=async ms=>{const b=new Float32Array(tonAus.fftSize);let s=0,n=0,m=0;const t=performance.now();do{await wart(240);tonAus.getFloatTimeDomainData(b);for(const v of b){s+=v*v;m=Math.max(m,Math.abs(v))}n+=b.length}while(performance.now()-t<ms);return[Math.round(10*Math.log10(s/n+1e-12)),Math.round(20*Math.log10(m+1e-9))]};
const hin=(x,z,h=1.7)=>{const y=spiel.steh(x,z)+h;spiel.held.pos.set(x,y-h,z);ka([x,y,z],[x+4,y,z-4],50)},i=stadt.info;
if(TEIL==='orte'){
 for(const [n,x,z,f] of [['Markt',0,8],['Siedehaus',-20,13],['Gradierwerk',-57,0],['Ionenschmiede',-24.5,-9],['Rampe',19,-52],['Kanzel',46,-55],['Kaverne',-30,-84],['Bergwerk',8,-86],['Kurpark',-44,18],['Eis',-30,104],['Steg',8,104],['Weide',96,28],['Bus',1.6,77]]){hin(x,z);if(f)f();await wart(1700);if(f)f();const [r,p]=await M(1300);aus.push(n+' '+r+'/'+p)}
}else{
 hin(-20,60);await wart(1500);const [g]=await M(900);aus.push('Ruhe '+g);const p=W.kamera.position,V=(x,y,z)=>new T.Vector3(x,y,z);
 for(const n of ['laden','kippen','hammer','glocke','signal']){betrieb.klang(n,V(p.x+7,p.y,p.z-7));const [r,q]=await M(700);aus.push(n+' '+r+'/'+q);await wart(500)}
 for(const n of ['dohle','vogel','flattern','kuh','kuhglocke','ente','schlittschuh','huf']){Ton.tier(n,p.x+3,p.z-3);const [r,q]=await M(700);aus.push(n+' '+r+'/'+q);await wart(300)}
 for(const n of ['stein','schnee','eis','gras','kies','holz']){for(let k=0;k<4;k++){Ton.probe(n,{v:.36});await wart(180)}const [r,q]=await M(300);aus.push('Schritt '+n+' '+r+'/'+q);await wart(300)}
 for(const n of ['rutsche','tuer','glas']){Ton.spiel(n);const [r,q]=await M(700);aus.push(n+' '+r+'/'+q);await wart(900)}
 for(const [n,o] of [['seeeis',{v:.3,h:.9}],['schalter',{v:.4}],['dachschnee',{v:.5}]]){Ton.probe(n,o);const [r,q]=await M(700);aus.push(n+' '+r+'/'+q);await wart(700)}
 for(const n of ['kochen','flamme','rieseln','zischen']){Ton.geraete(new Set([n]));await wart(500);const [r,q]=await M(700);aus.push('Geraet '+n+' '+r+'/'+q);Ton.geraete(new Set);await wart(500)}
}
return aus.join(' | ');
