# Malt die beiden Bilderbogen: zeichen.png (Elementkacheln: R Symbol und Ordnungszahl, G leuchtendes Glas) und plakate.png (Plakate, Anzeigen, Bildschirme; Raster 8 x 8). Aufruf im Arbeitsordner, danach: node ktx.mjs auftrag_schild.json
import cv2,numpy as np,math,json,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import elemente as el
G=2048;Z=G//8;S=2                                 # S = Ueberabtastung
FELD=dict(kino=(0,0,2,3),helium=(2,0,2,3),magnesia=(4,0,2,3),sauerstoff=(6,0,2,3),carbon=(0,3,2,3),lithium=(2,3,2,3),games=(4,3,2,3),gold=(6,3,2,3),zeitung=(0,6,3,1),karte=(3,6,2,1),abfahrt=(5,6,1,1),strahlung=(6,6,1,1),handybox=(7,6,1,1),
 halt=(0,7,1,1),fahrplan=(1,7,1,1),code=(2,7,1,1),testbild=(3,7,1,1),welle=(4,7,1,1),schalen=(5,7,1,1),drogerie=(6,7,1,1),kasse=(7,7,1,1))
TON=dict(kino=(.55,.70,1.),helium=(1.,.5,.45),magnesia=(1.,.75,.5),sauerstoff=(.3,.7,1.),carbon=(.8,.85,.9),lithium=(1.,.3,.25),games=(.5,.4,1.),gold=(1.,.7,.25),zeitung=(1.,.95,.85),karte=(1.,.8,.55),abfahrt=(1.,.65,.2),strahlung=(1.,.8,.1),handybox=(.3,1.,.45),halt=(1.,.8,.2),fahrplan=(1.,.95,.9),code=(.3,1.,.6),testbild=(.7,.8,1.),welle=(.3,1.,.5),schalen=(.5,.7,1.),drogerie=(.4,1.,.8),kasse=(1.,.7,.3))
def F(n,g):return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/{n}.otf',max(6,round(g)))
def verlauf(b,h,a,c):t=np.linspace(0,1,h)[:,None,None];return Image.fromarray((np.array(a)*(1-t)+np.array(c)*t).repeat(b,1).astype(np.uint8))
def text(d,x,y,t,n,g,f,anker='mm',breit=None):
    fo=F(n,g)
    while breit and fo.getlength(t)>breit and g>8:g*=.96;fo=F(n,g)
    d.text((x,y),t,f,font=fo,anchor=anker)
def glanz(im,mal,r,f):                            # weiches Leuchten: mal(d) zeichnet auf eine Maske
    m=Image.new('L',im.size,0);mal(ImageDraw.Draw(m));w=m.filter(ImageFilter.GaussianBlur(r));a=np.asarray(im,np.float32)+np.asarray(w,np.float32)[...,None]/255*np.array(f,np.float32);return Image.fromarray(a.clip(0,255).astype(np.uint8))
def zahl(d,b,h,Zn,f=(255,255,255)):               # Elementfeld unten rechts
    s=b*.135;x,y=b*.93-s,h*.972-s;d.rounded_rectangle((x,y,x+s,y+s),s*.12,outline=f,width=max(2,round(s*.045)));text(d,x+s*.5,y+s*.57,el.SYMBOL[Zn-1],'Inter-Bold',s*.50,f);text(d,x+s*.14,y+s*.18,str(Zn),'Inter-Bold',s*.18,f,'lm')
