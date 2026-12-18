"""Blender 4.3: blender -b -t 3 --python-exit-code 1 -P build_hafenleute.py -- ./out hanne
Names: hanne finn kira lotte jorge ole mia sami bodo_hafen (actor bus).
Use the same 1.216 scale and Idle, Greet, Explain mixer as Kolbe.
"""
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
    if n!=18 or m!=8:
        limit=16 if max(r)>75 else 11 if max(r)>26 else 8
        n=min(n,limit);m=min(m,limit//2+1)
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
def hoop(c,p,u,v,w=2,k=0,n=24,m=6):
    tube(c,[V(p)+V(u)*cos(t*tau/n)+V(v)*sin(t*tau/n) for t in range(n)],w,k,m,1,loop=True)
def band(c,x,z,y,w,d,h,k=0,power=.9,n=16,slant=0):
    e=min(2.4,h*.18)
    loft(c,[(y-h/2,w-e,d-e,x,z),(y-h/2+e,w,d,x,z),(y+h/2-e,w,d,x,z),(y+h/2,w-e,d-e,x,z)],n,k,power,lambda p,a,j:p+Y*(slant*sin(a)))
def hem(c,lines,n=20,power=.9,wr=2,shade=1):
    def fold(p,a,j):
        f=wr*(.57*sin(5*a+j*.38)+.57*sin(a*3-j*.17)+.29*sin(7*a+j*.82))
        return p+V((sin(a)*f,wr*sin(2*a-j*.53),cos(a)*f))
    def dye(col,p,a,t,j):return col*(.99+.055*sin(a*6+t*3)+.032*sin(a*11-t*2)-.08*(j%3==0))*shade
    loft(c,lines,n,0,power,fold,dye)
# Material classes: 0 canvas, 1 skin, 2 hair, 3 leather, 4 metal,
# 5 polished glass, 6 self-lit glass or enamel, 7 eye.
navy='233659';indigo='344e7d';ink='161c32';steel='8aaec8';cream='ffedce';cloth='f3e2cc'
gold='f4ae54';honey='ba6229';leather='874225';dark='462633';edge='d18143'
skin='ffb17a';blush='e07953';light='ffcd94';aqua='52efff';snow='fff5df'
def buckle(p,w,h,r=2.7,c=gold,R=None):
    pts=[(-w+4,-h),(w-4,-h),(w,-h+4),(w,h-4),(w-4,h),(-w+4,h),(-w,h-4),(-w,-h+4)]
    tube(c,[V(p)+(R@V((x,y,0)) if R else V((x,y,0))) for x,y in pts],r,4,6,1,loop=True)
def atom(p,scale,axes=(X,Y,-Z),c=aqua):
    U,VV,W=axes
    for i in range(3):
        a=pi*i/3+.21;u=scale*(cos(a)*U+sin(a)*VV);v=scale*.36*(-sin(a)*U+cos(a)*VV)
        hoop(c,p,u,v,scale*.039,6,n=32,m=5)
        oval(snow,V(p)+u,scale*.066,6,8,4)
    oval('ffb31e',V(p)+W*2,scale*.149,6,12,7)
    oval('fff7ca',V(p)+W*scale*.115+VV*scale*.04,scale*.066,6,8,4)
role=sys.argv[sys.argv.index('--')+2]
# Jacket, trim, trousers, hair, complexion, iris, shoulder and leg proportions.
coat,trim,pants,hair,skin,iris,build,legs={
 'hanne':('1e3c70','f7c253','25365c','ad3325','ffb881','226e83',.99,1),
 'finn':('ffc422','1e659d','263759','65341e','db8a53','3b7052',1.09,.92),
 'kira':('f68721','fcef83','57433c','54281f','be693c','633619',1,.98),
 'lotte':('fff5de','186498','333446','b74a1c','ffb681','277681',1.05,.86),
 'jorge':('192949','de9e43','1e2c47','dedde5','df9059','477194',1.18,1.02),
 'ole':('d33621','203658','273e67','452226','aa5331','603121',1.21,.93),
 'mia':('42cafa','ff749d','4562a1','dc681e','ffb380','20608c',.84,.56),
 'sami':('9557ac','ebcf96','55396e','d7d2ef','c27b56','60457a',1.06,.87),
 'bodo_hafen':('244b91','58b6df','223765','3e2226','a45b37','784921',1.09,.98)
}[role]
blush=mix(skin,'c3362c',.55)
shoeColor,shoeEdge=('16435d','ffce42') if role=='finn' else ('215987','ffc7d9') if role=='mia' else ('362531',trim)
part('Hips','Root',(0,855,0))
hem(navy,[(797,105,71),(818,158,92),(865,177,106),(935,160,91),(960,146,86)],28)
for sign,tag in [(-1,'R'),(1,'L')]:
    s=sign
    part('Thigh'+tag,'Hips',(s*88,855,0))
    def leg(rows):return [(y,w,d,s*x,z) for y,w,d,x,z in rows]
    hem(pants,leg([(445,49,59,105,17),(463,70,72,105,16),(493,75,79,105,13),(516,69,76,105,7),(525,78,79,104,4),(552,76,80,103,0),(652,85,91,99,0),(760,88,103,93,0),(834,90,100,86,0),(877,83,90,86,0),(899,60,61,83,0)]),20,.91,4)
    tube('495e7d',[(s*181,775,-17),(s*187,675,-11),(s*174,554,-7),(s*169,504,1)],2,n=5)
    part('Shin'+tag,'Thigh'+tag,(s*105,482,14))
    hem(pants,leg([(136,53,53,114,0),(222,62,69,112,-4),(248,70,73,112,-7),(262,61,65,112,-8),(277,72,78,112,-7),(306,68,73,110,-6),(377,66,73,108,0),(430,63,69,106,7),(451,66,75,105,14),(479,66,69,105,17),(512,50,53,104,15)]),18,.97,4)
    part('Boot'+tag,'Shin'+tag,(s*114,105,0))
    x=114*s
    def shoe(p,a,j):return V((p.x+p.z*s*.11,p.y+max(p.z-133,0)*.16,p.z))
    loft(ink,[(2,77,136,x,42),(8,86,144,x,42),(24,87,144,x,42),(34,85,142,x,42)],16,0,.68,shoe)
    loft(shoeEdge,[(26,86,143,x,42),(35,87,143,x,42),(40,84,143,x,42)],16,3,.68,shoe)
    loft(shoeColor,[(36,84,143,x,42),(59,82,141,x,42),(80,81,138,x,42),(100,77,119,x,27),(119,72,87,x,4),(154,70,76,x,0),(205,78,84,x,-5),(226,76,79,x,-5)],16,3,.8,shoe)
    band(dark,x,-5,206,87,94,37,3,.78)
    band(shoeEdge,x,-5,225,89,95,13,3,.78)
    for j in range(3):
        y=105+j*31;z=[126,89,76][j]
        tube('f4bb72',[(x-41,y+1,z-13),(x,y+3,z+4),(x+41,y-1,z-13)],4,0,6)
        for t in [-1,1]:oval(gold,(x+41*t,y,z-15),7,4,7,4)

part('Torso','Hips',(0,935,0))
loft(skin,[(1282,57,51,0,6),(1370,57,52,0,13),(1440,69,60,0,15)],22,1)
hem(coat,[(780,174,128),(798,198,144),(850,194,139),(953,170,130),(1110,174,128),(1240,185,118),(1290,167,102),(1337,84,76)],28)
band(trim,0,0,811,201,147,21)
band(trim,0,6,1335,101,95,58,n=22)
for s in [-1,1]:
    tube(trim,[(s*86,1315,75),(s*109,1289,96),(s*15,1209,135)],14,0,8)
    for y in [922,1010,1098,1186]:
        if role in ('lotte','hanne','jorge','bodo_hafen'):oval(ink if role=='lotte' else gold,(s*47,y,133),10,4,9,5)
if role in ('hanne','jorge','bodo_hafen'):
    tube(cream,[(-81,1321,93),(0,1255,124),(81,1321,93)],17)
    tube('ec5131' if role!='hanne' else gold,[(0,1282,129,12),(0,1251,141,25),(0,1124,141,16),(0,1091,138,1)],1,0,9,2,X,.42)
    softbox(gold,(105,1161,112),(43,18,8),5,4)
    for s in [-1,1]:
        softbox(gold,(s*178,1291,24),(62,14,66),8,4)
        for i in range(3):tube('fff0a6',[(s*(145+19*i),1306,-22),(s*(145+19*i),1306,61)],4,4)
elif role in ('finn','ole','kira'):
    for s in [-1,1]:
        tube(trim,[(s*134,1237,-77),(s*139,1314,4),(s*130,1258,87),(s*114,1118,109),(s*122,958,109)],24,0,9,3,X,.39)
        softbox(steel,(s*116,1090,118),(29,21,8),5,4)
    if role!='kira':
        softbox(trim,(0,966,128),(136,128,20),26)
        softbox(mix(trim,navy,.38),(0,970,149),(90,69,9),9)
        softbox(gold,(0,1017,158),(87,4,3),2)
    else:
        for y in [920,951]:band('fff99b',0,0,y,181,137,19)
        band(leather,0,0,857,197,148,55,3)
        softbox(gold,(0,857,149),(42,28,8),6,4)
        softbox(leather,(-153,812,119),(63,69,33),10,3)
elif role in ('lotte','sami'):
    band(trim,0,0,904,194,144,61)
    softbox('fff4d8',(0,723,147),(192,161,19),16)
    softbox(trim,(0,616,169),(183,11,4),4)
    softbox('ecd2ab',(0,759,167),(95,63,7),7)
    if role=='sami':
        softbox('fff4d8',(0,1009,131),(121,167,17),13)
        for s in [-1,1]:tube(cream,[(s*90,1131,136),(s*117,1270,98),(s*102,1311,13)],13)
        for j in range(3):oval('58b9d1',((j-1)*36,1065+24*(j%2),151),(21,33,7),5,4,4)
else:
    for s in [-1,1]:
        tube('fff2da',[(s*142,1294,61),(s*98,1216,127),(0,1164,151)],16)
        softbox(trim,(s*98,938,116),(55,68,16),16)
    oval(trim,(0,1164,166),28)
for s,tag in [(-1,'R'),(1,'L')]:
    part('Arm'+tag,'Torso',(s*190,1264,0))
    def arm(rows):return [(y,w,d,s*x,z) for y,w,d,x,z in rows]
    hem(coat,arm([(958,63,70,249,-15),(989,86,87,242,-19),(1006,90,92,243,-23),(1020,77,79,240,-24),(1044,91,93,232,-20),(1064,87,84,229,-18),(1078,79,80,230,-17),(1148,81,87,220,-13),(1221,82,89,206,0),(1261,80,84,195,0),(1292,62,69,178,-3),(1310,39,47,168,-3)]),22,.95,6)
    part('Cuff'+tag,'Arm'+tag,(s*246,970,-17))

    hem(coat,arm([(784,63,61,277,25),(802,69,66,274,24),(847,68,72,269,15),(910,73,71,258,-10),(927,66,67,255,-12),(943,78,79,252,-15),(960,80,81,248,-16),(978,72,75,246,-20),(993,70,73,245,-22)]),20,.94,3)
    band(trim,s*279,25,773,58,60,51)
    band(coat,s*275,19,822,77,78,63)
    band(gold,s*275,22,796,78,79,6,4)
    oval(gold,(s*351,819,28),12,4)
    part('Hand'+tag,'Cuff'+tag,(s*278,781,25))
    loft(skin,arm([(670,29,44,297,48),(681,44,56,296,49),(716,45,62,292,40),(748,38,53,286,31),(771,37,41,282,27)]),16,1,.86)
    for j in range(4):
        z=7+27*j;dy=[12,1,0,9][j]
        tube(skin,[(s*306,691,z,13),(s*303,656+dy,z+5,13),(s*282,636+dy,z+9,12),(s*264,642+dy,z+11,8)],1,1,8,2,Z,.91)
    tube(skin,[(s*272,737,65,21),(s*260,713,89,19),(s*250,684,99,15),(s*250,675,96,7)],1,1,10,2)
    if role in ('hanne','jorge'):
        for i in range(3 if role=='jorge' else 2):band(gold,s*269,14,844+i*18,78,79,9,4)
part('HandL')
# The palm lies across the local Z axis before the elbow bends.
def shaft(c,a,b,r):tube(c,[(278,688,a),(278,688,b)],r,3,10)
if role in ('hanne','bodo_hafen'):
    softbox(leather,(278,688,125),(114,17,158),9,3)
    softbox(cream,(278,668,126),(101,6,141),6)
    softbox(steel,(278,656,253),(44,9,14),4,4)
    for i in range(5):softbox(navy,(278,658,211-i*28),(68-i*5,3,4),2)
    if role=='bodo_hafen':
        for a,b in [(-30,192),(30,124)]:oval('ef5235',(278+a,653,b),12)
elif role=='finn':
    shaft(leather,-311,155,21)
    tube(honey,[(278,688,137,14),(301,685,744,9),(385,680,1010,4)],1,3,9,5)
    for z in [99,140]:shaft(gold,z,z+14,16)
    oval(steel,(321,688,97),(39,58,58),4)
    oval(navy,(357,688,97),(17,45,45),4)
    tube(cream,[(385,680,1010),(482,653,822),(505,650,421)],3,0,5,4)
    oval('ec4b28',(505,650,425),(27,27,48),3)
    oval(snow,(505,650,440),(28,28,21))
elif role=='kira':
    shaft(honey,-545,433,19)
    tube(ink,[(278,688,402),(215,688,485),(221,688,539),(335,688,539),(341,688,485),(278,688,402)],16,3,9,2)
    tube(steel,[(278,688,-452,25),(278,688,-537,106),(278,681,-667,115),(278,650,-777,5)],2,4,12,3,X,.23)
    shaft('53687f',-679,-432,15)
elif role=='lotte':
    shaft(leather,-107,257,17)
    shaft(steel,240,433,11)
    oval(steel,(278,668,457),(88,55,98),4,18,10)
    oval('d1eeff',(278,628,459),(75,21,80),4,16,8)
elif role=='sami':
    shaft(honey,-760,768,19)
    softbox(edge,(278,688,-746),(238,64,39),12,3)
    for i in range(7):softbox(leather,(80+i*66,688,-791),(17,57,20),7,3)
elif role=='jorge':
    shaft(leather,-118,269,41)
    shaft('c27a26',255,462,33)
    for z in [-109,106,261,458]:shaft(gold,z,z+25,47)
    shaft(aqua,483,490,40)
elif role=='ole':
    for i in range(5):
        hoop('dfa861' if i%2 else 'b87841',(278,683+i*22,-116),X*134,Z*169,15,3)
    for x in [153,400]:softbox(navy,(x,728,-116),(26,66,21),11)
elif role=='mia':
    tube(steel,[(159,688,-146),(171,688,-7),(278,688,36),(385,688,-7),(397,688,-146)],9,4,8,4)
    for j in range(10):
        a=tau*j/10
        tube('92b8d1',[(278+cos(a)*89,688+sin(a)*89,-342),(278+cos(a)*121,688+sin(a)*121,-131)],34,4,7)
    for z,r in [(-131,139),(-334,105)]:hoop(ink,(278,688,z),X*r,Y*r,12,4)
    oval('37d6ff',(278,688,-164),(125,125,13),5)
# Head sculpt with a short jaw, full cheeks and an inset eye line.
part('Head','Torso',(0,1390,11))
faceRings=[(1387,24,42,0,65),(1394,51,69,0,49),(1408,78,87,0,40),(1428,99,102,0,32),(1455,119,117,0,25),(1478,129,126,0,19),(1501,135,131,0,14),(1526,137,135,0,11),(1552,139,138,0,10),(1586,142,142,0,9),(1626,134,140,0,6),(1666,111,118,0,2),(1697,77,88,0,-3),(1711,23,36,0,-6)]
def sculpt(p,a,j):
    x,y,z=p
    if cos(a)>.0:
        q=abs(x)
        p.z+=exp(-((y-1470)/29)**2-((q-74)/35)**2)*7-3*exp(-((y-1520)/26)**2-((q-55)/35)**2)
    return p
def skinDye(c,p,a,t,j):
    x,y,z=p;q=abs(x)
    w=exp(-((q-79)/31)**2-((y-1470)/25)**2)*.68 if z>65 else 0
    return mix(mix(tint(skin,.88),skin,min(1,(y-1376)/78)),blush,w)
loft(skin,faceRings,32,1,.87,sculpt,skinDye)
for s in [-1,1]:
    oval(skin,(s*135,1484,12),(29,43,25),1,16,10,rot(.21,0,-s*.2))
    oval(blush,(s*149,1486,27),(14,27,13),1,12,8)
    tube(skin,[(s*141,1462,38,3),(s*150,1484,40,6),(s*145,1496,39,4),(s*137,1499,37,1)],1,1,7)
    for x,y,z,r in [(71,1471,132,2.4),(84,1465,124,1.9),(92,1473,119,2.3)]:
        oval('c46948',(x*s,y,z),r,1,7,4)
    # Brows
    tube(hair,[(s*19,1562,146,4),(s*43,1574,144,14),(s*69,1575,134,13),(s*106,1565,114,2)],1,2,8,3)
    part('Eye'+str(s),'Head',(s*58,1514,135))
    A=rot(0,s*.37,s*.055);o=V((s*58,1514,132))
    def eye(c,p,r,k=7,n=14,m=8):
        oval(c,o+A@V((p[0]*s,p[1],p[2])),r,k,n,m,A)
    eye('5f2d2c',(0,2,-1),(33,33,10))
    eye('fff5e4',(0,-1,1),(32,30,11))
    eye('23182a',(-4,-1,9),(23,29,8))
    eye(iris,(-4,-4,12),(20,24,7))
    eye(mix(iris,cream,.35),(-4,-13,15),(16,14,4))
    eye('14182a',(-4,3,16),(15,21,5))
    eye('fffeee',(-5-6*s,12,21),(7,8,2.8),6,10,6)
    eye('edffff',(-3+10*s,-11,20),(3,3,2),6,8,5)
    tube('311b26',[(*tuple(o+A@V((s*x,y,z))),r) for x,y,z,r in [(-32,2,2,1),(-22,24,5,3),(0,32,5,4),(25,23,4,4.7),(34,6,0,3),(39,10,-1,1)]],1,2,6)
    part('Head')
loft('ffa777',[(1463,5,6,0,147),(1468,12,9,0,148),(1474,10,12,0,149),(1495,4,4,0,142)],14,1,paint=lambda c,p,a,t,j:mix(blush,skin,j*.6))

part('Head')
oval('843b33',(0,1427,133),(36,14,7),1,18,8)
for i,p in enumerate(cur['v'][-162:]): p.y+=10*(p.x/36)**2
oval('fe916a',(0,1421,139),(23,7,3),1)
def cap(p,a,j):
    p.y+=(max(0,cos(a))*159+36*sin(a)**2)*[1,.9,.68,.39,.2,.08,0,0][j]
    return p
loft(hair,[(1405,75,92,0,-23),(1434,119,124,0,-22),(1487,148,146,0,-20),(1558,158,158,0,-16),(1631,160,159,0,-11),(1695,131,135,0,-10),(1726,90,90,0,-8),(1740,41,40,0,-5)],32,2,fn=cap)
def lock(path,c,norm,thin=.52,sub=3,glint=.85):
    normal=unit(norm);v=(V(path[1][:3])-V(path[0][:3])).normalized()
    side=v.cross(normal).normalized()
    def copperPaint(col,p,a,t,j):
        lit=1.04+.115*cos(a)-.05*sin(a*2)
        h=exp(-((t-.44+.06*sin(a))/.19)**2)*max(0,cos(a-.59))**6
        return mix(col*lit,'fffefa',glint*(.35*h+.05*max(0,cos(a*3))**5))
    tube(c,path,1,2,9,sub,side,thin,paint=copperPaint)
def point(a,r,y,w):return (sin(a)*r,y,cos(a)*r-11,w)
# Hairline and sideburns follow the cheek curve.
for s in [-1,1]:
    lock([(s*103,1657,57,38),(s*134,1588,66,34),(s*136,1517,54,24),(s*129,1481,50,3)],hair,(s,0,.4))
    if role in ('hanne','kira','mia','lotte'):oval(gold,(s*148,1449,42),10,4)
    if role in ('jorge','sami','bodo_hafen'):
        tube(hair,[(s*2,1456,153,6),(s*25,1458,161,19),(s*60,1445,145,17),(s*84,1451,135,9),(s*94,1462,121,1)],1,2,12,3,Y,.76)
if role in ('hanne','jorge','bodo_hafen'):
    band(ink,0,0,1634,175,177,78,n=26)
    oval(navy if role=='bodo_hafen' else snow,(0,1695,0),(208,89,201),0,24,12)
    oval(ink,(0,1607,135),(158,16,106),3,26,8)
    band(gold,0,0,1625,178,180,13,4,n=28)
    oval(gold,(0,1660,185),(37,36,9),4)
    if role=='bodo_hafen':
        softbox(navy,(0,1660,195),(25,19,3),4)
        for x in [-12,12]:softbox(aqua,(x,1665,200),(8,9,2),1,6)
    else:
        tube(navy,[(0,1682,196),(0,1640,196)],5)
        tube(navy,[(-22,1654,196),(0,1640,196),(22,1654,196)],5)
        hoop(navy,(0,1676,196),X*8,Y*8,4)
if role in ('jorge','sami','finn'):
    for j in range(-4,5):
        x=j*29
        y=1311+abs(j)*17+(54 if role=='finn' else 0)
        lock([(x,1416+abs(j)*10,115-3*j*j,26),(x*.95,y+47,141-4*j*j,34),(x*.71,y,118-3*j*j,3)],hair,Z,.85)
if role in ('hanne','kira','lotte'):
    for s in [-1,1]:
        lock([(s*98,1660,43,41),(s*154,1541,27,37),(s*172,1430,21,29),(s*138,1374,22,4)],hair,(s,0,.4))
    oval(hair,(0,1441,-159),(112,104,101),2,18,11)
    if role=='kira':
        lock([(18,1492,-158,65),(87,1435,-222,73),(134,1304,-217,60),(110,1186,-188,8)],hair,Z,.9)
if role=='finn':
    oval(coat,(0,1650,0),(194,146,193),3,24,12)
    band('d5880f',0,0,1646,198,200,40,n=24)
    loft(coat,[(1587,265,267),(1601,265,267),(1651,183,181)],32,3,fn=lambda p,a,j:p+Y*(22*cos(a)))
elif role=='kira':
    oval('ffc325',(0,1660,0),(199,152,196),3,24,14)
    oval('ffb319',(0,1615,48),(218,20,211),3,24,8)
    for x in [-65,0,65]:oval('ffcf39',(x,1669,1),(23,159-abs(x)*.25,202-abs(x)*.2),3)
    softbox(navy,(0,1679,195),(46,33,8),8)
    for j in [-1,1]:softbox(cream,(j*12,1680,205),(7,22,2),1,0,rot(0,0,j*.63))
elif role=='lotte':
    band('fff6df',0,0,1708,171,172,212,n=28)
    band(trim,0,0,1622,174,175,20,n=28)
    for j in range(8):
        a=j*tau/8
        oval('fff9ec',(sin(a)*124,1834,cos(a)*124),(105,119,108),0,16,10)
    oval(snow,(0,1885,0),(159,100,147),0,18,10)
elif role=='ole':
    oval(trim,(0,1654,-4),(185,161,188),0,22,14)
    band(navy,0,0,1638,192,194,88,n=26)
    for i in range(32):
        a=tau*i/32
        tube('436190',[(191*sin(a),1604,193*cos(a)),(191*sin(a),1674,193*cos(a))],5,0,5)
    softbox('f09138',(0,1640,197),(36,24,5),4)
elif role in ('mia','sami'):
    for j in range(6):
        x=-115+j*42
        lock([(x-35,1705,65,21),(x-28,1658,121,37),(x+18,1606,142-.003*x*x,32),(x+41,1589+7*cos(j),141-.004*x*x,2)],hair,Z,.58)
    if role=='mia':
        for s in (-1,1):
            lock([(s*104,1601,-65,39),(s*192,1573,-83,59),(s*224,1481,-91,71),(s*204,1387,-101,49),(s*163,1362,-86,4)],hair,Z,.9)
            for k in (-1,1):oval(trim,(s*178+k*24,1587+k*22,-17),(38,29,25))
            oval('fff092',(s*178,1587,8),17)
    else:
        for s in (-1,1):hoop('463251',(s*61,1517,163),X*49,Y*46,6,4)
        tube('463251',[(-14,1517,164),(0,1526,165),(14,1517,164)],5)
# Adjust skeleton pivots and geometry together so elbow and eye motion stay aligned.
for name,g in bone.items():
    for p in [g['pivot']]+g['v']:
        head=name.startswith(('Head','Eye'))
        width=(1.19 if role=='mia' else 1.07 if role in ('sami','jorge','bodo_hafen','ole') else 1.015) if head else build
        p.x*=width
        p.z*=width
        p.y+=min(p.y,800)*(legs-1)
        if role=='mia' and head:p.y+=.16*(p.y-1400)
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

def pose(i,mode):
    t=i*tau/16
    wave=mode=='Greet'
    explain=mode=='Explain'
    a=sin(t/2)**2
    f={'Torso':(-.03+.018*sin(t),.047*cos(t),.014*sin(t)), 'Head':(.02+.044*cos(t),.105*sin(t),.034*sin(t)),
       'ArmL':(-.20,0,.17),'CuffL':(-1.40-.26*a*explain,.08,-.14),'HandL':(-.05,0,0),
       'ArmR':(-.04-.52*a*wave,0,-.11-a*(.95 if wave else .25 if explain else .035)),
       'CuffR':(-.19-a*(1.9 if wave else .88 if explain else .03),0,-.45*a*sin(t*3)*wave),
       'HandR':(-.08,0,.37*a*sin(t*3)*wave)}
    angle={'hanne':.87,'kira':1.49,'lotte':1.12,'bodo_hafen':.81,'mia':1.51,'ole':1.44,'sami':1.53,'finn':1.47,'jorge':1.10}[role]
    f['ArmL']=(-.045,0,.25 if role in ('kira','sami','ole','mia') else .15)
    f['CuffL']=(-angle-(.09 if angle>1.4 else .42)*a*explain,.04,-.16)
    f['HandL']=(.035*sin(t),0,.07*a*explain)
    f['Head']=(.02+.037*cos(t)+.12*a*explain,-.09*sin(t)-.26*a*explain,.035*sin(t)+(.15 if role=='mia' else .05)*a*wave)
    return f,(0,.006*sin(t),0)
doc['animations']=[]
for mode in ['Idle','Greet','Explain']:
    clip=dict(name=mode,samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration={'Idle':4.3,'Greet':2.3,'Explain':3.3}[mode]
    frameTimes=accessor([(duration*i/16,) for i in range(17)],'SCALAR',limits=True)
    poses=[pose(i%16,mode) for i in range(17)]
    for n in poses[0][0]:
        quats=[]
        for f,shift in poses:
            q=Euler(f[n],'XYZ').to_quaternion()
            quats.append((q.x,q.y,q.z,q.w))
        track(n,'rotation',frameTimes,quats,'VEC4')
    track('Hips','translation',frameTimes,[V(shift)+bone['Hips']['offset']*.001 for f,shift in poses],'VEC3')
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(role+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
