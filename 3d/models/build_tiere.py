"""Stoffmon fauna, Y up, face +Z. Run with Python 3 and numpy. Units below in dm."""
import json, struct
from pathlib import Path
from math import sin,cos,pi,radians
import numpy as np
out=Path(__file__).resolve().parent/'tiere'
out.mkdir(parents=True,exist_ok=True)
ink='252337'; white='fffafa'; cream='ffe8bd'; amber='ffad33'; coal='443249'
sides=(-1,1)
def start(name):
    global g,b,nodes,cache,motion,title,low,offset
    title=name;offset={0:0}
    nodes=[dict(name=name,children=[])]
    g=dict(asset=dict(version='2.0',generator='Stoffmon Fauna'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,meshes=[],accessors=[],bufferViews=[],materials=[dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.78))])
    b=bytearray();cache={};motion=[];low=1e6

def acc(data,t,d='<f4'):
    a=np.asarray(data,dtype=d)
    i=len(g['accessors'])
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes))
    b.extend(a.tobytes());b.extend(bytes(-len(b)%4))
    info=dict(bufferView=i,componentType={'<f4':5126,'<u2':5123,'u1':5121}[d],type=t,count=len(a))
    if d=='u1':info.update(normalized=True)
    if d=='<f4':info.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
    g['accessors'].append(info)
    return i

def mesh(c):
    if c in cache:return cache[c]
    if not cache:
        v=[[0,-1,0]];tri=[]
        for j in range(1,8):
            a=pi*(j/8-.5)
            for i in range(12):
                h=i*pi/6
                v.append([sin(h)*cos(a),sin(a),cos(h)*cos(a)])
                k=len(v)-1;l=k+1 if i<11 else k-11
                if j==1:tri.extend([0,l,k])
                else:tri.extend([k-12,l-12,k,l-12,l,k])
                if j==7:tri.extend([k,l,85])
        v.append([0,1,0])
        cache[None]=(acc(v,'VEC3'),acc(tri,'SCALAR','<u2'),np.array(v))
    p,idx,v=cache[None]
    rgb=np.array(list(bytes.fromhex(c)))/255
    rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    colors=np.rint(np.outer(.91+.09*v[:,1],rgb)*255)
    ca=acc(np.c_[colors,np.full(len(v),255)],'VEC4','u1')
    m=0
    if title=='gluehwuermchen' and c=='fcff74':
        m=len(g['materials']);g['materials'].append(dict(emissiveFactor=[.85,.94,.13],pbrMetallicRoughness=dict(metallicFactor=0)))
    cache[c]=len(g['meshes'])
    g['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=p,NORMAL=p,COLOR_0=ca),indices=idx,material=m)]))
    return cache[c]

def add(n,parent):
    i=len(nodes);nodes.append(n);nodes[parent].setdefault('children',[]).append(i);return i
def joint(name,xyz,axis,idle,move,phase=0,parent=0):
    i=add(dict(name=name,translation=list(xyz)),parent)
    offset[i]=offset[parent]+xyz[1]
    motion.append((i,axis,idle,move,phase))
    return i
def ball(c,x,y,z,w,h=None,d=None,rx=0,rz=0,p=0):
    global low
    a,b=radians(rx)/2,radians(rz)/2
    q=[sin(a)*cos(b),sin(a)*sin(b),cos(a)*sin(b),cos(a)*cos(b)]
    r=[w,h or w,d or w]
    add(dict(mesh=mesh(c),scale=r,translation=[x,y,z],rotation=q),p)
    v=cache[None][2]*r
    yy=(v[:,1]*cos(2*a)-v[:,2]*sin(2*a))*cos(2*b)+v[:,0]*sin(2*b)
    low=min(low,yy.min().item()+y+offset[p])
def eyes(x,y,z,r,p=0):
    for s in sides:
        ball(ink,s*x,y,z,r,r*1.23,r*.83,p=p)
        ball(white,s*x-r*.22,y+r*.48,z+r*.67,r*.31,p=p)
def finish(scale=.1):
    nodes[0].update(scale=[scale]*3,translation=[0,-low*scale,0])
    if motion:
        g['animations']=[]
        for m,name in enumerate(('Idle','Move')):
            an=dict(name=name,samplers=[],channels=[])
            times=acc(np.linspace(0,2.4 if not m else .64,25),'SCALAR')
            for i,axis,slow,fast,phase in motion:
                vals=[]
                for j in range(25):
                    a=radians((fast if m else slow)*sin((j%24)*pi/12+phase))/2
                    q=[0,0,0,cos(a)];q[axis]=sin(a);vals.append(q)
                an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=i,path='rotation')))
                an['samplers'].append(dict(input=times,output=acc(vals,'VEC4')))
            g['animations'].append(an)
    g['buffers']=[dict(byteLength=len(b))]
    h=json.dumps(g,separators=(',',':'),allow_nan=False).encode();h+=b' '*(-len(h)%4)
    glb=struct.pack('<4sIIII',b'glTF',2,len(h)+len(b)+28,len(h),0x4e4f534a)+h+struct.pack('<II',len(b),0x004e4942)+b
    assert len(glb)<150000
    (out/(title+'.glb')).write_bytes(glb)
    print(title,len(glb))

