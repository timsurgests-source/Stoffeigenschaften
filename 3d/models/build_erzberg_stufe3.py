"""Blender 4.3: blender -b -t 2 -P build_erzberg_stufe3.py -- ./out rostor
IDs: rostor kupferon erzgon zinkaron alumax schlackor thermion aurixion. Die GLBs enthalten die Animationen."""
import bpy, sys, os, struct, json, random
from math import *
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.')
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(67)
def rgb(c):
    if type(c)==str: c=int(c,16)
    if type(c)==int: return V((c>>16,(c>>8)&255,c&255))
    return V(c)
def tint(c,m):return rgb(c)*m
def mix(a,b,t):return rgb(a).lerp(rgb(b),min(1,max(0,t)))
def unit(x):return V(x).normalized()
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
bone={}
def part(name,parent='Root',pivot=(0,0,0)):
    global cur
    if name not in bone:bone[name]=dict(parent=parent,pivot=V(pivot),v=[],faces=[],color=[],kind=[])
    cur=bone[name]
part('Root',None)
def grid(rows,c,k=0,reverse=False,closed=False,paint=None):
    v=cur['v'];start=len(v);n=len(rows[0]);m=len(rows)
    for j,row in enumerate(rows):
        for i,p in enumerate(row):
            a=start+j*n+i
            v.append(V(p))
            if paint: col=paint(rgb(c),V(p),i*tau/n,j/max(1,m-1),j)
            else: col=rgb(c)
            cur['kind'].append(k);cur['color'].append(col)
            if closed or j<m-1:
                b=start+j*n+(i+1)%n;d=start+((j+1)%m)*n+i;e=start+((j+1)%m)*n+(i+1)%n
                cur['faces'].append((a,d,e,b) if reverse else (a,b,e,d))
def powS(x,p):return copysign(abs(x)**p,x)
def rot(rx=0,ry=0,rz=0):return Euler((rx,ry,rz),'XYZ').to_matrix()
def loft(c,lines,n=20,k=0,power=1,fn=None,paint=None,cap=True):
    # station = height, half-width, depth, centre x, centre z
    rows=[]
    for j,s in enumerate(lines):
        y,w,d,x,z=(list(s)+[0,0])[:5]
        row=[]
        for i in range(n):
            a=tau*i/n
            p=V((x+w*powS(sin(a),power),y,z+d*powS(cos(a),power)))
            row.append(fn(p,a,j) if fn else p)
        rows.append(row)
    grid(rows,c,k,lines[0][0]>lines[-1][0],paint=paint)
    if cap:
        b=len(cur['v'])-len(rows)*n;e=len(cur['v'])-n
        bot=tuple(range(b+n-1,b-1,-1));top=tuple(range(e,e+n))
        # increasing theta around Y gives upward facing normal
        cur['faces'].extend((bot,top) if lines[-1][0]>lines[0][0] else (bot[::-1],top[::-1]))
def oval(c,p,r,k=0,n=12,m=7,R=None,paint=None):
    if isinstance(r,(int,float)):r=(r,r,r)
    w,h,d=r
    loft(c,[(sin(a)*h,cos(a)*w,cos(a)*d) for a in ((i/m-.5)*3.11 for i in range(m+1))],n,k,fn=lambda q,a,j:(R@q if R else q)+V(p),paint=paint)
def softbox(c,p,r,b=5,k=0,R=None,power=.3,n=16):
    x,y,z=r;b=min(b,x*.96,y*.94,z*.96)
    rings=[(-y,x-b,z-b),(-y+b*.36,x-b*.22,z-b*.22),(-y+b,x,z),(y-b,x,z),(y-b*.36,x-b*.22,z-b*.22),(y,x-b,z-b)]
    loft(c,rings,n,k,power,lambda q,a,j:(R@q if R else q)+V(p),lambda col,p,a,t,j:col*(1.09 if j==4 else .92 if j==1 else 1))
