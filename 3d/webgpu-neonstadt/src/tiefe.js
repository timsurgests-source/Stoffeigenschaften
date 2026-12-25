// Was schon im Bild ist: Farbe und Tiefe hinter durchsichtigen Dingen (Rauch, Glas und Fluessigkeiten im Labor)
import * as T from 'three/webgpu';
import {cameraNear,cameraFar,screenUV,viewportTexture,viewportDepthTexture,depthToViewZ} from 'three/tsl';
import {W} from './welt.js';
const tt=new T.DepthTexture(1,1);tt.type=T.FloatType;tt.name='Tiefe hinter Glas';
export const SZ=viewportTexture(screenUV,null,new T.FramebufferTexture()),TZ=viewportDepthTexture(screenUV,null,tt);
export const tiefeZu=d=>depthToViewZ(d,cameraNear,cameraFar,W.kamera);