def bird(name,body,wing,tip,head,scale):
    start(name);duck=name=='ente';eagle=name=='adler';dove=name=='taube'
    ball(body,0,0,0,1.08,1.02,1.85)
    ball(cream,0,-.32,.37,.93,.78,1.51)
    for s in sides:
        for i in range(3):
            ball(tip if i==2 else wing,s*(.14+i*.28),.24,-1.98+i*.15,.28,.16,1.11,14)
        if duck:
            j=joint('Paddel'+str(s),(s*.54,-.54,-.68),0,8*s,43*s)
            ball(amber,0,-.43,0,.12,.54,.11,p=j)
            ball(amber,0,-.9,.18,.38,.09,.55,p=j)
            ball(wing,s*.88,.04,-.42,.37,.65,1.18,13)
            ball('3868cc',s*1.17,.08,-.64,.13,.25,.58,13)
            continue
        j=joint('Flügel'+str(s),(s*.69,.32,0),2,s*13,s*53)
        for i in range(6):
            ball(tip if i<4 else wing,s*(3.46-.31*i),-.01,.79-.47*i,1.85-i*.13,.145,.32,rz=-s*(5+i),p=j)
        ball(wing,s*1.9,.12,.04,1.91,.34,1.16,p=j)
        ball(body,s*1.14,.28,.14,1.42,.37,1.05,p=j)
        for i in range(4):ball(cream if not dove else coal,s*(2.48-i*.16),.37,.68-i*.44,.65,.1,.245,p=j)
    j=joint('Kopf',(0,.82,1.31),1,16,5)
    ball(head,0,0,0,.88,.86,.92,p=j)
    if duck or dove:ball(white if duck else '50bea9',0,-.48,-.05,.81,.21,.79,p=j)
    if not duck:
        for i in range(3):ball(head,0,.57,-.4-i*.19,.28,.22,.58,15+i*8,p=j)
    eyes(.47,.1,.7,.165,j)
    ball(amber,0,-.18,.98,.59 if duck else .36,.175 if duck else .26,.63,p=j)
    ball('de6425',0,-.31,.99,.51 if duck else .3,.118,.52,p=j)
    if eagle:
        ball(amber,0,-.29,1.46,.17,.27,.15,p=j)
        for s in sides:ball(white,s*.46,.34,.72,.34,.09,.18,rz=14*s,p=j)
    finish(scale)
bird('vogel','4cbce7','337dd0','303581','54cdf0',.045)
bird('adler','885139','633e34','38283b',white,.18)
bird('taube','a59eb8','7e7796',coal,'645788',.069)
bird('ente','b97543','8a4c39',coal,'18966c',.098)

start('schmetterling')
for s in sides:
    j=joint('Flügel'+str(s),(s*.1,.05,0),2,17*s,61*s)
    for a,z,r,c in [(1.52,1,1.54,'ff8737'),(1.13,-1.23,1.16,'df4271')]:
        for f,y,col in [(1,0,ink),(.83,.045,c),(.83,-.045,c)]:
            ball(col,s*a,y,z,r*f,.074,1.25*f,p=j)
        for i in range(4):
            t=i*.62-.93
            ball(cream,s*(a+r*.9*cos(t)),0,z+1.1*sin(t),.1,.09,.1,p=j)
        ball('512c69',s*a,0,z,.47,.136,.54,p=j)
        ball('67e4e6',s*a,0,z,.27,.16,.29,p=j)
    ball(ink,s*.29,.44,1.48,.055,.59,.056,32,-s*22)
    ball(amber,s*.48,.86,1.78,.13)
ball(ink,0,0,0,.23,.28,1.39)
ball(coal,0,.08,1,.43)
eyes(.21,.17,1.35,.105)
finish(.021)
start('gluehwuermchen')
for i in range(7):
    j=joint('Licht'+str(i),(.98*sin(4*i),.3*(i%3),.95*cos(4*i)),1,32,55,i)
    ball('fcff74',0,0,-.23,.092,.1,.165,p=j)
    ball(ink,0,0,-.06,.079,p=j)
    for s in sides:ball('b0faff',s*.088,.044,-.1,.095,.025,.071,rz=s*29,p=j)
finish(.42)