def spline(path,sub=3):
    if sub==1:return [V(p) for p in path]
    pts=[V(path[0])]+list(map(V,path))+[V(path[-1])]
    def at(a,b,c,d,t):return b+(.5*t)*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))
    return [at(*pts[j:j+4],i/sub) for j in range(len(path)-1) for i in range(sub)]+[pts[-1]]
def tube(c,path,r=3,k=0,n=7,sub=2,side=None,thin=1,loop=False,paint=None):
    # Optional fourth coordinate controls width along the spline.
    v=spline(path,sub);rows=[];u=V(side) if side else None
    for i,p in enumerate(v):
        t=(v[(i+1)%len(v) if loop else min(len(v)-1,i+1)].xyz-v[i-1 if loop or i else 0].xyz).normalized()
        if u is None or abs(t.dot(u))>.999:u=X if abs(t.x)<.8 else Y
        u=(u-t.dot(u)*t).normalized();b=u.cross(t)
        thick=p[3] if len(p)>3 else r
        rows.append([p.xyz+thick*(u*sin(a*tau/n)+b*(thin*cos(a*tau/n))) for a in range(n)])
    grid(rows,c,k,closed=loop,paint=paint)
    if not loop and r>1:
        end=len(cur['v']);start=end-len(rows)*n
        cur['faces'].extend([tuple(range(start+n-1,start-1,-1)),tuple(range(end-n,end))])
species=sys.argv[sys.argv.index('--')+2]
part('Float')
white='f1fdff'; ink='111537'
def ball(c,p,r,k=0,A=None,shade=None):
    oval(c,p,r,k,32,20,A,shade)
def grad(low,high):
    return lambda c,p,a,t,j:mix(low,high,t)
def sweep(c,pts,k=0,thin=1,shade=None,side=Z):
    tube(c,pts,1,k,10,4,side,thin,paint=shade)
def eyes(parent,x,y,z,angle,iris,size=1):
    for s in [-1,1]:
        O=V((s*x,y,z));A=rot(0,s*angle,-s*.075)
        part('Eye'+str(s),parent,O)
        def lens(c,x,y,z,w,h,d,k=7):
            oval(c,O+A@V((x,y,z))*size,(w*size,h*size,d*size),k,18,12,A)
        lens('131334',0,4,0,74,95,31)
        lens('f4fcff',0,-2,6,69,89,29)
        lens('162148',-7*s,1,16,61,85,27)
        lens(iris,-7*s,-10,23,56,71,24)
        lens('091331',-8*s,15,32,48,62,21)
        lens('ffffff',-8*s-19,44,52,19,22,6,6)
        lens('c4ffff',-8*s+22,-28,46,9,10,5,6)
    part(parent)
def smile(y,z,w=70):
    sweep('401a3c',[(-w,y+20,z-6,3),(-w*.54,y-4,z,8),(0,y-11,z,9),(w*.54,y-4,z,8),(w,y+20,z-6,3)],7)
def pearl(c,p,r,k=0,M=None):
    oval(c,p,r,k,14,9,M)
def band(c,p,u,v,r,k=0,n=36):
    tube(c,[V(p)+u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)],r,k,8,1,None,1,True)
def bead(c,p,r,k=6):oval(c,p,r,k,8,5)
def cheeks(x,y,z,a,c='ff93a1'):
    for s in (-1,1):
        pearl(c,(x*s,y,z),(46,21,13),7,rot(0,a*s))
        for j in (-1,1):
            bead('fff5eb',(s*(x+j*12),y+5,z+13-j*12*sin(a)),5)
def glint(p,r):
    for a in [0,pi/2]:
        oval('ffffff',p,(r*.18,r,r*.18),6,6,6,rot(0,0,a))
def limb(s,c,x,y,z,r,tag='Arm'):
    part(tag+str(s),'Float',(s*x,y,z))
    tube(c,[(s*x,y,z,r*.72),(s*(x+47),y-44,z+28,r),(s*(x+71),y-86,z+54,r*.8)],1,0,12,3,Z)
    pearl(c,(s*(x+71),y-86,z+54),(r*.85,r*.9,r*.83))
    part('Float')
