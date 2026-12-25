# Haus-Typen fuer den Salzhafen: Backstein-Speicher, Fachwerkhaus, Reetdach-Kate, Kirche, Siederei
from netz import *
from shapely.ops import unary_union
WEISS=(1.75,1.72,1.62);GRUEN=(.34,.55,.42);BLAU=(.30,.48,.68);ROT=(.85,.26,.20);OCKER=(1.25,.95,.5);GRAUBRAUN=(.55,.5,.46)
def seiten(B,b,t):                     # Rahmen fuer Sued-, Nord-, Rueckseite zum Frontrahmen B
    return F(B.p(b,0,0),-B.w,B.v),F(B.p(0,0,-t),B.w,B.v),F(B.p(b,0,-t),-B.u,B.v)
def fenster(M,f,u,v0,b,h,stich=None,tiefe=.17,farbe=WEISS,spr=(2,3),bank='quader',laden=None,licht=None,rahm=.065):
    o=bogen(u,v0,b,h,stich);i=o.buffer(-rahm,join_style=2);k=int(M.rng.integers(20,250)) if licht is None else licht
    ring=o.difference(i);M.flaeche(f,ring,'lack',farbe,raster=3,w=-tiefe+.045);M.leibung(f,i,-tiefe+.045,-tiefe,'lack',np.array(farbe)*.8,teil=9)
    M.flaeche(f,i,'putz',(k/128.,M.rng.random()*2,M.rng.random()*2),raster=3,w=-tiefe,extra=GLAS)
    x0,y0,x1,y1=i.bounds
    for n in range(1,spr[0]):x=x0+(x1-x0)*n/spr[0];M.kasten(f,x-.024,x+.024,y0,(y1 if not stich else y1-.02),-tiefe,-tiefe+.05,'lack',farbe,ohne='wvV',quer=True)
    for n in range(1,spr[1]):y=y0+(h-2*rahm if not stich else h-stich-rahm)*n/spr[1]*(1 if not stich else 1.12);M.kasten(f,x0,x1,y-.017,y+.017,-tiefe,-tiefe+.038,'lack',farbe,ohne='wuU')
    if bank:M.kasten(f,u-b/2-.09,u+b/2+.09,v0-.10,v0+.012,-tiefe,.075,bank,(.95,.93,.9),fase=.012,ohne='w')
    if laden is not None:
        for sg in (-1,1):
            c=u+sg*(b/2+b*.25+.03);M.kasten(f,c-b*.25,c+b*.25,v0+.02,v0+h-(stich or 0)*.6,.012,.05,'lack',laden,fase=.006,ohne='w')
            for q in (.2,.8):M.kasten(f,c-b*.23,c+b*.23,v0+h*q-.045,v0+h*q+.045,.05,.068,'lack',np.array(laden)*.85,ohne='w')
def bogenring(M,f,u,v0,b,h,stich,layer,tint,breite=.24,vor=.022): # stehende Ziegel ueber der Oeffnung
    r=(b*b/4+stich*stich)/(2*stich);k=v0+h-r;w=math.asin(min(1,b/2/r));w=w if stich<=b/2+1e-6 else math.pi-w;n=max(5,round(2*w*r/.28))
    P=[];U=[];I=[]
    for i in range(n+1):
        t=-w+2*w*i/n
        for q,rr in enumerate((r,r+breite)):P.append(f.p(u+math.sin(t)*rr,k+math.cos(t)*rr,vor));U.append((q*breite,t*(r+breite/2)))
        if i<n:a=2*i;I+=[a,a+2,a+3,a,a+3,a+1]
    M.add(P,f.w,U,I,layer,tint)
    for i in range(n):
        t0,t1=-w+2*w*i/n,-w+2*w*(i+1)/n;R=r+breite;q=lambda t,ww,R=R:f.p(u+math.sin(t)*R,k+math.cos(t)*R,ww);M.quad(q(t0,vor),q(t1,vor),q(t1,0),q(t0,0),layer,tint)
def tuer(M,f,u,v0,b,h,stich,tiefe=.32,layer='planken',tint=(1,1,1),zwei=True,rahmen='quader',beschlag=True):
    o=bogen(u,v0,b,h,stich,12);M.flaeche(f,o,layer,tint,raster=1.2,w=-tiefe)
    if zwei:M.kasten(f,u-.03,u+.03,v0,v0+h-.05,-tiefe,-tiefe+.05,layer,np.array(tint)*.7,ohne='w')
    if beschlag:
        for sg in ((-1,1) if zwei else (-1,)):
            for q in (.22,.68):M.kasten(f,min(u+sg*b*.47,u+sg*b*.08),max(u+sg*b*.47,u+sg*b*.08),v0+h*q-.035,v0+h*q+.035,-tiefe,-tiefe+.02,'eisen',(.55,.55,.6),ohne='w')
        M.dreh(f.p(u+(.12 if zwei else b*.36),v0+1.05,-tiefe),[(0.05,0),(.05,.03),(.02,.05)],8,'eisen',(.8,.75,.6),achse=f.w)
    M.kasten(f,u-b/2-.18,u+b/2+.18,v0-.16,v0+.02,-tiefe,.34,'quader',(.9,.9,.9),fase=.02,ohne='w')
def anker(M,f,u,v,g=.32):
    for a in (.9,-.9):d=np.array([math.cos(a),math.sin(a)])*g;M.balken(f.p(u-d[0],v-d[1],.025),f.p(u+d[0],v+d[1],.025),.045,.03,hoch=f.w,layer='eisen',tint=(.45,.45,.5),fase=0)
def treppengiebel(b,tr,gi,n=5,oben=1.5):
    sw=(b-oben)/2/n;sh=gi/n;p=[(0,0),(b,0),(b,tr+sh*.75)]
    for i in range(n):x=b-(i+1)*sw;y=tr+sh*(i+.75);p+=[(x,y),(x,y+sh)] if i<n-1 else [(x,y),(x,tr+gi+.35)]
    q=[(b-x,y) for x,y in p[2:]][::-1];return Polygon(p+q),[(x0,x0+sw,tr+sh*(i+.75)) for i in range(n) for x0 in (i*sw,b-(i+1)*sw)]+[(b/2-oben/2,b/2+oben/2,tr+gi+.35)]
