# Himmel aus CC0-HDRIs: obere Halbkugel als grobes HDR-Bild (float16, 256 breit) x feine Zeichnung (WebP, log-kodiert +-2.5 Blenden)
import cv2,numpy as np,json,os,sys
Z=os.environ.get('ZIEL','fertig/himmel');os.makedirs(Z,exist_ok=True);RES=os.environ.get('RES','8k');B=6144
L=dict(abend='qwantani_dusk_2_puresky',nacht='qwantani_moonrise_puresky')   # mittag und abendrot sind mit dem Salzhafen gemeinsam (../webgpu/assets/himmel)
UNTEN=-3.;ST=2.5                        # Grad unter dem Horizont im Bild; Blenden der Feinzeichnung
nur=sys.argv[1:] or list(L);p=f'{Z}/himmel.json';info=json.load(open(p)) if os.path.exists(p) else {}
for n in nur:
    k=L[n];im=cv2.imread(f'ph/{k}/{k}_{RES}.hdr',cv2.IMREAD_UNCHANGED)[...,::-1].astype(np.float32)
    im=cv2.resize(im,(B,B//2),interpolation=cv2.INTER_AREA) if im.shape[1]!=B else im;h,w,_=im.shape
    lat=90-(np.arange(h)+.5)/h*180;m=lat>0
    lum=im@np.array([.2126,.7152,.0722],np.float32)
    if n=='nacht':                          # Mondaufgang: den hellen Fleck am Horizont daempfen, bis er wie der Schein einer grossen Stadt aussieht, dazu etwas Violett
        md=float(np.median(lum[m]));im=im*np.minimum(1,md*9/np.maximum(lum,1e-6))[...,None];lum=im@np.array([.2126,.7152,.0722],np.float32);gl=cv2.GaussianBlur(np.concatenate([lum[:,-400:],lum,lum[:,:400]],1),(0,0),60)[:,400:-400];im=im*(np.minimum(1,(md*1.5/np.maximum(gl,1e-6))**.72))[...,None]*np.array([1.02,.86,1.10],np.float32);lum=im@np.array([.2126,.7152,.0722],np.float32)
    u=lum.copy();u[~m]=0;gl=cv2.GaussianBlur(u,(0,0),4);y,x=np.unravel_index(gl.argmax(),gl.shape)
    cw=np.cos(np.radians(lat))[:,None];sw=np.sin(np.radians(np.clip(lat,0,90)))[:,None]
    q=np.percentile(lum[m],99.95);im=np.minimum(1,q/np.maximum(lum,1e-9))[...,None]*im      # Sonnenscheibe selbst kappen, Hof bleibt
    dA=(np.pi/h)*(2*np.pi/w)*cw;E=(im*(dA*sw)[...,None])[m].sum((0,1))
    r=int(round((90-UNTEN)/180*h));c=np.maximum(im[:r],1e-4);gw,gh=256,round(256*r/w)
    lg=np.log2(c);kl=cv2.resize(cv2.GaussianBlur(np.concatenate([lg[:,-256:],lg,lg[:,:256]],1),(0,0),14,borderType=cv2.BORDER_REPLICATE)[:,256:-256],(gw,gh),interpolation=cv2.INTER_AREA)
    # genauso hochrechnen wie die Grafikkarte (bilinear, waagerecht umlaufend)
    yy=np.clip((np.arange(r)+.5)/r*gh-.5,0,gh-1);xx=((np.arange(w)+.5)/w*gw-.5)%gw;y0=np.floor(yy).astype(int);x0=np.floor(xx).astype(int);fy=(yy-y0)[:,None,None];fx=(xx-x0)[None,:,None];y1=np.minimum(y0+1,gh-1);x1=(x0+1)%gw
    K=np.exp2(kl).astype(np.float16).astype(np.float32);up=(K[y0][:,x0]*(1-fx)+K[y0][:,x1]*fx)*(1-fy)+(K[y1][:,x0]*(1-fx)+K[y1][:,x1]*fx)*fy
    d=np.log2(c/up)/ST*.5+.5;rn=np.random.default_rng(1);out=(np.clip(d,0,1)*255+.5+(rn.random(d.shape)-.5)*.8).clip(0,255).astype(np.uint8)
    cv2.imwrite(f'{Z}/{n}.webp',out[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,int(os.environ.get('Q','82'))])
    np.dstack([K.astype(np.float16),np.ones(K.shape[:2],np.float16)]).tofile(f'{Z}/{n}.f16')
    hz=im[(lat>.3)&(lat<3)].mean(0);az=hz.reshape(64,-1,3).mean(1)
    info[n]=dict(b=gw,h=gh,stufen=ST,sonne_u=round(float((x+.5)/w),5),sonne_hoehe=round(float(lat[y]),2),E=[round(float(v),4) for v in E],horizont=[round(float(v),4) for v in hz.mean(0)],unten=UNTEN,kappung=round(float(((d<0)|(d>1)).mean()),5))
    print(n,out.shape,os.path.getsize(f'{Z}/{n}.webp')//1024,'KB',info[n])
json.dump(info,open(p,'w'),indent=1)