def foot(s,c,x,y,z,w=82):
    part('Foot'+str(s),'Float',(s*x,y,z))
    oval(c,(s*x,-351,z),(w,60,w*1.35),3,18,10,rot(0,s*.17))
    part('Float')

gold='ffb41b';cyan='68ecff';pink='ff8e93';rust='aa4926'
def face(x,y,z,angle,iris,mouth,blush,size=.97):
    eyes('Float',x,y,z,angle,iris,size)
    if mouth:smile(*mouth)
    if blush:cheeks(*blush)
def arms(c,x,y,z=4,r=57):
    for s in (-1,1):limb(s,c,x,y,z,r)
def boots(c,x,z=45,w=80):
    for s in (-1,1):foot(s,c,x,-272,z,w)
def flame(y,r):
    part('Flame','Float',(0,y,0))
    for j in [0,1]:
        pts=[(x*r*(1-.45*j),y+h*r*(1-.35*j),j*r*.63,w*r*(1-.56*j)) for x,h,w in [(0,-.31,.45),(-.12,.42,1),(.12,1.1,.69),(.19,1.62,.39),(-.27,2.52,.012)]]
        sweep(gold,pts,6,.86,grad('ff7822','ee1a21') if not j else grad('fff7ad','ffb009'))
    part('Float')
def streak(x,y,z,r):
    oval(white,(x,y,z),(r*.44,r,r*.18),6,14,9,rot(-.39,-.56,-.63))
def sparks(color):
    for s in (-1,1):
        part('Spark'+str(s),'Float',(s*330,244,20))
        for x,y,r in [(330,244,20),(294,314,12),(379,273,8)]:
            pearl(color,(s*x,y,20),(r*.72,r*1.5,r*.8),6,rot(0,0,-s*.4))
        part('Float')
silver='cce2f2';patina='38d5b3'
def rostor():
    loft(rust,[(-317,263,211),(-285,351,270),(-161,374,297),(60,340,289),(190,267,223),(254,153,119),(267,1,1)],32,paint=grad('762822','d96938'))
    face(116,17,280,.29,'ff973d',(-90,304,68),(203,-77,246,.55,'ffb077'))
    arms('b54326',328,-96);boots('692831',147)
    for s in [-1,1]:
        for x,y,z,r in [(242,97,187,39),(203,141,196,16),(118,-223,274,33),(174,-249,242,14),(292,-170,181,23)]:
            pearl('913622',(s*x,y,z),(r,r*.83,12),0,rot(0,s*.65))
        part('Flake'+str(s),'Float',(s*276,180,0))
        for j in range(3):
            softbox(['dd612d','94372c','f59146'][j],(s*(277+j*49),187-j*j*16,24),(26-j*5,31-j*5,15),6,0,rot(.2,.3,s*(j+.4)),.45,7)
        part('Float')
def kupferon():
    ball('df713f',(0,0,0),(348,331,265),4,shade=grad('a83f25','ffb889'))
    band('f28f52',(0,0,153),X*278,Y*267,21,3)
    face(114,25,253,.28,'267964',(-90,262,64),(192,-73,215,.46,'ffd7a3'))
    boots('954123',120);arms('cb5c32',309,-90)
    for s in [-1,1]:
        sweep(patina,[(s*171,176,184,9),(s*214,182,154,21),(s*260,128,144,11)],3)
        part('Coil'+str(s),'Float',(s*259,171,-36))
        path=[]
        for j in range(45):
            t=j*.218;r=112-j*1.95
            path.append((s*(345+r*sin(t)),272-r*cos(t),-36+j*2))
        tube('f68c4e',path,21,4,10,1)
        pearl(patina,path[-1],31,3)
        part('Float')