for eel in (False,True):
    start('zitteraal' if eel else 'fisch')
    blue='254675' if eel else 'ff8031'
    accent='60fff3' if eel else 'f33535'
    ball(blue,0,0,.53,.64,.64 if eel else .99,1.25)
    ball(cream,0,-.23 if eel else -.52,.73,.58,.47,1.01)
    eyes(.48,.1,1.29,.17)
    ball(coal,0,-.1,1.76,.14,.044,.035)
    for s in sides:ball(accent,s*.64,-.25,.04,.47,.14,.58,rz=s*24)
    if eel:
        j=0
        for i in range(9):
            j=joint('Welle'+str(i),(0,0,-.51 if i else .1),1,3,9,i*.61,j)
            r=.6-i*.046
            ball(blue,0,0,-.51,r,r,.83,p=j)
            for s in sides:ball(accent,s*r*.91,.06,-.51,.064,.083,.32,rx=28*(-1)**i,p=j)
    else:
        ball(white,0,0,.22,.66,1.01,.31)
        ball(blue,0,0,-.52,.47,.74,.87)
        ball(accent,0,.83,.14,.19,.52,.62,-22)
    j=joint('Flosse',(0,0,-.65 if eel else -1.12),1,13,35,5.49 if eel else 0,j if eel else 0)
    for s in sides:ball(accent,0,s*.3,-.48,.16,.31,.71,rx=36*s,p=j)
    finish(.18 if eel else .065)

def legs(color,paw,height,spacing,depth,w,reach,short=False):
    for s in sides:
        for t in sides:
            j=joint('Pfote'+str((s,t)),(s*spacing,height,t*depth),0,1.8*s*t,29*s*t)
            ball(color,0,-height*.35,0,w,height*.56,w*1.1,p=j)
            ball(paw,0,-height*.84,.09,w*.91,height*.24,reach,p=j)
            if short:
                for i in (-1,0,1):ball(cream,i*.14,-height*.9,.09+reach*.81,.05,.052,.17,p=j)
pink='f59199'
for name,c,alt,scale in [('katze','ed8539','b9472d',.13),('hase','b97c51','8f5436',.109),('schneehase','f6f7ff','a6c8e3',.113),('eichhoernchen','cf4b27','8b3524',.082)]:
    start(name);cat=name=='katze';sq=name=='eichhoernchen';snow=name=='schneehase'
    bib=white if snow else cream
    ball(c,0,1.38,0,1,1.02,1.64)
    ball(bib,0,1.17,.76,.83,.88,1.11)
    legs(c,bib,1.05,.55,.92,.35,.51)
    j=joint('Kopf',(0,2.14,1.19),1,15,4)
    ball(c,0,0,0,1.12,.99,1,p=j)
    for s in sides:
        if cat or sq:
            for i in range(5):
                r=.46-i*.084
                ball(c,s*(.63+i*.044),.63+i*.19,-.06,r,r+.07,.74*r,p=j)
            ball(pink,s*.72,.87,.115,.218,.36,.113,rz=-s*13,p=j)
            if cat:
                for i in range(2):
                    ball(alt,s*.98,.03-.21*i,.25,.17,.073,.29,rz=8*s,p=j)
                    ball(coal,s*.94,-.37-.14*i,.903,.46,.021,.022,rz=s*(5-18*i),p=j)
                ball(alt,s*.25,.73,.6,.095,.23,.11,rz=-s*14,p=j)
                for i in range(3):ball(alt,s*.85,1.75,-.53+i*.43,.14,.39,.118,rz=s*24)
        else:
            rx= -20 if snow else -9
            ball(alt,s*.68,1.62,-.25,.354,1.31,.28,rx,-s*(26 if snow else 14),p=j)
            ball(pink,s*.68,1.62,-.126,.236,1.09,.194,rx,-s*(26 if snow else 14),p=j)
            ball(c,s*.68,1.2,-.91,.54,.87,.73)
        ball(bib,s*.251,-.31,.886,.36,.323,.24,p=j)
        ball(pink,s*.727,-.16,.728,.15,.076,.064,p=j)
    eyes(.5,.087,.885,.177,j)
    ball(coal if sq else 'c84e65',0,-.116,1.123,.163,.096,.105,p=j)
    if not cat:ball(white,0,-.59,1.009,.122,.161,.07,p=j)
    j=joint('Schweif',(0,1.57,-1.27),2,17,28)
    if cat:
        for i in range(10):
            ball(bib if i>7 else alt if i%3==1 else c,0,.24*i,-.88*sin(i*.27),.221,p=j)
    elif sq:
        ball(alt,0,.83,-.59,.66,1.54,.72,-24,p=j)
        ball(c,0,1.95,-.69,.783,1.08,.93,32,p=j)
        ball(c,0,2.21,-.13,.718,.71,.86,p=j)
        ball(bib,0,1.97,.28,.59,.56,.58,p=j)
    else:ball(white,0,.13,-.39,.51,p=j)
    finish(scale)
