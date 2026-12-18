"""Build the Kolbenhausen professor in Blender (4.3).
blender -b -t 4 --python-exit-code 1 -P build_kolbe.py -- ./build
Coordinates are millimetres, Y up, face towards +Z. One mesh per moving
part. The GLB is cut directly from Blender mesh data, with baked vertex
pigments, a material mask and three transform animation clips.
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
# Tapered cargo trousers and split-sole lace-up walking boots.
part('Hips','Root',(0,855,0))
hem(navy,[(797,105,71),(818,158,92),(865,177,106),(935,160,91),(960,146,86)],28)
for sign,tag in [(-1,'R'),(1,'L')]:
    s=sign
    part('Thigh'+tag,'Hips',(s*88,855,0))
    def leg(rows):return [(y,w,d,s*x,z) for y,w,d,x,z in rows]
    hem('34486a',leg([(445,49,59,105,17),(463,70,72,105,16),(493,75,79,105,13),(516,69,76,105,7),(525,78,79,104,4),(552,76,80,103,0),(652,85,91,99,0),(760,88,103,93,0),(834,90,100,86,0),(877,83,90,86,0),(899,60,61,83,0)]),20,.91,4)
    tube('495e7d',[(s*181,775,-17),(s*187,675,-11),(s*174,554,-7),(s*169,504,1)],2,n=5)
    part('Shin'+tag,'Thigh'+tag,(s*105,482,14))
    hem('2e405e',leg([(136,53,53,114,0),(222,62,69,112,-4),(248,70,73,112,-7),(262,61,65,112,-8),(277,72,78,112,-7),(306,68,73,110,-6),(377,66,73,108,0),(430,63,69,106,7),(451,66,75,105,14),(479,66,69,105,17),(512,50,53,104,15)]),18,.97,4)
    part('Boot'+tag,'Shin'+tag,(s*114,105,0))
    x=114*s
    def shoe(p,a,j):return V((p.x+p.z*s*.11,p.y+max(p.z-133,0)*.16,p.z))
    loft(ink,[(2,77,136,x,42),(8,86,144,x,42),(24,87,144,x,42),(34,85,142,x,42)],22,0,.68,shoe)
    loft('bb6e3c',[(26,86,143,x,42),(35,87,143,x,42),(40,84,143,x,42)],22,3,.68,shoe)
    loft(leather,[(36,84,143,x,42),(59,82,141,x,42),(80,81,138,x,42),(100,77,119,x,27),(119,72,87,x,4),(154,70,76,x,0),(205,78,84,x,-5),(226,76,79,x,-5)],22,3,.8,shoe)
    band(dark,x,-5,206,87,94,37,3,.78)
    band(edge,x,-5,225,89,95,13,3,.78)
    for j in range(3):
        y=105+j*31;z=[126,89,76][j]
        tube('f4bb72',[(x-41,y+1,z-13),(x,y+3,z+4),(x+41,y-1,z-13)],4,0,6)
        for t in [-1,1]:oval(gold,(x+41*t,y,z-15),7,4,7,4)

    band('384660',x,-3,211,91,96,55,0,.81)
    band('526484',x,-4,190,92,98,9)
part('Torso','Hips',(0,935,0))
ivory='fff8ed'; jade='187784'; pearl='fff8fc'
loft(skin,[(1282,57,51,0,6),(1370,57,52,0,13),(1440,69,60,0,15)],22,1)
# Ribbed turtleneck under crossing coat panels
hem(jade,[(820,165,116),(923,176,132),(1045,163,125),(1192,166,123),(1307,138,104),(1332,89,87)],30)
band('14576a',0,7,1340,104,101,80,0,n=28)
for i in range(28):
 a=i*tau/28
 tube('288b8e',[(103*sin(a),1305,7+99*cos(a)),(105*sin(a+.055),1376,7+101*cos(a+.055))],4,n=6)
band(jade,0,7,1382,110,105,22,n=30)
# Open front, bent hem, contrasting lining.
rows=[(570,240,172,.48),(600,239,171,.47),(774,222,159,.29),(943,200,147,.07),(1040,186,143,-.04),(1145,178,142,.15),(1250,197,135,.4),(1298,192,121,.68),(1325,136,107,.97),(1342,100,98,1.22)]
def shell(y,w,d,g,t,h=0):
 a=g+(tau-2*g)*t
 return V((sin(a)*(w+h),y+cos(a)*9+sin(a*4)*3,cos(a)*(d+h)))
for dep,col in [(0,'bfc4da'),(7,ivory)]:
 grid([[shell(*r,j/48,dep) for j in range(49)]+[shell(*r,j/48,dep-3) for j in range(48,-1,-1)] for r in rows],col,paint=lambda c,p,a,t,j:c*(1-.07*sin(8*a)**2))
for t in [0,1]:
 tube(gold,[shell(*r,t,9) for r in rows],3,4,7,1)
tube(gold,[shell(587,240,172,.48,i/48,8) for i in range(49)],3,4,6,1)
for sign in [-1,1]:
 tube(ivory,[(sign*125,1328,64,28),(sign*134,1280,108,43),(sign*89,1205,144,36),(sign*27,1114,155,28),(0,1081,153,4)],1,0,12,3,X,.29)
 softbox('ebe8e5',(sign*151,787,125),(59,82,12),11,0,rot(0,sign*.59,-sign*.10))
 softbox(ivory,(sign*151,847,133),(64,26,13),10,0,rot(0,sign*.59,-sign*.10))
 oval(gold,(sign*157,839,150),10,4)
for y in [950,1055,1155]:
 oval(honey,(-65,y,148),(20,20,10),4);oval(gold,(-65,y+3,154),(18,18,9),4)
for i,col in enumerate([gold,'00cbdc','e45133']):
 x=105+i*24
 tube(col,[(x,1160,157-i*10),(x,1240+i*11,153-i*10)],9,4,10)
 oval(gold,(x,1240+i*11,153-i*10),8,4)
softbox(ivory,(124,1140,141),(54,51,13),9,0,rot(0,.41,0))
softbox('d6d6df',(124,1185,148),(58,8,11),6,0,rot(0,.41,0))
tube(gold,[(25,957,158),(88,912,158),(157,923,119),(190,946,69)],4,4)
hoop(gold,(114,884,161),X*33,Y*33,6,4)
oval('13c9db',(114,884,161),(30,30,14),5)
atom((114,884,177),22,(X,Y,Z),snow)
for s,tag in [(-1,'R'),(1,'L')]:
    part('Arm'+tag,'Torso',(s*190,1264,0))
    def arm(rows):return [(y,w,d,s*x,z) for y,w,d,x,z in rows]
    hem('fff9ee',arm([(958,63,70,249,-15),(989,86,87,242,-19),(1006,90,92,243,-23),(1020,77,79,240,-24),(1044,91,93,232,-20),(1064,87,84,229,-18),(1078,79,80,230,-17),(1148,81,87,220,-13),(1221,82,89,206,0),(1261,80,84,195,0),(1292,62,69,178,-3),(1310,39,47,168,-3)]),22,.95,6)
    patch=(s*302,1168,-18)
    U=V((0,0,-s)); VV=unit((-s*.19,1,0));W=U.cross(VV)
    A=Matrix((U,VV,W)).transposed()
    softbox(honey,V(patch)-W*6,(46,54,10),8,3,A,.43)
    softbox(navy,patch,(42,50,8),6,0,A,.41)
    atom(V(patch)+W*9,33,(U,VV,W),'ffcf66')
    part('Cuff'+tag,'Arm'+tag,(s*246,970,-17))

    hem(ivory,arm([(784,63,61,277,25),(802,69,66,274,24),(847,68,72,269,15),(910,73,71,258,-10),(927,66,67,255,-12),(943,78,79,252,-15),(960,80,81,248,-16),(978,72,75,246,-20),(993,70,73,245,-22)]),20,.94,3)
    band(jade,s*279,25,773,58,60,51)
    band(ivory,s*275,19,822,77,78,63)
    band(gold,s*275,22,796,78,79,6,4)
    oval(gold,(s*351,819,28),12,4)
    part('Hand'+tag,'Cuff'+tag,(s*278,781,25))
    loft(skin,arm([(670,29,44,297,48),(681,44,56,296,49),(716,45,62,292,40),(748,38,53,286,31),(771,37,41,282,27)]),16,1,.86)
    for j in range(4):
        z=7+27*j;dy=[12,1,0,9][j]
        tube(skin,[(s*306,691,z,13),(s*303,656+dy,z+5,13),(s*282,636+dy,z+9,12),(s*264,642+dy,z+11,8)],1,1,8,2,Z,.91)
    tube(skin,[(s*272,737,65,21),(s*260,713,89,19),(s*250,684,99,15),(s*250,675,96,7)],1,1,10,2)

    if s==1:
        # Scanner grip and body, normal points along the raised forearm's local +Z.
        tube(ink,[(278,688,-52),(278,688,152)],23,4,14)
        C=V((278,688,221))
        A=rot(pi/2,0,0)
        def panel(col,x,y,z,w,h,d,k=4):
            softbox(col,C+A@V((x,y,z)),(w,h,d),min(11,d*.9),k,A,.35,20)
        panel(navy,0,0,0,69,103,30)
        panel(gold,0,0,20,67,100,16)
        panel('102f50',0,6,37,56,81,7)
        atom(C+A@V((0,21,48)),42,(X,Z,-Y),aqua)
        for i in range(7):
            h=[6,10,14,9,13,16,6][i]
            panel('00efff',i*12-36,h-58,46,3,h,2,6)
        for i in [-1,1]:oval(steel,C+A@V((i*46,-87,38)),5,4)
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
    return mix(mix('f49468','ffc591',min(1,(y-1376)/78)),'fc6c51',w)
loft(skin,faceRings,48,1,.87,sculpt,skinDye)
for s in [-1,1]:
    oval(skin,(s*135,1484,12),(29,43,25),1,16,10,rot(.21,0,-s*.2))
    oval(blush,(s*149,1486,27),(14,27,13),1,12,8)
    tube(skin,[(s*141,1462,38,3),(s*150,1484,40,6),(s*145,1496,39,4),(s*137,1499,37,1)],1,1,7)
    for x,y,z,r in [(71,1471,132,2.4),(84,1465,124,1.9),(92,1473,119,2.3)]:
        oval('c46948',(x*s,y,z),r,1,7,4)
    # Brows
    tube('fff8f1',[(s*19,1562,146,4),(s*43,1574,144,14),(s*69,1575,134,13),(s*106,1565,114,2)],1,2,8,3)
    part('Eye'+str(s),'Head',(s*58,1514,135))
    A=rot(0,s*.37,s*.055);o=V((s*58,1514,132))
    def eye(c,p,r,k=7,n=18,m=9):
        oval(c,o+A@V((p[0]*s,p[1],p[2])),r,k,n,m,A)
    eye('5f2d2c',(0,2,-1),(33,33,10))
    eye('fff5e4',(0,-1,1),(32,30,11))
    eye('23182a',(-4,-1,9),(23,29,8))
    eye('14717c',(-4,-4,12),(20,24,7))
    eye('42d5c7',(-4,-13,15),(16,14,4))
    eye('14182a',(-4,3,16),(15,21,5))
    eye('fffeee',(-5-6*s,12,21),(7,8,2.8),6,10,6)
    eye('edffff',(-3+10*s,-11,20),(3,3,2),6,8,5)
    tube('311b26',[(*tuple(o+A@V((s*x,y,z))),r) for x,y,z,r in [(-32,2,2,1),(-22,24,5,3),(0,32,5,4),(25,23,4,4.7),(34,6,0,3),(39,10,-1,1)]],1,2,6)
    part('Head')
loft('ffa777',[(1463,5,6,0,147),(1468,12,9,0,148),(1474,10,12,0,149),(1495,4,4,0,142)],14,1,paint=lambda c,p,a,t,j:mix('d36543','ffc08b',j*.6))

part('Head')
oval('843b33',(0,1427,133),(36,14,7),1,18,8)
for i,p in enumerate(cur['v'][-162:]): p.y+=10*(p.x/36)**2
oval('fe916a',(0,1421,139),(23,7,3),1)
for s in [-1,1]:
    C=V((s*63,1512,157))
    hoop('ffb035',C,unit((1,0,-.24*s))*53,Y*53,5,4,40,8)
    tube(gold,[(s*113,1515,144),(s*139,1514,90),(s*151,1523,20),(s*145,1498,-12)],4,4)
    tube(pearl,[(s*3,1462,149,10),(s*34,1458,161,23),(s*72,1447,152,22),(s*105,1446,129,12),(s*120,1463,114,1)],1,2,14,4,Y,.85)
    tube('e99670',[(s*89,1501,121,1),(s*100,1494,111,2),(s*110,1492,100,1)],1,1,6)
tube(gold,[(-13,1516,171),(0,1520,176),(13,1516,171)],4,4)
oval('ff9966',(0,1479,167),(30,24,29),1,20,12)
def cap(p,a,j):
    p.y+=(max(0,cos(a))*159+36*sin(a)**2)*[1,.9,.68,.39,.2,.08,0,0][j]
    return p
loft('c0bfd2',[(1405,75,92,0,-23),(1434,119,124,0,-22),(1487,148,146,0,-20),(1558,158,158,0,-16),(1631,160,159,0,-11),(1695,131,135,0,-10),(1726,90,90,0,-8),(1740,41,40,0,-5)],32,2,fn=cap)
def lock(path,c,norm,thin=.52,sub=3,glint=.85):
    normal=unit(norm);v=(V(path[1][:3])-V(path[0][:3])).normalized()
    side=v.cross(normal).normalized()
    def copperPaint(col,p,a,t,j):
        lit=1.04+.115*cos(a)-.05*sin(a*2)
        h=exp(-((t-.44+.06*sin(a))/.19)**2)*max(0,cos(a-.59))**6
        return mix(col*lit,'fffefa',glint*(.35*h+.05*max(0,cos(a*3))**5))
    tube(c,path,1,2,11,sub,side,thin,paint=copperPaint)
def point(a,r,y,w):return (sin(a)*r,y,cos(a)*r-11,w)

# Soft, swept white waves, a low nape and a high broken curl.
for i in range(16):
    a=1.19+i*(tau-2.38)/15
    dy=42*sin(a)**2+15*sin(i*3)
    lock([point(a-.18,116,1610,31),point(a-.12,148,1550,58),point(a,152,1470+dy,47),point(a+.12,170,1443+dy,22),point(a+.3,181,1469+dy,1)],'d8d6e4',(sin(a),0,cos(a)),.68)
for i in range(14):
    a=.93+i*(tau-1.86)/13
    y=1547+22*sin(i*2)
    lock([point(a-.3,74,1693,26),point(a-.19,131,1664,66),point(a,160,y+38,62),point(a+.05,193,y,36),point(a+.07,227,y+8,18),point(a+.17,244,y+41,1)],['f8f6fa','fff9f3','e9e9fc'][i%3],(sin(a),.25,cos(a)),.74)
for i in range(8):
    a=i*tau/8
    lock([point(a-.6,16,1695,18),point(a-.38,76,1722,64),point(a,134,1675,54),point(a+.3,171,1660,24),point(a+.47,190,1694,1)],pearl,(sin(a),.7,cos(a)),.72)
lock([(-28,1658,113,24),(39,1706,111,59),(58,1763,85,48),(19,1812,67,28),(-37,1815,66,12),(-61,1790,77,1)],'fffaf1',(0,0,1),.87,4)
lock([(4,1668,105,27),(-57,1698,96,41),(-106,1738,69,23),(-100,1780,47,1)],pearl,(0,.2,1),.71,4)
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
(out/'kolbe.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/'kolbe.blend').resolve()),compress=True)