def erzgon():
    loft('75635a',[(-320,310,211),(-265,374,265),(59,415,297,-27),(212,296,233,-43),(310,91,111,-66)],10,power=.46,paint=grad('3e3135','806861'))
    face(120,-12,292,.13,'e5a331',(-131,295,58),None,.91)
    boots('44363a',161)
    for s in [-1,1]:
        for x,y,z,r in [(238,89,259,53),(279,49,256,26),(186,-191,269,41)]:
            softbox(gold,(s*x,y,z),(r,r*.82,23),6,4,rot(.19,s*.31,s*.6),.83,4)
        part('Ore'+str(s),'Float',(s*314,20,-28))
        for j in range(3):
            x=s*(302+58*j);y=329-j*88
            loft(gold,[(-82,58,66,s*288,-40),(y-90,61,65,x,-48),(y,1,1,x+s*24,-47)],6,4,paint=grad('a3611e','ffed87'))
        glint((s*359,211,27),37)
        part('Float')
def zinkaron():
    # Bevelled hexagonal prism, axis along Z.
    loft(silver,[(-202,330,330),(-167,392,392),(167,392,392),(202,330,330)],6,4,fn=lambda p,a,j:rot(pi/2)@p,paint=grad('607897','d6e5f7'))
    face(111,22,207,.0,'385fbb',(-95,213,64),(203,-78,206,0,'92b6ff'))
    for s in [-1,1]:
        for y in [-148,146]:
            pearl('536d91',(s*225,y,203),(21,21,8),3)
            softbox(white,(s*225,y,212),(15,3,2),1,3,rot(0,0,.7))
        part('Bolt'+str(s),'Float',(s*332,0,0))
        for x,r,w in [(343,70,78),(398,109,32),(431,65,21)]:
            loft('748eae' if x!=398 else silver,[(-w,r,r),(w,r,r)],6,4,fn=lambda p,a,j:rot(0,0,pi/2)@p+X*x*s)
        part('Float')
    for s in [-1,1]:
        tube('8ca6c8',[(0,192,209),(s*170,288,191)],6,3)
    tube('96b5d2',[(0,192,205),(0,362,202)],6,3)
def alumax():
    loft(silver,[(-326,229,229),(-296,255,255),(-252,273,273),(241,273,273),(312,236,236),(338,242,242)],40,4,paint=grad('8aa3b8','f6ffff'))
    for y in [-316,340]:band('eafcff',(0,y,0),X*240,Z*240,19,4)
    oval('8196ad',(0,339,0),(228,9,228),3,36)
    face(98,38,260,.36,'1f8cb4',(-81,273,62),(171,-63,215,.68,pink),.9)
    boots('607e99',116,36,72)
    for s in [-1,1]:
        softbox(white,(s*231,15,145),(12,224,7),7,6,rot(0,s*1.0))
        part('Fin'+str(s),'Float',(s*242,0,-38))
        for j in range(3):
            softbox(['f3feff','a5c7e4','779abc'][j],(s*(348-j*18),40-j*62,-40),(133-j*12,32,28),16,4,rot(0,0,s*.38))
    part('Tab','Float',(0,356,38))
    band('e8faff',(0,370,-58),X*62,Z*103,22,4)
    pearl('9bb8d1',(0,359,51),(40,22,40),4)
def schlackor():
    ball('564062',(0,-42,0),(358,292,294),3,shade=grad('291e3c','695077'))
    for x,y,r in [(-252,-148,142),(263,-141,133),(-128,92,139),(78,124,145)]:
        ball('483651',(x,y,-44),(r,r,r),3,shade=grad('2e2339','786288'))
    face(109,18,278,.28,'ff7420',(-91,299,65),None,.91)
    boots('382741',136)
    for s in [-1,1]:
        part('Melt'+str(s),'Float',(s*206,-111,223))
        sweep('ff8326',[(s*90,-161,263,5),(s*181,-142,240,14),(s*218,-85,233,12),(s*269,-63,201,4)],6)
        for j in range(2):
            pearl('ffad34',(s*(283+j*44),106+j*64,62),24-j*10,6)
        part('Float')
    for x,y,z,r in [(-88,158,205,31),(6,175,194,44),(87,146,209,23)]:
        pearl('382941',(x,y,z),(r,r*.65,12),0,rot(-.64))