start('kuh')
ball(white,0,1.86,0,1.16,1.13,1.93)
legs(white,coal,1.49,.72,1.23,.31,.39)
ball(pink,0,.9,-.85,.56,.46,.71)
for s in sides:
    for t in sides:ball('d9647d',s*.23,.49,t*.21-.85,.09,.19,.09)
    ball(ink,s*.94,2.19,s*.47,.278,.65,.71)
    ball(ink,s*.97,1.67,-s*.85,.165,.41,.42)
ball(ink,0,2.73,-.84,.77,.24,.68)
j=joint('Schwanz',(0,2.29,-1.68),2,26,43)
ball(white,0,-.69,-.32,.11,.88,.116,23,p=j)
ball(coal,0,-1.43,-.65,.24,.41,.21,p=j)
ball('a61f36',0,2.28,1.29,1.13,.41,.78)
ball(amber,0,1.72,1.98,.28,.31,.23)
j=joint('Kopf',(0,2.75,1.97),0,11,7)
ball(white,0,0,0,1.14,1.11,.96,p=j)
ball(ink,.55,.21,.56,.536,.65,.34,p=j)
for s in sides:
    ball(ink,s*1.19,.47,0,.589,.27,.25,rz=s*14,p=j)
    ball(pink,s*1.27,.49,.136,.37,.16,.135,rz=s*14,p=j)
    ball(cream,s*.79,.94,-.06,.185,.49,.19,rz=-s*29,p=j)
    ball(white,s*.5,.135,.82,.24,.295,.171,p=j)
    ball(coal,s*.34,-.4,1.358,.088,.108,.056,p=j)
ball(pink,0,-.42,.911,.89,.54,.47,p=j)
eyes(.5,.131,.973,.148,j)
finish(.38)

start('maulwurf')
ball(coal,0,.69,0,1,.76,1.61)
legs(coal,pink,.54,.78,.85,.39,.48,True)
j=joint('Schnauze',(0,.82,1.13),0,15,8)
ball(coal,0,0,0,.859,.726,.78,p=j)
ball('b89289',0,-.09,.58,.58,.42,.629,p=j)
ball(pink,0,.092,1.161,.25,.21,.19,p=j)
eyes(.49,.19,.642,.102,j)
for s in sides:
    for i in range(3):ball(cream,s*.599,-.053-.115*i,.91,.44,.018,.017,rz=s*(12-14*i),p=j)
finish(.055)

start('salamander')
ball(ink,0,.56,0,.61,.52,1.61)
legs(ink,ink,.423,.671,.905,.23,.281,True)
ball(ink,0,.71,1.48,.926,.54,.79)
for s in sides:
    ball(amber,s*.54,.98,1.746,.368,.31,.34)
    for i in range(5):ball('ffdf28',s*.316,.93-abs(i-2)*.037,.89-i*.48,.176,.136,.209)
eyes(.541,1.038,1.994,.179)
j=0
for i in range(9):
    j=joint('Schweif'+str(i),(0,-.026,-.292) if i else (0,.55,-1),1,4,11,i*.55,j)
    r=.433-i*.043
    ball(amber if i%3==1 else ink,0,0,0,r,r,.415,p=j)
finish(.041)
start('frosch')
green='4cae5a'
ball(green,0,.791,0,.973,.781,1.12)
ball('dee986',0,.688,.382,.896,.676,.929)
legs(green,amber,.612,.773,.641,.23,.319,True)
j=joint('Kopf',(0,1.312,.56),0,8,13)
ball(green,0,.123,0,1.11,.591,.862,p=j)
ball('dee986',0,-.11,.133,1.066,.406,.752,p=j)
for s in sides:
    ball(green,s*.583,.541,.204,.486,.499,.462,p=j)
    ball('ffbc38',s*.583,.605,.431,.384,.39,.323,p=j)
    ball('278552',s*.912,.553,-.532,.422,.533,.881,-24)
    ball(coal,s*.244,.026,.87,.301,.027,.039,rz=s*9,p=j)
eyes(.583,.626,.721,.235,j)
finish(.052)

for n in range(1,4):
    start('wolke_'+str(n))
    ball('e5f3ff',0,0,0,4,.684,1.89)
    for i in range(7+n):
        t=i/(6+n)
        h=.488+(1-abs(t*2-1))*(1.12+.567*sin(11*t+n*3))
        ball('f9fdff',6.5*t-3.25,.431*h,.517*cos(7*t+n),1.18,h,1.584)
    finish(1+n*.27)