def volutengiebel(b,tr,gi):
    h=[];r=.24*b
    h+=[(b,0),(b,tr+.55)];h+=[(b-r*math.sin(t),tr+.55+(gi*.40-.2)*(1-math.cos(t))) for t in np.linspace(.12,math.pi/2,9)]
    x=h[-1][0];y=h[-1][1];h+=[(x-.10,y),(x-.10,y+gi*.16)];y+=gi*.16;x-=.10;r2=x-b/2-.13*b
    h+=[(x-r2*math.sin(t),y+gi*.24*(1-math.cos(t))) for t in np.linspace(.15,math.pi/2,7)];x=h[-1][0];y=h[-1][1];h+=[(x-.03,y),(x-.03,y+.22)];y+=.22;x-=.03;R=x-b/2
    h+=[(b/2+R*math.cos(t),y+R*.95*math.sin(t)) for t in np.linspace(.0,math.pi/2,7)];return Polygon(h+[(b-x,y) for x,y in h[::-1][1:]]),None
def dach(M,o,u,v,poly,layer,tint=(1,1,1),raster=1.2,off=None):
    f=F(o,u,v);x0,y0,_,_=poly.bounds;M.flaeche(f,poly,layer,tint,raster=raster,off=off if off is not None else tuple(M.rng.random(2)*3));return f
SCHLOTE=[]
def schornstein(M,p,h,b=.62,t=.62,layer='ziegel2',tint=(.9,.85,.85)):
    SCHLOTE.append([round(float(v),2) for v in (*(np.asarray(p,float)+np.array([0,h+.4,0])),b)])
    f=F(p,(0,0,1),(0,1,0));M.kasten(f,-b/2,b/2,-1.4,h,-t/2,t/2,layer,tint,teil=1.);M.kasten(f,-b/2-.07,b/2+.07,h-.32,h-.14,-t/2-.07,t/2+.07,layer,tint,fase=.015);M.kasten(f,-b/2-.04,b/2+.04,h,h+.07,-t/2-.04,t/2+.04,'quader',(.7,.7,.7),fase=.015)
    for s in (-.15,.15):M.dreh(f.p(s,h+.06),[(.1,0),(.085,.34)],10,'pfannen',(1,.9,.85))