def thermion():
    loft('bd673b',[(-328,190,190),(-305,227,227),(126,316,316),(167,311,311)],36,paint=grad('73233b','ea5834'))
    for y,r in [(-278,234),(112,311),(155,321)]:band('773840',(0,y,0),X*r,Z*r,18,3)
    oval('ff9218',(0,161,0),(329,55,329),6,34)
    face(100,-46,258,.37,'ff792c',(-160,255,54),(171,-137,195,.73,'ffad70'),.85)
    arms('e48b36',267,-99);boots('9c4031',112)
    part('Burst','Float',(0,181,0))
    for j in range(-2,3):
        x=j*110
        sweep('ffbc12',[(x*.48,168,0,78),(x*.71,270-abs(j)*23,0,62),(x*1.32,508-abs(j)*91,0,2)],6,.8,grad('ff521b','fff28a'))
    glint((0,266,82),82);sparks('ffe343')
def aurixion():
    ball(gold,(0,0,0),(287,319,265),4,shade=grad('e38006','fff6ad'))
    face(102,40,246,.34,'8a3c75',(-60,271,57),(174,-44,211,.62,'ff995b'),.89)
    band('ffe994',(0,-187,193),X*75,Y*76,15,4)
    pearl('9c4dcc',(0,-187,202),(60,64,32),4)
    glint((-14,-166,235),27)
    for s in [-1,1]:
        part('Wing'+str(s),'Float',(s*194,-125,-64))
        for j in range(4):
            x=573-j*23
            sweep(gold,[(s*117,-238,-84,34),(s*328,-112-j*41,-69+j*36,101-j*11),(s*(x-76),84-j*103,-58+j*34,74-j*9),(s*x,303-j*135,-35+j*35,2)],4,.59,grad('bf5110',['fff6bf','ffbf28','fffbd4','ff9c12'][j]))
        glint((s*423,35,51),42)
    part('Crown','Float',(0,267,0))
    band('ffb309',(0,273,0),X*193,Z*184,27,4)
    for j in range(8):
        v=X*sin(j*pi/4)+Z*cos(j*pi/4)
        loft(gold,[(264,84,86),(320,76,71),(468-j%2*71,2,2)],6,4,fn=lambda p,a,i:p+v*(156+49*i),paint=grad('ea8314','fff596'))
        pearl('bf42aa' if not j%2 else white,v*254+Y*(468-j%2*71),24,4)
    glint((0,463,277),47)
