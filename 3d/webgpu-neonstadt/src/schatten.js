// Vereinfachte Netze, die nur im Schatten vorkommen (Ebene 1 sieht nur die Schattenkamera), und die Breite eines Bildpunkts fuer duenne Dinge
import * as T from 'three/webgpu';
import {vec3,uniform} from 'three/tsl';
import {W} from './welt.js';
import {netzLaden,netzSetzen} from './netze.js';
export const pixel=uniform(.0014);const gr=new T.Vector2();   // Breite eines Bildpunkts in 1 m Entfernung (duenne Dinge werden nie schmaler)
W.takt.push(()=>{const h=W.R.getDrawingBufferSize(gr).y*(W.stufe||.6);pixel.value=2*Math.tan(W.kamera.fov*Math.PI/360)/h});
let SN;const sm=new T.MeshBasicNodeMaterial();sm.colorNode=vec3(0);
export async function schattenLaden(){SN=await netzLaden('schatten.netz',.5)}
export function schattenDazu(m,n){if(!SN[n])return m;m.castShadow=false;const x=netzSetzen(new T.Mesh(SN[n],sm));x.castShadow=true;x.layers.set(1);x.name='Schatten '+n;x.matrixAutoUpdate=false;const p=m.parent;if(p)p.add(x);return x}