def speicher(M,B,b,t,tr,gi,st='ziegel',giebel='treppe',farbe=None,uhr=0,frei=(0,0),laden=None,schild=0,dachton=None,**k):
    r=M.rng;tw=np.array(farbe if farbe else (1,1,1))*(1.0 if farbe else r.uniform(.92,1.08));M.off=(r.random()*5,r.random()*5);steinf=(1.02,1.0,.96)
    um,kap=(treppengiebel if giebel=='treppe' else volutengiebel)(b,tr,gi);S,N_,R=seiten(B,b,t);auf=[];fe=[];eg=3.55
    put=st=='putz';laden=laden if laden is not None else [GRUEN,BLAU,ROT,GRAUBRAUN][int(r.integers(4))];rf=WEISS
    d=dict(u=b/2,v0=.16,b=2.1,h=3.0,s=1.05);auf.append(d)
    for q in (.17,.83):fe.append((b*q,1.05,1.15,1.75,.24,(2,4)))
    v=eg;ge=0
    while v+2.1<tr+.4:
        c=[.16,.335,.665,.84] if b>7.5 else [.18,.82];
        for q in c:fe.append((b*q,v+.55,.88 if b>7.5 else 1.0,1.38,.17,(2,3)))
        if not (schild and ge==0):auf.append(dict(u=b/2,v0=v+.28,b=1.12,h=1.75,s=.2,luke=1))   # Platz fuer das Schriftbrett
        v+=2.45;ge+=1
    # Giebelfelder: Fenster in der Mitte, Blendnischen aussen
    nis=[]
    y=tr+.55;auf.append(dict(u=b/2,v0=y,b=1.02,h=1.55,s=.2,luke=1))
    for q in (b/2-1.35,b/2+1.35):nis.append((q,y+.05,.72,1.65,.36))
    if b>7.5:
        for q in (b/2-2.35,b/2+2.35):nis.append((q,y+.05,.6,1.05,.30))
    y+=2.25;
    if gi>5.7:
        for q in (b/2-.62,b/2+.62):nis.append((q,y,.7,1.5,.35))
        if gi>6.3:nis.append((b/2,y+2.05,.62,1.0,.31))
    lo=[bogen(a['u'],a['v0'],a['b'],a['h'],a['s'],10) for a in auf]+[bogen(*f[:5]) for f in fe];ni=[bogen(*n,10) for n in nis]
    vor=um.difference(unary_union(lo+ni));M.flaeche(B,vor,st,tw,raster=1.0,off=M.off)
    for p in lo:M.leibung(B,p,0,-.34,st,tw*.95)
    for p in ni:M.leibung(B,p,0,-.11,st,tw*.95);M.flaeche(B,p,'putz',(1.02,.97,.87) if not put else tw*.9,raster=1.2,w=-.11)
    for f in fe:fenster(M,B,f[0],f[1],f[2],f[3],f[4],spr=f[5],farbe=rf);bogenring(M,B,*f[:4],f[4],st if not put else 'putz',tw*(.93 if not put else 1.08))
    for a in auf:
        if a.get('luke'):
            tuer(M,B,a['u'],a['v0'],a['b'],a['h'],a['s'],tiefe=.16,layer='lack',tint=laden,beschlag=False);bogenring(M,B,a['u'],a['v0'],a['b'],a['h'],a['s'],st if not put else 'putz',tw*.93)
            for q in (.2,.8):M.kasten(B,a['u']-a['b']*.46,a['u']+a['b']*.46,a['v0']+a['h']*q-.05,a['v0']+a['h']*q+.05,-.16,-.125,'lack',np.array(laden)*.8,ohne='w')
        else:tuer(M,B,a['u'],a['v0'],a['b'],a['h'],a['s'],tint=(.95,.8,.7));bogenring(M,B,a['u'],a['v0'],a['b'],a['h'],a['s'],'quader',steinf,breite=.3,vor=.05);M.kasten(B,a['u']-.17,a['u']+.17,a['v0']+a['h']-.06,a['v0']+a['h']+.42,-.02,.10,'quader',steinf,fase=.02,ohne='w')
    # Sockel, Gesimse, Lisenen
    for a,c in ((0,b/2-1.25),(b/2+1.25,b)):M.kasten(B,a,c,-.6,.72,-.05,.085,'feldstein',(1,1,1),fase=.02,ohne='wv',teil=1.2)
    for y in [eg]+[eg+2.45*i for i in range(1,ge)]+[tr+.12]:
        for h_,vo in ((.10,.10),(.09,.055)):M.kasten(B,-.0,b+.0,y-h_ if vo>.08 else y-.19,y if vo>.08 else y-.10,-.02,vo,'quader' if not put else 'putz',steinf if not put else tw*1.12,fase=.012,ohne='w',teil=2.5)
    for y in ([eg-.45] if b<7.5 else [eg-.45,tr-.35]):
        for q in (.07,.5 if y>eg else .27,.73 if y<eg else .93,.93):anker(M,B,b*q,y)
    # Giebelkrone
    if giebel=='treppe':
        for x0,x1,y in kap:M.kasten(B,x0-.05,x1+.05,y,y+.115,-.47,.075,'quader',steinf,fase=.02);M.kasten(B,x0+.02,x1-.02,y-.09,y,-.0,.04,st,tw*.85,ohne='wV')
        for x0,x1,y in kap[2:]:
            if r.random()<.0:pass
    else:
        ob=um.buffer(.085,join_style=1).difference(um).intersection(Box(-1,tr+.4,b+1,99));M.flaeche(B,ob,'quader',steinf,raster=2,w=.07);M.leibung(B,ob if ob.geom_type=='Polygon' else ob.geoms[0],.07,-.45,'quader',steinf,aussen=True)
        M.dreh(B.p(b/2,tr+gi+.18 if giebel!='volute' else um.bounds[3]+.08,-.2),[(.14,0),(.17,.05),(.07,.1),(.19,.3),(.16,.42),(.05,.55),(0,.6)],12,'quader',steinf)
    rid=gi-.35;fi=Polygon([(0,tr),(b,tr),(b/2,tr+rid)]);hi=um.intersection(Box(-1,tr,b+1,99)).difference(fi)
    M.flaeche(B,hi,st,tw*.9,raster=1.6,w=-.42,rueck=True);M.leibung(B,um,-.42,0,st,tw*.92,aussen=True,offen=[lambda m,d:m[1]<tr+.05],teil=2)
    # Seiten, Rueckseite, Dach
    for f,fr in ((S,frei[1]),(N_,frei[0])):
        lo=[]
        if fr:
            fl=[(t*q,v_,.95,1.4,.18,(2,3)) for q in (.22,.5,.78) for v_ in ([1.2]+[eg+.55+2.45*i for i in range(ge)])];lo=[bogen(*x[:5]) for x in fl]
            for x,p in zip(fl,lo):fenster(M,f,*x[:5],spr=x[5]);bogenring(M,f,*x[:5],st if not put else 'putz',tw*.93);M.leibung(f,p,0,-.3,st,tw*.95)
            M.kasten(f,0,t,-.6,.72,-.05,.08,'feldstein',(1,1,1),fase=.02,ohne='wv',teil=1.4)
        M.flaeche(f,Box(0,-.4,t,tr).difference(unary_union(lo)) if lo else Box(0,-.4,t,tr),st,tw,raster=1.3 if fr else 2.2,off=M.off)
    rf_=[(b*q,v_,.95,1.4,.18) for q in (.25,.75) for v_ in ([1.2]+[eg+.55+2.45*i for i in range(ge)]+[tr+.6])];lo=[bogen(*x) for x in rf_ if x[1]<tr+.1 or 1]
    rp=Polygon([(0,-.4),(b,-.4),(b,tr),(b/2,tr+rid),(0,tr)]);lo=[l for l in lo if rp.contains(l)];M.flaeche(R,rp.difference(unary_union(lo)),st,tw,raster=1.5,off=M.off)
    for x in rf_:
        if rp.contains(bogen(*x)):fenster(M,R,*x,spr=(2,3));M.leibung(R,bogen(*x),0,-.3,st,tw*.95)
    dl='pfannen' if r.random()<.6 else 'pfannen';dt=np.array([1,1,1])*r.uniform(.85,1.12);sl=math.hypot(b/2,rid);ue=.14
    if dachton:dl,dt='pfannen',np.array(dachton)
    a=b/2/sl;h_=rid/sl
    for f,u_ in ((N_,1),(S,-1)):
        vv=B.u*u_*a+B.v*h_;o=(B.p(0,tr,-t-ue) if u_>0 else B.p(b,tr,-.4))-vv*.12+np.cross(f.u,vv)*.07;g=dach(M,o,f.u,vv,Box(0,0,t+ue-.4,sl+.12),dl,dt)
        M.kasten(g,0,t+ue-.4,-.02,.10,-.16,-.005,'balken',(.7,.7,.7),ohne='VW')
    M.rohr([B.p(b/2,tr+rid+.09,-.4),B.p(b/2,tr+rid+.09,-t-ue)],.14,dl,dt*.95,n=8,uvs=1)
    if r.random()<.8:schornstein(M,B.p(b*(.32 if r.random()<.5 else .68),tr+rid*.62,-t*r.uniform(.45,.8)),1.9)
    # Kranbalken mit Rolle
    y=tr+(2.45);M.balken(B.p(b/2,y,-.3),B.p(b/2,y,1.35),.17,.2);M.dreh(B.p(b/2-.05,y-.22,1.15),[(.05,0),(.13,.0),(.13,.03),(.09,.05),(.13,.07),(.13,.1),(.05,.1)],12,'eisen',(.5,.5,.55),achse=B.u);M.rohr([B.p(b/2,y-.3,1.27),B.p(b/2,y-1.6,1.27)],.014,'balken',(1.6,1.4,1),n=5)
    if uhr:
        y=tr+gi*.48;M.dreh(B.p(b/2,y,0.0),[(.86,0),(.86,.09),(.76,.12),(.74,.06),(0,.06)],28,'kupfer',(.8,.9,.9),achse=B.w)