builders=(rostor,kupferon,erzgon,zinkaron,alumax,schlackor,thermion,aurixion)
{f.__name__:f for f in builders}[species]()
part('Float')
for s in (-1,1):
    tag=str(s)
    part('Crest'+tag,'Float',(s*220,155,0))
    def blade(pts,lo,hi,k=4):
        sweep(hi,[(s*x,y,z,r) for x,y,z,r in pts],k,.74,grad(lo,hi))
    if species=='rostor':
        blade([(145,98,-5,121),(318,181,0,98),(483,379,0,2)],'641f22','e65c26',0)
        blade([(210,66,33,81),(361,92,42,58),(457,145,45,2)],'722128','f28742',0)
        part('Float')
        for j in range(3):
            softbox('8b3023' if j%2 else 'b04424',(s*(337-j*12),-45-j*63,110),(116,55,96),13,3,rot(0,0,s*.19))
            pearl('ffae61',(s*(365-j*12),-43-j*63,205),16,4)
        blade([(0,-262,273,14),(137,-204,271,23),(255,-136,224,6)],'652127','ff9b4e')
    if species=='kupferon':
        blade([(110,215,58,98),(176,334,77,85),(201,510,51,2)],'0b695f','69ffd9',3)
        band('ffa75d',(s*170,323,75),X*90,Z*73,12,4)
        part('Coil'+tag)
        for j in range(3):
            blade([(308,83-j*44,-86,38),(403,106-j*55,-69,55),(560-j*25,197-j*101,-66,2)],'0a675d','61ebc5',3)
        part('Float')
        pearl(patina,(s*75,-245,190),32,4)
    if species=='erzgon':
        loft(gold,[(140,121,99,s*139,52),(295,93,82,s*184,72),(517,1,1,s*273,65)],5,4,paint=grad('c47e12','fff5ad'))
        part('Ore'+tag)
        softbox('514148',(s*442,-134,36),(122,146,153),19,0,rot(.2,0,s*.27),.46,8)
        for j in range(3):
            softbox(gold,(s*(403+j*43),-125,194),(19,54,22),6,4,rot(0,0,s*.27))
        part('Float')
        blade([(0,-271,249,18),(129,-221,267,13),(193,-232,267,2)],'b5711d','ffce45')
    if species=='zinkaron':
        blade([(164,166,45,74),(236,272,48,57),(329,388,37,2)],'829cca','ffffff')
        part('Bolt'+tag)
        for j in range(6):
            a=j*pi/3
            softbox('b6cee5',(s*405,132*cos(a),132*sin(a)),(44,49,39),7,4,rot(a))
        part('Float')
        if s==1:blade([(0,228,116,79),(0,370,119,60),(0,524,118,2)],'85b5ec','ffffff')
        blade([(0,-228,219,24),(127,-185,218,21),(240,-183,208,3)],'3661a1','dcfaff')
    if species=='alumax':
        part('Fin'+tag)
        tube('c7e4ff',[(s*219,167,-37),(s*312,293,-22),(s*459,273,-14),(s*524,128,-7),(s*489,25,0)],29,4,12,6)
        for j in range(2):
            blade([(233,94-j*183,-22,46),(380,149-j*275,-7,54),(610-j*60,235-j*429,2,2)],'5d8cbb','eeffff')
        part('Float')
        for y in [-206,-242]:band('37c5f6',(0,y,0),X*274,Z*274,10,4)
    if species=='schlackor':
        for j in range(2):
            x=s*(76+j*105)
            pearl('ff7816',(x,268-58*j,8),(110-j*13,142-j*38,100),6)
            pearl('ffcf42',(x,271-54*j,88),(68-j*16,94-j*33,33),6)
        part('Melt'+tag)
        blade([(224,-60,-5,84),(369,87,-6,69),(425,281,0,1)],'35243d','886183',0)
        blade([(322,27,43,9),(363,90,52,18),(411,226,14,2)],'ff4812','ffd846',6)
        part('Float')
        blade([(0,-305,133,18),(123,-254,192,14),(200,-269,115,3)],'f45115','ffa331',6)
    if species=='thermion':
        part('Spark'+tag)
        for j in range(3):
            blade([(302-j*47,187+j*84,45,14),(407-j*54,240+j*115,50,24),(503-j*69,287+j*145,53,2)],'ff6515','ffec5a',6)
        part('Float')
        blade([(261,60,51,58),(374,17,12,58),(443,91,9,47),(378,142,8,31),(285,119,6,26)],'732934','ffb540')
        for y in [-232,81]:band('ffbb27',(0,y,0),X*(248 if y<0 else 310),Z*(248 if y<0 else 310),8,6)
    if species=='aurixion':
        part('Wing'+tag)
        for j in range(3):
            blade([(168,5-j*52,-155,47),(344,147-j*64,-124,119-j*14),(433+j*53,342-j*59,-106,79-j*15),(411+j*124,530-j*55,-90,2)],'93b7ed','ffffff',3)
        part('Float')
        blade([(0,-242,135,32),(118,-212,124,32),(261,-101,70,2)],'c87017','fff5a8')
        if s==1:band('ffe78c',(0,106,-225),X*444,Y*445,13,6,64)
part('Float')

# Assemble Blender meshes, smooth shared edges and bake short-range occlusion.
def B(p):return V((p.x,-p.z,p.y))*.001
def G(p):return V((p.x,p.z,-p.y))
def lin(x):return (x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4)
def linear(c):return tuple(lin(max(0,min(1,x/255))) for x in c)
def meshobject(name,vs,fs):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs)
    me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.calc_loop_triangles()
    return me
points=[];faces=[]
for n,g in bone.items():
    i=len(points); points.extend(g['v']);faces.extend([tuple(i+j for j in face) for face in g['faces']])