def ballon(d,x,y,r,f):d.line([(x,y+r*1.1),(x+r*.12,y+r*2.0),(x-r*.10,y+r*3.0)],(230,230,240),max(2,int(r*.03)));d.ellipse((x-r,y-r*1.15,x+r,y+r*1.05),f);d.polygon([(x-r*.12,y+r*1.18),(x+r*.12,y+r*1.18),(x,y+r*1.0)],f);d.ellipse((x-r*.55,y-r*.75,x-r*.15,y-r*.25),tuple(min(255,int(v*1.0+70)) for v in f))
def male(n,b,h):
    im=Image.new('RGB',(b,h),(12,12,16));d=ImageDraw.Draw(im);u=b/512
    if n=='kino':
        im=verlauf(b,h,(16,18,52),(70,20,90));im=glanz(im,lambda q:q.ellipse((b*.16,h*.14,b*.84,h*.60),255),60*u,(150,150,230));d=ImageDraw.Draw(im);d.ellipse((b*.18,h*.155,b*.82,h*.585),(214,222,255))
        k=(20,16,34);d.polygon([(b*.28,h*.80),(b*.36,h*.50),(b*.50,h*.44),(b*.64,h*.50),(b*.72,h*.80)],k);d.ellipse((b*.41,h*.27,b*.59,h*.43),k);d.rectangle((b*.33,h*.265,b*.67,h*.285),k);d.rectangle((b*.40,h*.155,b*.60,h*.27),k);d.polygon([(b*.46,h*.375),(b*.36,h*.355),(b*.40,h*.385)],k);d.polygon([(b*.54,h*.375),(b*.64,h*.355),(b*.60,h*.385)],k);d.ellipse((b*.515,h*.322,b*.565,h*.352),outline=(230,190,90),width=int(5*u))
        for i,(s_,f) in enumerate((('He',(255,150,130)),('Ne',(255,90,50)),('Ar',(150,100,255)),('Kr',(170,215,255)),('Xe',(100,170,255)))):x=b*(.15+.175*i);d.rounded_rectangle((x-32*u,h*.655,x+32*u,h*.655+64*u),8*u,k,f,int(5*u));text(d,x,h*.655+33*u,s_,'Inter-Bold',30*u,f)
        text(d,b/2,h*.812,'DER EDELGAS-BARON','Inter-Black',50*u,(255,255,255),breit=b*.9);text(d,b/2,h*.862,'Er reagiert auf nichts.','Inter-Italic',30*u,(200,205,255));text(d,b/2,h*.935,'KINO KRYPTON · täglich 20:36 Uhr','Inter-Bold',24*u,(255,210,110),breit=b*.9)
    elif n=='helium':
        im=verlauf(b,h,(38,60,140),(240,130,120));d=ImageDraw.Draw(im)
        for x,y,r,f in ((.30,.30,78,(255,90,120)),(.66,.22,88,(255,190,90)),(.50,.46,70,(120,120,255)),(.80,.47,52,(90,220,200)),(.18,.52,48,(255,130,200))):ballon(d,b*x,h*y,r*u,f)
        text(d,b/2,h*.77,'HELIUM','Inter-Black',112*u,(255,255,255),breit=b*.88);text(d,b/2,h*.845,'leichter als Luft, brennt nicht','Inter-SemiBold',29*u,(255,240,235),breit=b*.88);text(d,b*.07,h*.935,'Ballonstand am Platz','Inter-Bold',25*u,(60,20,60),'lm');zahl(d,b,h,2)
    elif n=='magnesia':
        im=verlauf(b,h,(250,170,60),(200,60,30));d=ImageDraw.Draw(im);d.polygon([(0,h*.72),(b*.24,h*.22),(b*.38,h*.40),(b*.62,h*.08),(b,h*.60),(b,h*.72)],(92,40,40));d.polygon([(b*.62,h*.08),(b*.55,h*.175),(b*.63,h*.20),(b*.70,h*.16)],(255,245,235));d.polygon([(b*.24,h*.22),(b*.205,h*.295),(b*.27,h*.27)],(255,245,235))
        d.line([(b*.62,h*.08),(b*.50,h*.35),(b*.46,h*.72)],(255,240,200),int(4*u));k=(30,14,20);d.ellipse((b*.44,h*.335,b*.52,h*.385),k);d.line([(b*.48,h*.38),(b*.47,h*.50)],k,int(34*u));d.line([(b*.48,h*.40),(b*.56,h*.31)],k,int(14*u));d.line([(b*.48,h*.40),(b*.42,h*.33)],k,int(14*u));d.line([(b*.47,h*.49),(b*.54,h*.56),(b*.52,h*.63)],k,int(16*u));d.line([(b*.47,h*.49),(b*.41,h*.58)],k,int(16*u))
        text(d,b/2,h*.79,'FESTER GRIFF','Inter-Black',66*u,(255,255,255),breit=b*.88);text(d,b/2,h*.848,'mit Magnesia (Magnesiumcarbonat)','Inter-SemiBold',27*u,(255,235,215),breit=b*.88);text(d,b*.07,h*.935,'Kletterhalle Magnesium','Inter-Bold',25*u,(255,225,150),'lm');zahl(d,b,h,12)
    elif n=='sauerstoff':
        im=verlauf(b,h,(20,130,190),(6,18,60));d=ImageDraw.Draw(im);r=np.random.default_rng(3)
        for i in range(6):x=b*(.1+.16*i);d.polygon([(x,0),(x+b*.05,0),(x+b*.02,h*.6),(x-b*.22,h*.6)],(30+i,140,200))
        im=im.filter(ImageFilter.GaussianBlur(16*u));d=ImageDraw.Draw(im)
        for _ in range(46):x,y,q=r.uniform(.3,.72)*b,r.uniform(.04,.42)*h,r.uniform(4,26)*u;d.ellipse((x-q,y-q,x+q,y+q),outline=(200,240,255),width=max(2,int(q*.16)))
        k=(8,14,34);d.ellipse((b*.40,h*.44,b*.54,h*.53),k);d.rounded_rectangle((b*.30,h*.49,b*.66,h*.585),30*u,k);d.rounded_rectangle((b*.34,h*.455,b*.60,h*.50),18*u,(240,190,40));d.line([(b*.32,h*.55),(b*.14,h*.62),(b*.05,h*.60)],k,int(26*u));d.polygon([(b*.08,h*.56),(b*.0,h*.66),(b*.12,h*.63)],k);d.ellipse((b*.47,h*.465,b*.545,h*.505),(120,230,255))
        text(d,b/2,h*.775,'TIEF DURCHATMEN','Inter-Black',58*u,(255,255,255),breit=b*.88);text(d,b/2,h*.842,'Luft: 21 % Sauerstoff, 78 % Stickstoff','Inter-SemiBold',26*u,(190,235,255),breit=b*.88);text(d,b*.07,h*.935,'Tauchladen Sauerstoff','Inter-Bold',25*u,(255,220,110),'lm');zahl(d,b,h,8)
    elif n=='carbon':
        im=verlauf(b,h,(226,228,232),(150,156,168));d=ImageDraw.Draw(im)
        for i in range(-10,24):d.line([(i*40*u,0),(i*40*u+h*.6,h*.6)],(205,208,214),int(8*u))
        k=(22,24,30)
        for x in (.27,.73):d.ellipse((b*x-92*u,h*.40-92*u,b*x+92*u,h*.40+92*u),outline=k,width=int(13*u));[d.line([(b*x,h*.40),(b*x+88*u*math.cos(a),h*.40+88*u*math.sin(a))],(90,94,104),2) for a in np.linspace(0,6.28,17)]
        q=lambda x,y:(b*x,h*y);[d.line([q(*a),q(*c)],k,int(15*u)) for a,c in (((.27,.40),(.43,.40)),((.43,.40),(.37,.25)),((.27,.40),(.385,.29)),((.43,.40),(.655,.275)),((.385,.285),(.65,.255)),((.64,.235),(.73,.40)))];d.line([q(.33,.245),q(.42,.245)],(210,40,30),int(16*u));d.line([q(.64,.235),q(.70,.225),q(.725,.245)],(210,40,30),int(14*u))
        text(d,b/2,h*.635,'CARBON','Inter-Black',116*u,k,breit=b*.88);text(d,b/2,h*.73,'Fasern aus Kohlenstoff:','Inter-SemiBold',32*u,k);text(d,b/2,h*.785,'leicht und sehr steif','Inter-SemiBold',32*u,k);text(d,b*.07,h*.935,'Carbon Radsport','Inter-Bold',27*u,(180,30,20),'lm');zahl(d,b,h,6,k)
    elif n=='lithium':
        im=verlauf(b,h,(24,26,34),(110,10,26));im=glanz(im,lambda q:q.rounded_rectangle((b*.33,h*.16,b*.67,h*.56),24,fill=255),50*u,(150,30,40));d=ImageDraw.Draw(im);d.rounded_rectangle((b*.42,h*.125,b*.58,h*.17),10*u,(210,214,224));d.rounded_rectangle((b*.31,h*.155,b*.69,h*.57),30*u,(235,238,244));d.rounded_rectangle((b*.345,h*.18,b*.655,h*.55),20*u,(30,32,42))
        for i,f in enumerate(((255,60,70),(255,120,60),(255,190,60),(90,220,110))):y=h*(.475-.09*i);d.rounded_rectangle((b*.375,y,b*.625,y+h*.060),10*u,f)
        d.polygon([(b*.53,h*.24),(b*.42,h*.385),(b*.49,h*.385),(b*.465,h*.50),(b*.58,h*.345),(b*.51,h*.345)],(255,255,255))
        text(d,b/2,h*.66,'AKKU LEER?','Inter-Black',78*u,(255,255,255),breit=b*.88);text(d,b/2,h*.735,'Nicht in den Müll:','Inter-SemiBold',34*u,(255,205,205));text(d,b/2,h*.79,'Lithium kann man','Inter-SemiBold',34*u,(255,205,205));text(d,b/2,h*.840,'wieder verwenden','Inter-SemiBold',34*u,(255,205,205));text(d,b*.07,h*.935,'Rohstoffamt','Inter-Bold',27*u,(120,235,140),'lm');zahl(d,b,h,3)
    elif n=='games':
        im=verlauf(b,h,(10,8,40),(80,10,120));d=ImageDraw.Draw(im)
        for i in range(9):y=h*(.56-.30*(1-(i/8))**2.2*.0-.045*i+.0);d.line([(0,h*.36+i*i*3.2*u),(b,h*.36+i*i*3.2*u)],(60,190,255),2)
        for i in range(-9,10):d.line([(b/2+i*18*u,h*.36),(b/2+i*120*u,h*.62)],(60,190,255),2)
        im=glanz(im,lambda q:q.pieslice((b*.24,h*.10,b*.76,h*.62),180,360,fill=255),40*u,(200,60,120));d=ImageDraw.Draw(im);d.pieslice((b*.26,h*.115,b*.74,h*.60),180,360,(255,120,90))
        inv=['00100000100','00010001000','00111111100','01101110110','11111111111','10111111101','10100000101','00011011000'];p=15*u
        for j,z in enumerate(inv):[d.rectangle((b/2-5.5*p+i*p,h*.20+j*p,b/2-4.5*p+i*p-2,h*.20+(j+1)*p-2),(120,255,170)) for i,c in enumerate(z) if c=='1']
        text(d,b/2,h*.695,'GALLIUM','Inter-Black',96*u,(255,255,255),breit=b*.88);text(d,b/2,h*.788,'GAMES','Inter-Black',70*u,(90,215,255));text(d,b/2,h*.850,'Gallium steckt in jeder blauen LED','Inter-SemiBold',25*u,(225,200,255),breit=b*.88);zahl(d,b,h,31)
    elif n=='gold':
        im=verlauf(b,h,(30,22,14),(6,5,4));im=glanz(im,lambda q:q.ellipse((b*.24,h*.14,b*.76,h*.50),outline=255,width=60),40*u,(190,130,40));d=ImageDraw.Draw(im);d.ellipse((b*.24,h*.18,b*.76,h*.53),outline=(255,196,84),width=int(34*u));d.arc((b*.26,h*.193,b*.74,h*.517),200,300,(255,240,190),int(8*u));q=[(b*.5,h*.215),(b*.39,h*.135),(b*.43,h*.095),(b*.57,h*.095),(b*.61,h*.135)];d.polygon(q,(200,235,255));[d.line([q[0],p],(120,170,200),2) for p in q[1:]];d.line([q[1],q[4]],(120,170,200),2)
        text(d,b/2,h*.655,'AURUM','Inter-Medium',104*u,(255,206,110),breit=b*.84);text(d,b/2,h*.745,'Gold rostet nicht','Inter-Light',38*u,(250,236,210));text(d,b*.07,h*.935,'Juwelier Aurum','Inter-SemiBold',26*u,(255,206,110),'lm');zahl(d,b,h,79,(255,206,110))
    elif n=='zeitung':
        d.rectangle((0,0,b,h),(236,232,220));k=(24,22,20);u=h/256;text(d,b/2,h*.13,'NEONSTÄDTER NACHTBLATT','Inter-Black',34*u,k,breit=b*.9);d.line([(b*.03,h*.23),(b*.97,h*.23)],k,3);text(d,b*.03,h*.37,'Tafel hängt schief!','Inter-Black',50*u,k,'lm');text(d,b*.03,h*.53,'Baron: „Es gibt gar keine Ordnung!“','Inter-SemiBold',26*u,k,'lm');r=np.random.default_rng(2)
        for s in range(3):[d.line([(b*(.03+.22*s),h*(.66+.055*i)),(b*(.03+.22*s+r.uniform(.14,.20)),h*(.66+.055*i))],(120,116,108),int(4*u)) for i in range(6)]
        d.rectangle((b*.70,h*.30,b*.97,h*.95),(60,58,56));[d.rectangle((b*(.72+.045*(i%5))+(i*7%5)*2,h*(.38+.13*(i//5))+(i*5%7)*2,b*(.755+.045*(i%5))+(i*7%5)*2,h*(.47+.13*(i//5))+(i*5%7)*2),((210,206,196) if i%3 else (150,146,140))) for i in range(19) if i not in(6,7,8)]
    elif n=='karte':
        d.rectangle((0,0,b,h),(28,20,16));u=h/256;text(d,b/2,h*.14,'CAFÉ XENON','Inter-Black',38*u,(120,190,255))
        for i,(a,c) in enumerate((('Kakao mit Sahne','2,80'),('Zimtschnecke','1,90'),('Limo „Leuchtgas“','2,40'),('Suppe des Tages','4,50'),('Nachtwaffel','3,20'))):y=h*(.32+.135*i);text(d,b*.05,y,a,'Inter-Medium',25*u,(255,232,200),'lm');text(d,b*.95,y,c,'Inter-Bold',25*u,(255,196,96),'rm')
    elif n=='abfahrt':
        d.rectangle((0,0,b,h),(8,8,8));u=b/256;text(d,b*.06,h*.12,'LINIE 7','Inter-Black',30*u,(255,170,40),'lm')
        for i,(a,c) in enumerate((('Funkenstadt','3 min'),('Salzhafen','18 min'),('Glutheim','33 min'),('Ringbahn','fern'))):y=h*(.32+.17*i);text(d,b*.06,y,a,'Inter-SemiBold',24*u,(255,160,30),'lm');text(d,b*.95,y,c,'Inter-SemiBold',20*u,(255,160,30),'rm')
    elif n=='strahlung':
        d.rectangle((0,0,b,h),(250,196,20));c=b/2;R=b*.40;k=(18,16,14);[d.pieslice((c-R,h*.44-R,c+R,h*.44+R),a,a+60,k) for a in (240,0,120)];d.ellipse((c-R*.30,h*.44-R*.30,c+R*.30,h*.44+R*.30),(250,196,20));d.ellipse((c-R*.20,h*.44-R*.20,c+R*.20,h*.44+R*.20),k);text(d,c,h*.92,'VORSICHT','Inter-Black',b*.115,k)
    elif n=='handybox':
        im=verlauf(b,h,(10,90,50),(4,40,30));d=ImageDraw.Draw(im);d.rounded_rectangle((b*.36,h*.10,b*.64,h*.56),b*.03,(230,240,235));d.rectangle((b*.385,h*.15,b*.615,h*.49),(20,40,34));text(d,b/2,h*.32,'Au Cu','Inter-Bold',b*.075,(255,205,90));text(d,b/2,h*.41,'Nd Ta','Inter-Bold',b*.075,(150,215,255));text(d,b/2,h*.70,'ALTE HANDYS','Inter-Black',b*.115,(255,255,255));text(d,b/2,h*.84,'sind Schatzkisten','Inter-SemiBold',b*.088,(150,255,190))
    elif n=='halt':
        d.rectangle((0,0,b,h),(240,190,30));g=(0,96,50);d.ellipse((b*.12,h*.12,b*.88,h*.88),(250,214,50),g,int(b*.075));text(d,b/2,h*.52,'H','Inter-Black',b*.52,g)
    elif n=='fahrplan':
        d.rectangle((0,0,b,h),(238,236,228));k=(20,24,30);d.rectangle((0,0,b,h*.17),(0,96,50));text(d,b*.06,h*.085,'7  Neonstadt Mitte','Inter-Bold',b*.082,(255,255,255),'lm');[text(d,b*.06,h*(.25+.062*i),f'{6+i:02d}','Inter-Bold',b*.055,k,'lm') for i in range(12)];[text(d,b*(.22+.18*j),h*(.25+.062*i),f'{(3+15*j+i*2)%60:02d}','Inter-Regular',b*.055,k,'lm') for i in range(12) for j in range(4)]
    elif n=='code':
        d.rectangle((0,0,b,h),(4,16,12));r=np.random.default_rng(5);[d.rectangle((b*(.06+.05*int(e)),h*(.07+.06*i),b*(.06+.05*int(e)+r.uniform(.12,.55)),h*(.07+.06*i)+b*.022),((90,255,160),(90,190,255),(255,190,90))[int(r.integers(3))]) for i in range(15) for e in [r.integers(0,5)]]
    elif n=='testbild':
        for i,f in enumerate(((230,230,230),(230,220,30),(30,215,225),(30,205,50),(220,40,210),(215,30,30),(30,40,210))):d.rectangle((b*i/7,0,b*(i+1)/7,h*.70),f)
        d.rectangle((0,h*.70,b,h),(16,16,20));text(d,b/2,h*.85,'KANAL 10','Inter-Black',b*.13,(255,120,50))
    elif n=='welle':
        d.rectangle((0,0,b,h),(3,14,8));[d.line([(b*i/8,0),(b*i/8,h)],(14,60,34),2) for i in range(9)];[d.line([(0,h*i/8),(b,h*i/8)],(14,60,34),2) for i in range(9)];P=[(b*x,h*(.5-.33*math.sin(x*17)*math.exp(-((x-.5)*2.6)**2))) for x in np.linspace(0,1,160)];im=glanz(im,lambda q:q.line(P,255,int(b*.03)),b*.02,(40,190,90));d=ImageDraw.Draw(im);d.line(P,(170,255,190),int(b*.013))
    elif n=='schalen':
        d.rectangle((0,0,b,h),(6,10,26));c=b/2;[d.ellipse((c-R*b,h/2-R*b,c+R*b,h/2+R*b),outline=(90,160,255),width=int(b*.01)) for R in (.16,.29,.42)];d.ellipse((c-b*.05,h/2-b*.05,c+b*.05,h/2+b*.05),(255,80,60));[d.ellipse((c+R*b*math.cos(a)-b*.02,h/2+R*b*math.sin(a)-b*.02,c+R*b*math.cos(a)+b*.02,h/2+R*b*math.sin(a)+b*.02),(120,255,200)) for R,m in ((.16,2),(.29,8),(.42,1)) for a in np.linspace(.4,.4+2*math.pi,m,endpoint=False)]
    elif n=='drogerie':
        im=verlauf(b,h,(200,255,240),(90,205,190));d=ImageDraw.Draw(im);k=(0,74,70);d.rounded_rectangle((b*.16,h*.20,b*.84,h*.38),b*.05,(255,255,255));d.rectangle((b*.70,h*.22,b*.86,h*.36),(230,40,60));text(d,b*.43,h*.29,'FLUORID','Inter-Black',b*.095,k);text(d,b/2,h*.56,'schützt','Inter-Bold',b*.12,k);text(d,b/2,h*.70,'den Schmelz','Inter-Bold',b*.12,k);text(d,b/2,h*.88,'Drogerie','Inter-SemiBold',b*.085,(255,255,255))
    elif n=='kasse':
        d.rectangle((0,0,b,h),(20,10,6));text(d,b/2,h*.36,'36','Inter-Black',b*.46,(255,150,40));text(d,b/2,h*.76,'HEUTE GEÖFFNET','Inter-Bold',b*.095,(255,190,90))
    return im
def kachelbogen():
    k=el;Q=170*2;aus=np.zeros((G,G,3),np.uint8);B=G/12;x_,y_=np.meshgrid((np.arange(Q)+.5)/Q,(np.arange(Q)+.5)/Q);r_=.09;dx=np.maximum(np.abs(x_-.5)-(.455-r_),0);dy=np.maximum(np.abs(y_-.5)-(.455-r_),0);ab=r_-np.hypot(dx,dy)-np.minimum(0,np.maximum(np.abs(x_-.5),np.abs(y_-.5))-(.455-r_))*0;innen=np.minimum(np.minimum(x_,1-x_),np.minimum(y_,1-y_))-.045;m=np.clip(ab*Q,0,1);glas=m*(.46+.54*np.exp(-np.clip(innen,0,1)/.055)+.16*(1-y_))
    for Z_ in range(1,119):
        im=Image.new('L',(Q,Q),0);d=ImageDraw.Draw(im);s=k.SYMBOL[Z_-1];text(d,Q*.5,Q*.585,s,'Inter-Bold',Q*(.56 if len(s)<2 else .50),255);text(d,Q*.115,Q*.155,str(Z_),'Inter-Bold',Q*.165,255,'lm');a=np.asarray(im,np.float32)/255;i=(Z_-1)%12;j=(Z_-1)//12;x0,x1,y0,y1=[round(v*B) for v in (i,i+1,j,j+1)];z=np.dstack([a*0,glas,a])*255   # BGR: R Symbol, G Glas
        aus[y0:y1,x0:x1]=cv2.resize(z.clip(0,255).astype(np.uint8),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    return aus
if __name__=='__main__':
    os.makedirs('roh_schild',exist_ok=True);cv2.imwrite('roh_schild/zeichen.png',kachelbogen());B_=Image.new('RGB',(G,G))
    for n,(x,y,b,h) in FELD.items():B_.paste(male(n,b*Z*S,h*Z*S).resize((b*Z,h*Z),Image.LANCZOS),(x*Z,y*Z))
    B_.save('roh_schild/plakate.png');json.dump([dict(ein='roh_schild/zeichen.png',aus='ktx/schild/zeichen.ktx2',art='daten',q=170),dict(ein='roh_schild/plakate.png',aus='ktx/schild/plakate.ktx2',art='farbe',q=170),dict(ein='roh_schild/schein.png',aus='ktx/schild/schein.ktx2',art='daten',q=150)],open('auftrag_schild.json','w'))