def balkenwerk(M,f,b,v0,v1,fel,w,off=.0,stark=.17,streben=True,holz=(1,1,1)):
    h=v1-v0;B=lambda a,c,br=stark:M.balken(f.p(a[0],a[1],w),f.p(c[0],c[1],w),br,.15,hoch=f.w,tint=holz)
    B((0,v0+.1),(b,v0+.1),.2);B((0,v1-.09),(b,v1-.09),.18)
    for x in fel:B((x,v0+.18),(x,v1-.16))
def fachwerk(M,B,b,t,tr,gi,farbe=(.9,.86,.75),frei=(0,0),holz=None,laden=None,**k):
    r=M.rng;S,N_,R=seiten(B,b,t);p=np.array(farbe)*1.18;holz=np.array([.62,.56,.52])*r.uniform(.85,1.2) if holz is None else holz;M.off=tuple(r.random(2)*4)
    laden=[GRUEN,ROT,BLAU,OCKER][int(r.integers(4))] if laden is None else laden;eg=2.95;vk=.36;n=max(4,round(b/1.22));X=[.09+(b-.18)*i/n for i in range(n+1)]
    # Erdgeschoss vorn: Backstein mit Tuer und Fenstern
    ti=n//2 if r.random()<.5 else 1;tu=(X[ti]+X[ti+1])/2 if n%2 else X[n//2];oe=[bogen(tu,.12,1.12,2.25,.12)];fe=[x for x in (b*.2,b*.8) if abs(x-tu)>1.35] or [b*.8];fo=[bogen(x,.95,1.5,1.35) for x in fe]
    M.flaeche(B,Box(0,-.5,b,eg).difference(unary_union(oe+fo)),'ziegel',(1.0,.95,.92),raster=1.,off=M.off)
    for q in oe+fo:M.leibung(B,q,0,-.3,'ziegel',(.95,.9,.88))
    tuer(M,B,tu,.12,1.12,2.25,.12,tiefe=.22,layer='lack',tint=laden,zwei=False)
    for x in fe:fenster(M,B,x,.95,1.5,1.35,spr=(4,2),laden=None)
    M.kasten(B,0,b,-.6,.42,-.05,.07,'feldstein',fase=.02,ohne='wv',teil=1.2)
    # Stockwerke mit Vorsprung
    stw=[];v=eg
    while v+2<tr+.3:stw.append((v,min(tr,v+2.75)));v+=2.75
    stw[-1]=(stw[-1][0],tr)
    for i,(v0,v1) in enumerate(stw):
        w=vk*(i+1);f=B.ab(0,0,w)
        for x in X[::1]:M.balken(f.p(x,v0-.12,-.5),f.p(x,v0-.12,.05),.16,.2,tint=holz);M.balken(f.p(x,v0-.62,-vk+.03),f.p(x,v0-.2,-.06),.13,.13,tint=holz)
        M.quad(f.p(0,v0-.01,-vk-.2),f.p(b,v0-.01,-vk-.2),f.p(b,v0-.01,0),f.p(0,v0-.01,0),'planken',(.6,.55,.5))
        fi=[j for j in range(n) if (j%2==(n//2)%2 or n<5) and 0<j<n-1] or [n//2];wo=[Box(X[j]+.085,v0+1.02,X[j+1]-.085,v1-.17) for j in fi];M.flaeche(f,Box(0,v0,b,v1).difference(unary_union(wo)),'putz',p,raster=1.,off=M.off)
        for j in fi:c=(X[j]+X[j+1])/2;fenster(M,f,c,v0+1.02,X[j+1]-X[j]-.17,v1-.17-v0-1.02,tiefe=.02,spr=(2,3),bank=None);M.kasten(f,X[j]+.02,X[j+1]-.02,v0+.93,v0+1.02,-.02,.14,'balken',holz,fase=.01,quer=True)
        balkenwerk(M,f,b,v0,v1,X,0,holz=holz);
        for j in range(n):
            if j not in fi:M.balken(f.p(X[j],v0+1.0,0),f.p(X[j+1],v0+1.0,0),.13,.15,hoch=f.w,tint=holz)
        for j,sg in ((0,1),(n-1,-1)):a,c=(X[j],X[j+1]) if sg>0 else (X[j+1],X[j]);M.balken(f.p(a,v1-.2,0),f.p(c,v0+.25,0),.13,.14,hoch=f.w,tint=holz)
        for s_,u_,z in ((S,0,b),(N_,t,0)):
            g=F(s_.o,s_.u,s_.v);M.flaeche(g,Box(-w if u_==0 else 0,v0,t if u_==0 else t+w,v1),'putz',p,raster=1.5,off=M.off)
    w=vk*len(stw);f=B.ab(0,0,w);rid=gi
    # Giebel
    gp=Polygon([(0,tr),(b,tr),(b/2,tr+rid)]);gf=[Box(b/2-1.02,tr+.95,b/2-.08,tr+2.15),Box(b/2+.08,tr+.95,b/2+1.02,tr+2.15)];M.flaeche(f,gp.difference(unary_union(gf)),'putz',p,raster=1.,off=M.off)
    for sg in (-1,1):fenster(M,f,b/2+sg*.55,tr+.95,.94,1.2,tiefe=.02,spr=(2,3),bank=None)
    H=lambda x:tr+rid*(1-abs(x-b/2)/(b/2));M.balken(f.p(0,tr+.1,0),f.p(b,tr+.1,0),.2,.16,hoch=f.w,tint=holz);yk=tr+2.25
    for y in (tr+.88,yk):q=(1-(y-tr)/rid)*b/2;M.balken(f.p(b/2-q,y,0),f.p(b/2+q,y,0),.14,.15,hoch=f.w,tint=holz)
    for x in X:
        if H(x)>tr+.7:M.balken(f.p(x,tr+.18,0),f.p(x,min(H(x)-.05,yk if abs(x-b/2)<1.1 else 99),0),.15,.15,hoch=f.w,tint=holz)
    M.balken(f.p(b/2,yk,0),f.p(b/2,tr+rid-.1,0),.15,.15,hoch=f.w,tint=holz)
    for sg in (-1,1):M.balken(f.p(b/2+sg*b*.44,tr+.2,0),f.p(b/2+sg*1.15,yk-.1,0),.13,.14,hoch=f.w,tint=holz);M.balken(f.p(b/2,yk+.12,0),f.p(b/2+sg*.8,yk+1.0,0),.12,.14,hoch=f.w,tint=holz)
    # Seiten im Erdgeschoss, Rueckseite
    for s_ in (S,N_):M.flaeche(s_,Box(0,-.5,t,eg),'ziegel',(1,.95,.92),raster=1.5,off=M.off)
    for i,s_ in ((0,N_),(1,S)):
        if frei[i]:
            for x in np.arange(.1,t,1.35):M.balken(s_.p(x,eg,0),s_.p(x,tr,0),.15,.1,hoch=s_.w,tint=holz)
            for y in (eg+.1,(eg+tr)/2,tr-.1):M.balken(s_.p(0,y,0),s_.p(t,y,0),.16,.1,hoch=s_.w,tint=holz)
    M.flaeche(R,Polygon([(0,-.5),(b,-.5),(b,tr),(b/2,tr+rid),(0,tr)]),'putz',p*.95,raster=1.5,off=M.off)
    for x in X:M.balken(R.p(x,0,0),R.p(x,H(x)-.1,0),.15,.1,hoch=R.w,tint=holz)
    for y in (.1,1.5,eg,tr):M.balken(R.p(0,y,0),R.p(b,y,0),.16,.1,hoch=R.w,tint=holz)
    # Dach mit Ueberstand
    dl='pfannen' if r.random()<.5 else 'pfannen';dt=np.ones(3)*r.uniform(.85,1.15);sl=math.hypot(b/2,rid);a,h_=b/2/sl,rid/sl;vo=w+.42;hi=.3;us=.32 if any(frei) else .16
    for s_,u_ in ((N_,1),(S,-1)):
        vv=B.u*u_*a+B.v*h_;nn=np.cross(s_.u,vv);o=(B.p(0,tr,-t-hi) if u_>0 else B.p(b,tr,vo))-vv*us+nn*.10;L=t+hi+vo;g=dach(M,o,s_.u,vv,Box(0,0,L,sl+us),dl,dt)
        M.flaeche(g,Box(0,0,L,sl+us),'planken',(.7,.65,.6),raster=2.,w=-.1,rueck=True);xs=(L-.02) if u_>0 else 0;M.kasten(g,xs,xs+.045,-.02,sl+us,-.24,.035,'balken',holz*1.1,ohne='',teil=2);M.kasten(g,0,L,-.025,0,-.11,0,'balken',holz,ohne='V',quer=True)
    M.rohr([B.p(b/2,tr+rid+.16,vo),B.p(b/2,tr+rid+.16,-t-hi)],.14,dl,dt*.95);schornstein(M,B.p(b*.3,tr+rid*.62,-t*.6),1.7)
    # Laden im Erdgeschoss: Schild
    M.balken(B.p(b*.5 if abs(tu-b*.5)>1 else b*.06,eg-.5,0),B.p(b*.5 if abs(tu-b*.5)>1 else b*.06,eg-.5,.95),.05,.05,layer='eisen',tint=(.5,.5,.55));c=b*.5 if abs(tu-b*.5)>1 else b*.06;g=F(B.p(c,eg-1.2,.12),B.w,B.v);M.kasten(g,0,.74,0,.56,-.03,.03,'lack',laden,fase=.01)
def kate(M,B,b,t,tr,gi,farbe=(.92,.9,.84),laden=None,mini=False,**k):
    r=M.rng;S,N_,R=seiten(B,b,t);p=np.array(farbe)*1.2;M.off=tuple(r.random(2)*4);laden=[BLAU,GRUEN,BLAU,ROT][int(r.integers(4))] if laden is None else laden;tu=b*.5
    fe=[q for q in ((.13,.32,.70,.88) if b>9 else (.2,.8))];oe=[bogen(tu,.12,1.05,2.02)];fo=[bogen(b*q,.92,.86,1.12) for q in fe];lay='putz' if r.random()<.6 else 'putz_alt'
    M.flaeche(B,Box(0,-.5,b,tr+.2).difference(unary_union(oe+fo)),lay,p,raster=.9,off=M.off)
    for q in oe+fo:M.leibung(B,q,0,-.3,lay,p*.95)
    tuer(M,B,tu,.12,1.05,2.02,None,tiefe=.2,layer='lack',tint=laden,zwei=False)
    for q in fe:fenster(M,B,b*q,.92,.86,1.12,spr=(2,2),laden=laden)
    M.kasten(B,0,b,-.6,.3,-.05,.06,'feldstein',fase=.02,ohne='wv',teil=1.2)
    M.flaeche(R,Box(0,-.5,b,tr+.2),lay,p,raster=1.3,off=M.off)
    ho=tr+gi*.56;q=gi*.56/gi*t/2
    for s_ in (S,N_):
        pl=Polygon([(0,-.5),(t,-.5),(t,tr),(t-q,ho),(q,ho),(0,tr)]);wi=[bogen(t*.3,.95,.8,1.05),bogen(t*.7,.95,.8,1.05),bogen(t*.5,tr+.45,.8,1.0)]
        M.flaeche(s_,pl.difference(unary_union(wi)),lay,p,raster=1.,off=M.off)
        for x in (t*.3,t*.7):fenster(M,s_,x,.95,.8,1.05,spr=(2,2),laden=laden)
        fenster(M,s_,t*.5,tr+.45,.8,1.0,spr=(2,2))
        for z in wi:M.leibung(s_,z,0,-.3,lay,p*.95)
        M.kasten(s_,0,t,-.6,.3,-.05,.06,'feldstein',fase=.02,ohne='wv',teil=1.4)
    # Reetdach: dicke, weiche Haut mit Krueppelwalm
    ov,og,di=.6,.5,.34;sl=math.hypot(t/2,gi);a,h_=t/2/sl,gi/sl;rt=np.array([1.0,.98,.92])*r.uniform(.95,1.35);ws=(gi-(ho-tr))/h_;ei=(ws*a)*.92
    for s_,(o,u,w) in enumerate(((B.p(0,tr,0),B.u,B.w),(B.p(b,tr,-t),-B.u,-B.w))):
        vv=-w*a+B.v*h_;nn=np.cross(u,vv);g=F(o-vv*ov+nn*di,u,vv);yh=ov+(ho-tr)/h_;yo=ov+sl
        pl=Polygon([(-og,0),(b+og,0),(b+og,yh-.1),(b-ei,yo),(ei,yo),(-og,yh-.1)]);M.flaeche(g,pl,'balken',rt,raster=.55,off=tuple(r.random(2)*2))
        nr=8;prev=None
        for i in range(3):
            ang=math.pi/2*(i+1)/3;q_=lambda x,an:g.p(x,-math.sin(an)*.13,-(1-math.cos(an))*.13)
        M.quad(g.p(-og,-.06,-di+.02),g.p(b+og,-.06,-di+.02),g.p(b+og,0,0),g.p(-og,0,0),'balken',rt*.62,teil=.7);M.quad(g.p(b+og,.02,-di+.0),g.p(-og,.02,-di),g.p(-og,1.4,-di),g.p(b+og,1.4,-di),'balken',rt*.4)
        for x,sg in ((-og,1),(b+og,-1)):
            P=[g.p(x,0,-di),g.p(x,0,0),g.p(x,yh-.1,0),g.p(x,yh-.1,-di)];M.quad(*(P if sg>0 else P[::-1]),'balken',rt*.62,uv=[(0,0),(di,0),(di,-yh),(0,-yh)] if sg>0 else [(0,-yh),(di,-yh),(di,0),(0,0)],teil=.8)
    for s_,sg in ((S,1),(N_,-1)):
        x=b+og if sg>0 else -og;xi=b-ei if sg>0 else ei;e1=B.p(x,0,0);y0=tr+( (yh-.1-ov))*h_+di*a;w0=(yh-.1-ov)*a-di*h_;A=B.p(x,y0,-w0);C=B.p(x,y0,-t+w0);D=B.p(xi,tr+sl*h_+di*a+.02,-t/2)
        q=(A,C,D) if sg>0 else (C,A,D);u=ein(q[1]-q[0]);mi=(q[0]+q[1])/2;vv=ein(q[2]-mi);L=np.linalg.norm(q[1]-q[0]);hh=np.linalg.norm(q[2]-mi);g=F(q[0],u,vv);M.flaeche(g,Polygon([(0,-.1),(L,-.1),(L/2,hh)]),'balken',rt,raster=.55,off=tuple(r.random(2)*2));M.quad(g.p(0,-.14,-di),g.p(L,-.14,-di),g.p(L,-.1,0),g.p(0,-.1,0),'balken',rt*.62,teil=.8)
    y=tr+sl*h_+di*.55;M.rohr([B.p(ei-.15,y,-t/2),B.p(b*.33,y+.05,-t/2),B.p(b*.66,y+.04,-t/2),B.p(b-ei+.15,y,-t/2)],[.2,.27,.27,.2],'balken',rt*.55,n=10)
    for x in np.arange(ei+.3,b-ei,.55):
        for sg in (-1,1):M.balken(B.p(x,y-.32,-t/2+sg*.42),B.p(x+.05,y+.33,-t/2-sg*.05),.05,.05,tint=(.8,.75,.7),fase=0)
    schornstein(M,B.p(b*(.34 if r.random()<.5 else .66),tr+gi*.8,-t/2-.35),1.75,b=.7,t=.7,layer='ziegel')
def kirche(M,B,**k):
    # Turm vorn (Westen), Schiff dahinter
    b,h=8.2,25.;f=B.ab(-b/2,0,0);st='ziegel';tw=np.array([.95,.95,.97]);M.off=(1,2)
    S,N_,R=seiten(f,b,b)
    for i,s_ in enumerate((f,S,N_,R)):
        oe=[];ni=[]
        if i==0:oe=[bogen(b/2,.2,2.3,4.6,1.6,14)]
        for v in (8.,14.5):ni+=[bogen(b/2-1.6,v,1.0,4.6,.7,10),bogen(b/2,v,1.0,4.9,.7,10),bogen(b/2+1.6,v,1.0,4.6,.7,10)]
        sc=[bogen(b/2-1.15,20.4,1.5,3.6,1.0,10),bogen(b/2+1.15,20.4,1.5,3.6,1.0,10)]
        M.flaeche(s_,Box(0,-1,b,h).difference(unary_union(oe+ni+sc)),st,tw,raster=1.4,off=M.off)
        for p in ni:M.leibung(s_,p,0,-.22,st,tw*.95);M.flaeche(s_,p,'putz',(1.2,1.16,1.05),raster=1.5,w=-.22)
        for p in sc:M.leibung(s_,p,0,-.5,st,tw*.9);M.flaeche(s_,p,'planken',(.35,.33,.32),raster=1.5,w=-.5)
        for p in oe:M.leibung(s_,p,0,-.6,'quader',(1,1,1));tuer(M,s_,b/2,.2,2.3,4.6,1.6,tiefe=.6)
        for y in (6.6,13.4,19.6,h-.2):M.kasten(s_,-.12,b+.12,y-.18,y,-.1,.16,'quader',fase=.03,ohne='w',teil=3);M.kasten(s_,-.06,b+.06,y-.36,y-.18,-.1,.08,st,tw*.85,fase=.02,ohne='w',teil=3)
        for u0 in (0,b-1.0):M.kasten(s_,u0-(.18 if u0==0 else 0),u0+1.0+(.18 if u0 else 0),-1,18.8,-.1,.18,st,tw*.97,ohne='wv',teil=2)
        M.kasten(s_,-.25,b+.25,-1,1.1,-.1,.3,'feldstein',fase=.04,ohne='wv',teil=1.6)
        M.dreh(s_.p(b/2,18.0-.0,.0),[(1.02,0),(1.02,.14),(.9,.18),(.88,.1),(0,.1)],32,'kupfer',(.45,.6,.75),achse=s_.w)
        for a,l in ((.6,.55),(2.3,.8)):M.balken(s_.p(b/2,18.,.13),s_.p(b/2+math.sin(a)*l,18.+math.cos(a)*l,.13),.07,.03,hoch=s_.w,layer='eisen',tint=(5,3.6,1.2),fase=0)
        g=F(s_.p(0,h,0),s_.u,s_.v);M.flaeche(g,Polygon([(1.1,0),(b-1.1,0),(b/2,4.1)]),st,tw,raster=1.5);M.leibung(g,Polygon([(1.1,0),(b-1.1,0),(b/2,4.1)]),.0,-.5,'quader',aussen=True,teil=3)
    c=f.p(b/2,h,-b/2);n=8;pr=[(b/2*1.08,0),(b/2*.86,2.2),(b/2*.52,9.0),(b/2*.22,16.),(.06,21.5)];M.dreh(c,pr,n,'kupfer',(.9,.95,.95),glatt=False,umf=24,von=math.pi/8,bis=2*math.pi+math.pi/8)
    M.dreh(c+v3(0,21.4,0),[(.05,0),(.05,.6),(.28,.75),(.28,.95),(.05,1.1),(.04,2.6),(0,2.6)],10,'eisen',(4,3,1.2));g=F(c+v3(0,23.2,0),B.w,B.v);M.kasten(g,-.1,.8,.2,.55,-.015,.015,'eisen',(4,3,1.2))
    # Schiff
    b2,t2,tr,gi=12.5,21.,9.0,8.6;g=B.ab(-b2/2,0,-b+.3);S,N_,R=seiten(g,b2,t2)
    for s_ in (S,N_):
        fl=[(t2*(i+.5)/5,2.4,1.7,5.4,1.15) for i in range(5)];M.flaeche(s_,Box(0,-1,t2,tr).difference(unary_union([bogen(*x,10) for x in fl])),st,tw,raster=1.4,off=M.off)
        for x in fl:p=bogen(*x,10);M.leibung(s_,p,0,-.5,st,tw*.9);fenster(M,s_,*x,tiefe=.4,spr=(3,6),farbe=(.6,.6,.6));bogenring(M,s_,*x,st,tw*.85,breite=.35)
        for i in range(6):x=t2*i/5;M.kasten(s_,x-.4,x+.4,-1,6.6,0,1.05,st,tw,ohne='wv',teil=1.6);q=F(s_.p(x-.4,6.6,1.05),s_.u,ein(-s_.w*1.05+s_.v*1.2));M.flaeche(q,Box(-.03,-.1,.83,1.6),'pfannen',raster=1)
        M.kasten(s_,0,t2,-1,.9,-.05,.12,'feldstein',fase=.03,ohne='wv',teil=1.6);M.kasten(s_,0,t2,tr-.35,tr,-.05,.16,'quader',fase=.03,ohne='w',teil=3)
    M.flaeche(R,Polygon([(0,-1),(b2,-1),(b2,tr),(b2/2,tr+gi),(0,tr)]),st,tw,raster=1.6);M.flaeche(g,Polygon([(0,-1),(b2,-1),(b2,tr),(b2/2,tr+gi),(0,tr)]),st,tw,raster=1.8)
    sl=math.hypot(b2/2,gi);a,h_=b2/2/sl,gi/sl
    for s_,u_ in ((N_,1),(S,-1)):vv=g.u*u_*a+g.v*h_;o=(g.p(0,tr,-t2-.3) if u_>0 else g.p(b2,tr,.0))-vv*.45+np.cross(s_.u,vv)*.12;q=dach(M,o,s_.u,vv,Box(0,0,t2+.3,sl+.45),'pfannen',(1.1,1.05,1.05),raster=1.5);M.kasten(q,0,t2+.3,-.03,0,-.2,0,'balken',ohne='V',quer=True)
    M.rohr([g.p(b2/2,tr+gi+.2,0),g.p(b2/2,tr+gi+.2,-t2-.3)],.17,'pfannen')
def siederei(M,x0,x1,z0,z1,y0):
    # langer Holzbau, First in x-Richtung; Tor nach Westen und Sueden, Dampfhaube auf dem First
    L=x1-x0;T=z1-z0;B=F((x0,y0,z0),(0,0,1),(0,1,0));tr,gi=3.6,4.6;w=np.array([1.0,.95,.9]);S,N_,R=seiten(B,T,L);h=np.array([.75,.7,.66])
    giebel=Polygon([(0,.7),(T,.7),(T,tr),(T/2,tr+gi),(0,tr)]);tor=Box(T/2-1.7,-.1,T/2+1.7,3.0);lu=Box(T/2-.6,tr+1.0,T/2+.6,tr+2.3)
    M.flaeche(B,giebel.difference(unary_union([tor,lu])),'planken',w,raster=1.,off=(.3,.7));M.flaeche(R,giebel,'planken',w,raster=1.3);M.flaeche(B,lu,'planken',(.12,.11,.1),w=-.3,raster=2);M.leibung(B,lu,0,-.3,'balken')
    st=Box(4.2,-.1,8.2,2.9);M.flaeche(S,Box(0,.7,L,tr).difference(st),'planken',w,raster=1.1);fe=[1.6,4.4,7.2,10,12.8];M.flaeche(N_,Box(0,.7,L,tr).difference(unary_union([Box(x-.6,1.4,x+.6,2.5) for x in fe])),'planken',w,raster=1.1)
    for x in fe:fenster(M,N_,x,1.4,1.2,1.1,tiefe=.06,spr=(3,2),farbe=(.8,.75,.7),bank=None)
    for f,l,lo in ((B,T,[(T/2-1.7,T/2+1.7)]),(R,T,[]),(S,L,[(4.2,8.2)]),(N_,L,[])):
        c=0
        for a,b in lo+[(l,l)]:M.kasten(f,c,a,-.8,.72,-.3,.12,'feldstein',fase=.03,ohne='v',teil=1.2);c=b
        for x in np.linspace(0,l,max(2,round(l/2.4))+1):
            if any(a+.1<x<b-.1 for a,b in lo):continue
            M.balken(f.p(x,.7,.03),f.p(x,tr+(gi*(1-abs(x-T/2)/(T/2)) if l==T else 0),.03),.2,.12,hoch=f.w,tint=h)
        M.balken(f.p(0,tr,.04),f.p(l,tr,.04),.2,.14,hoch=f.w,tint=h)
        for a,b in lo:
            for x in (a,b):M.balken(f.p(x,-.1,.05),f.p(x,3.0,.05),.24,.2,hoch=f.w,tint=h)
            M.balken(f.p(a-.2,3.05,.05),f.p(b+.2,3.05,.05),.26,.22,hoch=f.w,tint=h)
    for x,u,sg in ((T/2-1.7,-1.55,-1),(T/2+1.7,1.55,1)): # offene Torfluegel
        g=F(B.p(x,-.02,.06),B.u*sg*.42+B.w*.9,B.v);M.kasten(g,0,1.62,0,2.95,-.04,.04,'planken',(.95,.85,.78),fase=.01,teil=1.2)
        for y in (.4,2.5):M.kasten(g,.05,1.58,y-.09,y+.09,.04,.08,'planken',(.8,.7,.65),quer=True)
    # innen: Boden, Siedepfanne auf Mauerwerk, Feuer
    M.quad(B.p(0,.02,0),B.p(T,.02,0),B.p(T,.02,-L),B.p(0,.02,-L),'quader',(.62,.60,.58),teil=1.6)
    for f in (S,N_):M.flaeche(f,Box(0,0,L,tr),'planken',w*.8,raster=1.6,w=-.1,rueck=True)
    M.flaeche(R,giebel,'planken',w*.8,raster=1.6,w=-.1,rueck=True);p=B.ab(T/2-2.6,0,-6.2);M.kasten(p,0,5.2,0,1.0,-6.2,0,'ziegel',(.75,.7,.68),teil=1.)
    M.kasten(p,-.1,5.3,1.0,1.42,-6.3,.1,'eisen',(.8,.8,.85),fase=.02,ohne='V',teil=1.5);M.quad(p.p(0,1.32,0),p.p(5.2,1.32,0),p.p(5.2,1.32,-6.2),p.p(0,1.32,-6.2),'putz',(1.2,1.2,1.15),extra=WASSER,teil=1.3)
    for x in (.9,2.6,4.3):o=bogen(x,.12,.8,.66,.34);M.flaeche(p,o,'putz',(1,.5,.2),w=.012,extra=FEUER,raster=2)
    M.kasten(B,1.1,1.9,0,1.05,-3.4,-1.2,'putz',(1,1,1),fase=.2,teil=.6);
    # Dach + Dampfhaube
    sl=math.hypot(T/2,gi);a,h_=T/2/sl,gi/sl;of=1.05
    for s_,u_ in ((N_,1),(S,-1)):
        vv=B.u*u_*a+B.v*h_;nn=np.cross(s_.u,vv);o=(B.p(0,tr,-L-.5) if u_>0 else B.p(T,tr,.6))-vv*.55+nn*.12;l=sl+.55-of/a*.5;q=dach(M,o,s_.u,vv,Box(0,0,L+1.1,l),'pfannen',(1.05,1,1),raster=1.1);M.flaeche(q,Box(0,0,L+1.1,l),'planken',(.7,.65,.6),raster=2.2,w=-.12,rueck=True)
        for x in (0,L+1.06):M.kasten(q,x,x+.05,-.02,l,-.25,.04,'balken',h,teil=2)
        M.kasten(q,0,L+1.1,-.03,0,-.13,0,'balken',h,ohne='V',quer=True)
    y=tr+gi-of/a*.5*h_+.05;ho=1.25
    for sg in (-1,1):
        f=F(B.p(T/2+sg*of*.62,y,0 if sg>0 else -L),-B.w if sg>0 else B.w,B.v)
        for i in range(5):
            for x in (.0,):M.kasten(f,1.2,L-1.2,.12+i*.22,.12+i*.22+.17,-.02+0*i,.03,'planken',w*.85,ohne='w',quer=True)
        for x in np.linspace(1.2,L-1.2,6):M.balken(f.p(x,-.25,0),f.p(x,ho,0),.14,.14,hoch=f.w,tint=h)
        vv=ein(B.u*(-sg)*1.0+B.v*.75);u=f.u;g=F(B.p(T/2+sg*(of*.62+.42),y+ho-.14,.0 if sg>0 else -L)+u*.7,u,vv);dach(M,g.o,g.u,g.v,Box(0,0,L-1.4,1.36),'pfannen',(1.05,1,1),raster=1.1);M.flaeche(g,Box(0,0,L-1.4,1.36),'planken',(.6,.55,.5),raster=2.5,w=-.07,rueck=True)
    M.rohr([B.p(T/2,y+ho+.72,-.7),B.p(T/2,y+ho+.72,-L+.7)],.14,'pfannen')
    schornstein(M,B.p(T*.24,tr+gi*.45,-L*.78),4.2,b=1.0,t=1.0,layer='ziegel')