print(len(points),'vertices',len(faces),'polygons')
tree=BVHTree.FromPolygons(points,faces)
rays=[]
quick=os.getenv('FAST')
for i in range(0 if quick else 22):
    t=(i+.45)/22;a=2.399963*i
    rays.append(V((sqrt(1-t)*cos(a),sqrt(1-t)*sin(a),sqrt(t))))
mat=bpy.data.materials.new('Kristallbucht')
mat.use_nodes=True
node=mat.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Pigment'
mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for name,g in bone.items():
    pivot=g['pivot']
    if g['v']:
        me=meshobject(name,[B(p-pivot) for p in g['v']],g['faces'])
        me.materials.append(mat)
        att=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
        normals=[G(v.normal) for v in me.vertices]
        cols=[]
        for i,(p,c,n,k) in enumerate(zip(g['v'],g['color'],normals,g['kind'])):
            if n.length<.2:n=Y;normals[i]=n
            shade=0
            if rays and k not in (6,7):
                q=Z.rotation_difference(n)
                origin=p+n*1.1
                for d in rays:
                    hit=tree.ray_cast(origin,q@d,105)[3]
                    if hit!=None:shade+=(1-hit/105)**1.35
                shade/=len(rays)
            col=c.lerp(V((c.x*.51,c.y*.41,c.z*.58)),min(.94,shade*1.34))
            if k==1:col=c.lerp(col,.55)
            cols.append(linear(col));att.data[i].color=(*cols[-1],1)
        g.update(normals=normals,cols=cols,tri=[a for f in me.loop_triangles for a in f.vertices])
    else: me=None
    obj=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(obj)
    obj.parent=bone[g['parent']]['obj'] if g['parent'] else None
    g['offset']=pivot-bone[g['parent']]['pivot'] if obj.parent else pivot
    obj.location=B(g['offset']);g['obj']=obj
