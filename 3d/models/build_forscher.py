"""Build the Kristallbucht researcher in Blender (4.3).
blender -b -t 4 --python-exit-code 1 -P forscher.py -- ./build
Coordinates are millimetres, Y up, face towards +Z. One mesh per moving
part. The GLB is cut directly from Blender mesh data, with baked vertex
pigments, a material mask and two transform animation clips.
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
    softbox(navy,(s*182,660,0),(18,77,64),12,R=rot(0,0,-s*.06))
    softbox('455778',(s*196,702,0),(10,32,63),7,R=rot(0,0,-s*.06))
    softbox(dark,(s*208,682,0),(5,30,13),3,n=10)
    oval(gold,(s*214,673,0),(3,6,6),4,8,4)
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
    softbox(honey,(x+78*s,161,-8),(8,28,21),5,3,n=10)
    oval(gold,(x+87*s,157,-8),(3,7,7),4,8,4)
# Jacket base, placket, hem, belt and sewn pocket edges.
part('Torso','Hips',(0,930,0))
hem(cloth,[(857,177,115),(865,187,127),(887,185,126),(945,169,112),(982,161,107),(1010,159,112),(1027,167,119),(1040,165,116),(1098,154,110),(1169,170,123),(1243,184,121),(1294,186,109),(1317,157,99),(1353,78,70)],32,.92,3.8)
band('d1ae8d',0,0,876,189,129,11,0,n=28)
band(dark,0,0,976,176,120,56,3,n=28)
band(leather,0,0,978,179,123,36,3,n=28)
buckle((0,978,128),35,23,5)
tube(gold,[(-9,978,131),(34,978,131)],4,4,6)
# Teal undershirt triangle with turned-up lapels
tube('177183',[(0,1009,114,5),(0,1110,117,43),(0,1207,126,69),(0,1290,117,80),(0,1325,96,63)],1,0,14,2,X,.17)
for s in [-1,1]:
    tube(cream,[(5*s,1005,115,5),(50*s,1104,119,16),(80*s,1218,122,28),(92*s,1290,110,34),(74*s,1325,93,26)],1,0,10,2,X,.36)
    tube('b18a69',[(0,1010,120),(32*s,1103,128),(52*s,1204,134),(60*s,1290,123)],2.3,4,6)
    tube('b99273',[(s*148,1065,54),(s*114,1091,91),(s*85,1118,106)],4,n=6)
    softbox(honey,(s*122,973,92),(20,38,10),4,3,rot(0,s*.60,0))
    oval(gold,(s*127,969,101),5,4,8,4)
    # Padded shoulder straps with brass adjusters
    path=[(157*s,1002,52,21),(146*s,1101,72,27),(141*s,1200,95,31),(153*s,1292,76,32),(143*s,1315,24,33),(143*s,1304,-74,31),(142*s,1236,-149,31)]
    tube(dark,path,1,3,12,3,X,.45)
    tube(honey,[(s*158,1002,62,14),(s*150,1102,82,21),(s*146,1203,107,25),(s*156,1294,92,26),(s*149,1337,21,25),(s*149,1313,-72,23),(s*146,1243,-155,22)],1,3,10,3,X,.28)
    buckle((s*146,1135,102),22,17,3.8,R=rot(.21,s*.24,0))
    for j in range(3):oval('ffcb7c',(s*146,1169+14*j,110+j*2),3.1,4,7,4)
# Neck, hood with a draped V over the bag and a warm neckerchief.
loft(skin,[(1282,57,51,0,6),(1370,57,52,0,13),(1440,69,60,0,15)],22,1)
def drape(p,a,j):return p+V((4*sin(3*a+j*.36),-55*(.5-.5*cos(a))**2+12*sin(2*a+.5*j),0))
loft(navy,[(1280,99,103,0,-56),(1309,142,151,0,-67),(1332,181,160,0,-54),(1352,189,160,0,-42),(1371,175,154,0,-34),(1385,162,152,0,-27),(1407,169,147,0,-25),(1421,148,139,0,-24),(1400,99,108,0,-16),(1360,73,88,0,-13)],36,0,.92,drape,lambda c,p,a,t,j:mix(c,indigo,[0,.1,.48,.62,0,.4,.88,1,.04,.05][j]))
loft('ee6426',[(1255,55,49,0,86),(1299,95,83,0,54),(1326,122,110,0,37),(1337,116,111,0,39),(1347,115,99,0,42),(1361,104,87,0,46),(1366,77,76,0,27)],26,0,.9,lambda p,a,j:p+Y*(-24*cos(a)+7*sin(2*a+.6*j)),lambda c,p,a,t,j:c*(.82 if j in (0,3) else 1.13 if j==5 else 1))
tube(gold,[(0,1192,154),(0,1255,152),(2,1280,138)],3,4,6)
oval(gold,(0,1194,156),(23,23,7),4)
oval('13bdd5',(0,1194,164),(15,15,4),6)
# Sleeves, field-team patches, gloves with separate fingers.
for s,tag in [(-1,'R'),(1,'L')]:
    part('Arm'+tag,'Torso',(s*190,1264,0))
    def arm(rows):return [(y,w,d,s*x,z) for y,w,d,x,z in rows]
    hem('fae8cc',arm([(958,63,70,249,-15),(989,86,87,242,-19),(1006,90,92,243,-23),(1020,77,79,240,-24),(1044,91,93,232,-20),(1064,87,84,229,-18),(1078,79,80,230,-17),(1148,81,87,220,-13),(1221,82,89,206,0),(1261,80,84,195,0),(1292,62,69,178,-3),(1310,39,47,168,-3)]),22,.95,6)
    patch=(s*302,1168,-18)
    U=V((0,0,-s)); VV=unit((-s*.19,1,0));W=U.cross(VV)
    A=Matrix((U,VV,W)).transposed()
    softbox(honey,V(patch)-W*6,(46,54,10),8,3,A,.43)
    softbox(navy,patch,(42,50,8),6,0,A,.41)
    atom(V(patch)+W*9,33,(U,VV,W),'ffcf66')
    part('Cuff'+tag,'Arm'+tag,(s*246,970,-17))
    loft(skin,arm([(759,36,37,283,31),(807,42,44,274,20),(863,51,55,263,0),(922,56,57,255,-9),(967,59,59,248,-16),(1005,45,46,242,-22)]),18,1)
    hem('2f4871',arm([(872,61,59,262,-6),(882,70,72,261,-6),(904,68,66,259,-8),(916,73,71,258,-10),(927,66,67,255,-12),(943,78,79,252,-15),(960,80,81,248,-16),(978,72,75,246,-20),(993,70,73,245,-22)]),20,.94,5)
    band('457396',s*252,-12,928,77,78,19,0,.95,20,s*11)
    part('Hand'+tag,'Cuff'+tag,(s*278,781,25))
    band(dark,s*280,24,780,54,56,62,3,.84,16,s*10)
    band(honey,s*277,20,798,57,58,18,3,.84,16,s*10)
    softbox(gold,(s*334,777,26),(6,21,24),5,4)
    softbox(ink,(s*340,777,26),(5,17,19),4,4)
    oval(aqua,(s*346,777,26),(3,11,11),6,10,5)
    loft('61332d',arm([(670,29,44,297,48),(681,44,56,296,49),(716,45,62,292,40),(748,38,53,286,31),(771,37,41,282,27)]),16,3,.86)
    for j in range(4):
        z=7+27*j;dy=[12,1,0,9][j]
        tube(skin,[(s*306,691,z,13),(s*303,656+dy,z+5,13),(s*282,636+dy,z+9,12),(s*264,642+dy,z+11,8)],1,1,8,2,Z,.91)
        tube(dark,[(s*310,705,z,14),(s*311,682,z+4,15),(s*303,665+dy,z+6,14)],1,3,8,2,Z,1.3)
    tube(skin,[(s*272,737,65,21),(s*260,713,89,19),(s*250,684,99,15),(s*250,675,96,7)],1,1,10,2)
    tube(leather,[(s*285,732,55,26),(s*269,718,82,24),(s*262,700,95,21)],1,3,9)
# Backpack, stitched panel, register straps, cork-stoppered vials.
part('Bag','Torso',(0,1255,-126))
softbox(dark,(0,1090,-213),(191,198,90),42,3,power=.35,n=28)
softbox('974c2f',(0,1091,-227),(187,192,87),36,3,power=.28,n=24)
softbox('253454',(0,1092,-252),(163,184,86),34,0,n=24)
softbox(leather,(0,984,-301),(151,77,49),24,3,n=22)
softbox('394360',(0,974,-324),(138,53,33),16,0,n=20)
tube(edge,[(-147,935,-335),(-88,927,-351),(0,926,-354),(88,927,-351),(147,935,-335)],4,3,n=6)
# Handle and enamel face
tube(dark,[(-66,1266,-229,16),(-57,1325,-226,17),(0,1334,-227,18),(57,1325,-226,17),(66,1266,-229,16)],1,3,10,3,Z,.71)
tube(edge,[(-56,1327,-231),(0,1344,-229),(56,1327,-231)],4,3)
softbox('ba5d2f',(0,1153,-310),(156,133,44),24,3,rot(-.115),.24,n=26)
softbox(gold,(0,1152,-337),(139,119,23),19,4,rot(-.115),.25,n=24)
softbox(dark,(0,1150,-345),(135,116,22),17,3,rot(-.115),.25,n=24)
softbox('142844',(0,1148,-355),(123,107,18),13,4,rot(-.115),.31,n=24)
softbox('14416b',(0,1147,-368),(106,92,9),9,5,rot(-.115),.44,n=22)
atom((0,1144,-380),87,(X,V((0,.993,-.115)),V((0,-.115,-.993))))
for s in [-1,1]:
    for j in [-1,1]:oval('ffd486',(s*105,1150+90*j,-369-10*j),6,4,8,4)
    softbox(dark,(s*107,987,-352),(22,74,10),8,3)
    softbox(honey,(s*107,983,-363),(15,68,6),4,3)
    buckle((s*107,1009,-371),20,17,4)
    oval(gold,(s*107,945,-371),5,4,9,5)
    for j in range(6):
        tube('f8ae64',[(s*144,1074+j*30,-350-j*3),(s*144,1085+j*30,-351-j*3)],1.9,3,5,1)
    softbox(dark,(s*175,1143,-285),(17,143,32),13,3,rot(-.07),.51)
    buckle((s*176,1184,-319),14,18,3.8,steel)
    tube(leather,[(s*188,1096,-180,12),(s*160,963,-147,15),(s*151,937,-66,20),(s*172,940,23,21),(s*161,1006,64,18)],1,3,8,3,Y,.37)
    # A lit sample, dark meniscus, reflected stripe and metal ferrule.
    x=s*215;z=-239
    softbox(dark,(x,984,z),(53,60,55),19,3,power=.55)
    band(honey,x,z,1020,57,61,44,3,.77)
    band(gold,x,z,1039,58,62,7,4,.77)
    loft('3d7697',[(1034,42,42,x,z),(1052,44,44,x,z),(1157,43,43,x,z),(1166,42,42,x,z),(1178,28,28,x,z),(1201,27,27,x,z)],16,5)
    col='00dfff' if s<0 else 'ffb412'
    band(col,x,z,1083,45,45,76,6,1)
    band('a1faff' if s<0 else 'fff396',x,z,1121,45,45,8,6,1)
    band(steel,x,z,1194,40,40,26,4)
    band(snow,x,z,1202,41,41,5,4)
    band(leather,x,z,1217,30,30,23,3)
    band(edge,x,z,1228,31,31,6,3)
    for a in [-.48,1.09]:
        tube('defaff',[(x+45*s*cos(a),1059,z+45*sin(a),2),(x+45*s*cos(a),1136,z+45*sin(a),4),(x+40*s*cos(a),1162,z+40*sin(a),1)],1,6,5)
# Loose end of the left adjustment strap.
tube('552c29',[(135,991,-307,13),(146,937,-308,14),(158,877,-321,13),(170,820,-309,11),(171,806,-306,9)],1,3,8,2,X,.31)
buckle((166,840,-318),15,13,3,steel,rot(-.22,0,.13))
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
    tube('57231b',[(s*24,1554,146,2),(s*43,1562,143,6),(s*69,1566,134,5),(s*95,1556,118,1)],1,2,8,3)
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
tube('8d382a',[(-34,1445,137,1.2),(-21,1440,139,2.7),(0,1437,138,3),(22,1442,138,2.8),(33,1450,138,1)],1,1,7,3)
tube('ffbf95',[(-10,1431,135,1),(0,1430,135,1),(11,1431,135,1)],1,1,5)
# Chestnut hair. A shaped cap and swept tapered locks with warm painted edges.
coffee='46202a';copper='a24a23'
def cap(p,a,j):
    p.y+=(max(0,cos(a))*159+36*sin(a)**2)*[1,.9,.68,.39,.2,.08,0,0][j]
    return p
loft('502329',[(1405,75,92,0,-23),(1434,119,124,0,-22),(1487,148,146,0,-20),(1558,158,158,0,-16),(1631,160,159,0,-11),(1695,131,135,0,-10),(1726,90,90,0,-8),(1740,41,40,0,-5)],32,2,fn=cap)
def lock(path,c,norm,thin=.52,sub=3,glint=.85):
    normal=unit(norm);v=(V(path[1][:3])-V(path[0][:3])).normalized()
    side=v.cross(normal).normalized()
    def copperPaint(col,p,a,t,j):
        lit=.81+.31*cos(a)-.17*sin(a*2)
        h=exp(-((t-.44+.06*sin(a))/.19)**2)*max(0,cos(a-.59))**6
        return mix(col*lit*.86,'ff9943',glint*(.35*h+.05*max(0,cos(a*3))**5))
    tube(c,path,1,2,11,sub,side,thin,paint=copperPaint)
def point(a,r,y,w):return (sin(a)*r,y,cos(a)*r-11,w)
# Nape wisps are shorter at the sides. Their silhouette should not
# intersect the goggle strap above them.
for i in range(17):
    a=1.54+(tau-3.08)*(i+.32+.41*rng.random())/17
    sign=1 if a<3 else -1
    rise=48*sin(a)**2+15*rng.random()
    P=[point(a-.2*sign,126,1515+rise*.35,29),point(a-.08*sign,144,1480+rise*.27,31),point(a+.06*sign,134,1440+rise*.47,20),point(a+.12*sign,114+rng.random()*12,1396+rise,1)]
    lock(P,rng.choice(['662a20','4c2020','58221d','5c251d']),(sin(a),-.2,cos(a)),.52,3,.50)
for i in range(13):
    a=1.12+(tau-2.24)*(i+.28+.41*rng.random())/13
    off=-.84 if i%4==0 else .9
    rise=63*sin(a)**2+37*rng.random()
    P=[point(a-.19*off,129,1608,24),point(a-.22*off,158,1538+rise*.44,44),point(a,158,1484+rise*.34,32),point(a+.20*off,143+13*rng.random(),1411+rise,1)]
    lock(P,rng.choice(['6b2b1d','632319','80341a','6c2c19']),(sin(a),-.1,cos(a)),.47,3,.7)
for i in range(12):
    a=1.22+3.84*(i+.33)/12
    P=[point(a-.43,138,1651,35),point(a-.23,152,1601,41),point(a+.06,159,1565+13*sin(3*a),28),point(a+.17,164,1543+12*sin(2*a),1)]
    lock(P,['60291c','72331f','883d24'][i%3],(sin(a),.24,cos(a)),.52,3,.54)
for i in range(11):
    a=1.05+(tau-2.10)*(i+.27+.48*rng.random())/11
    sign=1 if i%4!=3 else -.6
    end=1589+43*rng.random()
    P=[point(a-.47*sign,62,1714,30),point(a-.4*sign,130,1677+19*sin(4*a),53),point(a-.1*sign,159,1640+10*cos(a),43),point(a+.15*sign,171,end+11,16),point(a+.34*sign,175+rng.random()*20,end,1)]
    lock(P,rng.choice(['743021','8b3c21','5a201d','793019']),(sin(a),.23,cos(a)),.55,3,.67)
# Windswept crown. Varied lengths and asymmetrical tapered tips.
for i in range(10):
    a=tau*i/10+.3
    P=[point(a-.7,29,1699,29),point(a-.52,74,1731+6*sin(3*a),48),point(a-.18,129,1708+7*cos(a),41),point(a+.12,166,1671+5*sin(a),15),point(a+.27,186,1671+27*cos(4*a),1)]
    lock(P,['894022','70301e','904023','74301f'][i%4],(sin(a)*.5,.9,cos(a)*.5),.59,3)
for p,c in [
    ([(-46,1699,1,36),(-48,1743,-7,42),(-21,1771,-16,28),(39,1784,-27,1)],'823521'),
    ([(0,1700,38,43),(48,1741,39,42),(110,1757,42,19),(133,1780,47,1)],'9a4122'),
    ([(-70,1694,65,41),(-74,1732,68,31),(-101,1757,66,19),(-143,1759,67,1)],'9b4424'),
    ([(7,1718,-32,41),(46,1752,-44,37),(77,1764,-84,18),(82,1793,-108,1)],'77331d')]:
    lock(p,c,(0,.6,1),.6)
# Fringe crosses the temples in front of the band.
for s in [-1,1]:
    def sweep(P,c,norm,t=.55):lock([(s*x,y,z,r) for x,y,z,r in P],c,(s*norm[0],norm[1],norm[2]),t)
    sweep([(98,1649,79,31),(131,1601,73,42),(137,1532,58,25),(136,1486,54,1)],'532021',(.91,0,.4))
    sweep([(24,1669,122,31),(86,1624,126,34),(115,1578,113,26),(115,1521,102,1)],'763122',(.62,.11,.86))
    sweep([(101,1683,84,38),(137,1650,104,34),(150,1603,90,23),(179,1583,88,1)],'994524',(.85,.21,.53))
lock([(-86,1684,91,36),(-34,1637,139,41),(34,1603,146,29),(71,1572,139,1)],'723021',(0,.2,1))
lock([(20,1663,108,27),(-14,1610,148,40),(-62,1593,151,23),(-89,1558,126,1)],'8b3821',(0,.3,1))
# Leather goggle band and two convex blue lenses on the hairline.
for s in [-1,1]:
    def arcpath(y,r=7):return [(s*x,h+y,z,r) for x,h,z in [(106,1636,129),(145,1616,107),(180,1593,51),(187,1570,-20),(170,1559,-101),(117,1553,-159),(54,1547,-185),(0,1545,-191)]]
    tube(ink,arcpath(0,20),1,3,10,3,Y,.32)
    tube('97512d',arcpath(1,10),1,3,8,3,Y,.91)
    for i in [3,4,5]:
        x,y,z,r=arcpath(0)[i];oval(gold,(x*1.05,y,z*1.047),4.4,4,8,4)
    softbox(gold,(s*188,1599,59),(9,23,14),5,4,rot(.23,s*.28,0),n=12)
    C=V((s*65,1648,143));A=rot(-.39,s*.41,0)
    ax=A@X;ay=A@Y;az=A@Z
    oval(dark,C,(72,67,24),3,22,10,A)
    hoop(honey,C+az*9,ax*63,ay*60,10,4,28,8)
    hoop('ffc476',C+az*16,ax*61,ay*57,6,4,30,7)
    hoop(ink,C+az*17,ax*53,ay*50,6,3,28,6)
    oval('185588',C+az*17,(50,47,17),5,24,12,A,paint=lambda c,p,a,t,j:mix('39e4fa','132651',.54+(p.y-C.y)/87))
    tube('baf8ff',[C+ax*x+ay*y+az*z for x,y,z in [(-37,11,29),(-25,26,30),(-11,34,29),(6,34,29)]],3.7,6,6)
    oval(snow,C+ax*27+ay*26+az*29,5,6,8,4)
tube(honey,[(-14,1645,173),(-9,1657,176),(10,1657,176),(14,1645,173)],9,3,9)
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
# Looping pose tracks. The cycle starts at right heel strike.
gait=[
 (-.53,.28,.13),(-.40,.53,-.14),(-.18,.50,-.34),(.09,.43,-.51),
 (.31,.33,-.46),(.49,.27,-.24),(.60,.33,-.12),(.59,.59,-.20),
 (.48,.94,-.29),(.26,1.31,-.26),(-.07,1.47,-.18),(-.38,1.39,-.11),
 (-.62,1.20,-.06),(-.73,.98,-.10),(-.74,.65,-.01),(-.66,.39,.09)]
def pose(i,run):
    t=i*tau/16
    if run:
        down=[-.057,-.080,-.043,-.021,-.004,.012,.014,-.006][i%8]
        f={'Hips':(.0,-.093*cos(t),-.04*sin(t)), 'Torso':(-.14,.213*cos(t+.28),.061*sin(t)),
           'Bag':(.035+.055*cos(2*t-.4),0,.035*sin(t+.3)),
           'Head':(.12+.026*sin(2*t),-.119*cos(t),-.04*sin(t))}
        shift=(.021*sin(t),down,0)
    else:
        f={'Hips':(0,-.033*sin(t),.012*cos(t)),'Torso':(-.021+.019*sin(t),.059*sin(t+.3),-.024*cos(t)),
           'Bag':(.009*sin(t-.76),0,.009*cos(t)),
           'Head':(.023+.042*sin(t+.51),.112*sin(t-.63)+.028,-.033*cos(t+.2))}
        shift=(.008*cos(t),-.009+.005*sin(t),0)
    for s,tag in [(-1,'R'),(1,'L')]:
        h,b,k=gait[(i+(8 if s>0 else 0))%16] if run else ((-.083,.15,-.068) if s<0 else (-.008,.109,-.101))
        f['Thigh'+tag]=(h,0,s*(.018 if run else .031))
        f['Shin'+tag]=(b,0,0)
        f['Boot'+tag]=(k,.1*s,0)
        swing=-s*cos(t+.39)
        f['Arm'+tag]=(.47*swing+.13 if run else .05+.042*sin(t+s*.71),s*.09,s*(.135 if run else .062+.023*sin(t)))
        f['Cuff'+tag]=(-.95+.12*swing if run else -.10+.031*sin(t-.4),s*-.18,s*-.085)
        f['Hand'+tag]=(-.096 if run else -.04,0,-s*.035)
    return f,shift
doc['animations']=[]
for running in (False,True):
    clip=dict(name='Run' if running else 'Idle',samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration=.566 if running else 4.3
    frameTimes=accessor([(duration*i/16,) for i in range(17)],'SCALAR',limits=True)
    poses=[pose(i%16,running) for i in range(17)]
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
(out/'forscher.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/'forscher.blend').resolve()),compress=True)