# Portable glTF 2.0. Each part pivots locally, with no external textures.
doc={'asset':{'version':'2.0','generator':'Stoffmon / Blender '+bpy.app.version_string},'scene':0,'scenes':[{'nodes':[0]}],
     'nodes':[],'meshes':[],'bufferViews':[],'accessors':[],'materials':[{'name':'Kristallbucht','pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.71}}]}
data=bytearray()
def accessor(values,ty='VEC3',fmt='f',normalized=False,limits=False):
    while len(data)%4:data.append(0)
    pos=len(data);idx=len(doc['accessors'])
    for row in values:data.extend(struct.pack('<'+fmt*len(row),*row))
    doc['bufferViews'].append(dict(buffer=0,byteOffset=pos,byteLength=len(data)-pos))
    info=dict(bufferView=idx,count=len(values),componentType={'f':5126,'H':5123,'B':5121}[fmt],type=ty)
    if normalized:info['normalized']=True
    if limits:info.update(min=list(map(min,zip(*values))),max=list(map(max,zip(*values))))
    doc['accessors'].append(info);return idx
nodes=list(bone)
for name,g in bone.items():
    item={'name':name,'translation':list(g['offset']*.001)}
    children=[nodes.index(n) for n,v in bone.items() if v['parent']==name]
    if children:item['children']=children
    if g['v']:
        attrs=dict(POSITION=accessor([(p-g['pivot'])*.001 for p in g['v']],limits=True),
            NORMAL=accessor(g['normals']),
            COLOR_0=accessor([(*tuple(round(f*65535) for f in c),65535) for c in g['cols']],'VEC4','H',True),
            _FINISH=accessor([(k,0,0,0) for k in g['kind']],'VEC4','B'))
        ix=accessor([(i,) for i in g['tri']],'SCALAR','H')
        item['mesh']=len(doc['meshes'])
        doc['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=ix,material=0)]))
    doc['nodes'].append(item)

modes=['Idle']+dict(zip([f.__name__ for f in builders],['Shake Flake','Twist Coil','Rumble Prospect','Lock Torque','Glide Lift','Simmer Surge','Spark Burst','Soar Coronation']))[species].split()
doc['animations']=[]
for modeIndex, mode in enumerate(modes):
    clip=dict(name=mode,samplers=[],channels=[])
    frames=24
    duration=[3.6,2.1,1.8][modeIndex]
    frameTimes=accessor([(duration*i/frames,) for i in range(frames+1)],'SCALAR',limits=True)
    def track(name,path,fn):
        values=[]
        for i in range(frames+1):
            t=tau*(i%frames)/frames
            pose=fn(t,sin(t/2)**2)
            if path=='rotation':
                q=pose if hasattr(pose,'w') else Euler(pose,'XYZ').to_quaternion()
                values.append((q.x,q.y,q.z,q.w))
            else:
                values.append((V(pose)+bone[name]['offset'])*.001)
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(name),path=path)))
        clip['samplers'].append(dict(input=frameTimes,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    a=modeIndex==1
    h=modeIndex==2
    air=species in ('alumax','aurixion')
    leap=145 if air else 46 if species in ('erzgon','zinkaron','schlackor') else 129
    track('Float','translation',lambda t,b:(a*41*sin(t),b*(36 if air else 9)+h*leap*b*b,a*42*b))
    track('Float','rotation',lambda t,b:(.042*sin(t)+a*.14*b,.08*sin(t)+a*.32*sin(t),(.018+.08*h)*sin(2*t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in (-1,1):
        if 'Arm'+str(s) in bone:
            turn('Arm'+str(s),lambda t,b:(-.12*b,.1*s*sin(t),s*(.12*b+a*(.85+.22*sin(3*t))*b+h*.75*b)))
        tag=str(s)
        if 'Foot'+tag in bone:turn('Foot'+tag,lambda t,b:(.24*h*b+.16*a*s*sin(t),0,s*.1*h*b))
        if species=='rostor':
            shift('Flake'+tag,lambda t,b:(s*(14+74*h)*b,(23+84*a+106*h)*b,31*sin(t)))
            turn('Flake'+tag,lambda t,b:(0,t*h,s*.4*sin(t)))
        if species=='kupferon':turn('Coil'+tag,lambda t,b:(.19*sin(t),s*.25*sin(t),s*(.12+.31*a+.64*h)*sin(t)))
        if species=='erzgon':
            shift('Ore'+tag,lambda t,b:(s*31*b,(13+51*a+94*h)*b,0))
            turn('Ore'+tag,lambda t,b:(0,0,-s*.15*sin(2*t)))
        if species=='zinkaron':
            turn('Bolt'+tag,lambda t,b:(s*(.13*sin(t)+a*.8*b+h*t),0,0))
            shift('Bolt'+tag,lambda t,b:(s*(11+28*a+44*h)*b,0,0))
        if species=='alumax':turn('Fin'+tag,lambda t,b:(.12*sin(t),0,s*(.16+.38*a+.53*h)*sin(2*t)))
        if species=='schlackor':shift('Melt'+tag,lambda t,b:(s*7*sin(t),(7+a*11+h*24)*b,8*b))
        if species=='thermion':shift('Spark'+tag,lambda t,b:(s*(28+63*h)*b,(39+86*a+185*h)*b,23*sin(t)))
        if species=='aurixion':turn('Wing'+tag,lambda t,b:(.09*sin(t),s*.18*sin(t),s*(.12+.23*a+.32*h)*sin(2*t)))
    if species=='alumax':turn('Tab',lambda t,b:((.12+.58*a+1.04*h)*b,0,0))
    if species=='thermion':
        turn('Burst',lambda t,b:(.09*sin(t),.13*sin(3*t),(.06+.13*a)*sin(2*t)))
        shift('Burst',lambda t,b:(0,(12+54*h)*b,0))
    if species=='aurixion':
        shift('Crown',lambda t,b:(0,(16+79*h)*b,0))
        turn('Crown',lambda t,b:(0,.16*sin(t)+h*t,.07*a*sin(t)))
    for sign in (-1,1):
        if bone['Crest'+str(sign)]['v']:
            turn('Crest'+str(sign),lambda t,b:(.09*sin(t),sign*.11*sin(t),sign*(.045*sin(t)+a*.14*b-h*.22*b)))
            shift('Crest'+str(sign),lambda t,b:(0,(12+49*h)*b,0))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)

