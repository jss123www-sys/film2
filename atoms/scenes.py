# "שם עם אטומים" (name with atoms), line B, 23.12.2026. Prefix = exitsign helpers (our desk/backdrop, worn, pemit, grain...), tail = exitsign tail.
# Units 1 = 10 cm, desk top z=0 for lab shots; macro shots are an abstract black studio (atoms ~0.5 units apart).
import os, math, random
HERE=os.path.dirname(os.path.abspath(__file__))
_s=open(os.path.join(HERE,'..','exitsign','scenes.py')).read()
_pre=_s[:_s.index("\nif SCN==1:")]; _tail=_s[_s.index("def clear_shadows2():"):]
_pre=_pre.replace("XD=os.path.dirname(os.path.abspath(__file__));","XD=%r;"%os.path.join(HERE,'..','exitsign'),1)
exec(_pre)
random.seed(31)
GREEN_A=(0.12,0.75,0.2); ORANGE=(1.0,0.42,0.04); CYAN=(0.1,0.9,1.0)
def tor(loc,R,r,m,seg=48,rs=8,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,major_radius=R,minor_radius=r,major_segments=seg,minor_segments=rs,rotation=rot); t=bpy.context.object; t.data.materials.append(m)
    for p in t.data.polygons: p.use_smooth=True
    return t
def atom_mat(name,col,rough=0.28):
    return worn(name,col,rough,dark=tuple(c*0.45 for c in col),scale=60,bumps=(('noise',700,0.25,None),))
def lattice(nx=26,ny=34,sp=0.52,jit=0.0,seed=1,skip=(),tint=1.0,z0=0.0,cx=0.0,cy=0.0):
    """Ni surface: rows of green balls; skip = set of (i,j) removed"""
    rr=random.Random(seed); G=atom_mat("atomG",tuple(c*tint for c in GREEN_A))
    for i in range(nx):
        for j in range(ny):
            if (i,j) in skip: continue
            x=cx+(i-nx/2)*sp+(0.5*sp if j%2 else 0); y=cy+(j-ny/2)*sp*0.88
            sph((x+rr.uniform(-jit,jit),y+rr.uniform(-jit,jit),z0+rr.uniform(-jit,jit)*0.5),(0.21,0.21,0.19),G,16)
    return
def orange_atom(loc,r=0.24,es=3.0):
    return sph(loc,(r,r,r*0.95),emat("orangeA",(1.0,0.3,0.03),es*0.35,rough=0.22),32)
def macro_black():
    macro_set()
    l=light('AREA',(-3,-5,5),260,(0.9,0.95,1.0),size=4); aim(l,(0,0,0)); l=light('AREA',(5,2,3),110,(1.0,0.6,0.3),size=3); aim(l,(0,0,0))
def seg7(c,d,h,m_on,m_off,on):
    """7-segment digit at c (x,z) on plane y=c[1]; on = set of segment names"""
    x,y,z=c; t=h*0.12; w=h*0.5
    segs={"a":(0,h/2,w,t),"g":(0,0,w,t),"d":(0,-h/2,w,t),"f":(-w/2,h/4,t,h/2),"b":(w/2,h/4,t,h/2),"e":(-w/2,-h/4,t,h/2),"c":(w/2,-h/4,t,h/2)}
    for k,(dx,dz,sx,sz) in segs.items(): box("seg",(x+dx,y,z+dz),(sx,t,sz),m_on if k in on else m_off,0.0)
DIG={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"}
# pixel font 5x7 for I B M
FONT={"I":["11111","00100","00100","00100","00100","00100","11111"],"B":["11110","10001","10001","11110","10001","10001","11110"],"M":["10001","11011","10101","10101","10001","10001","10001"]}
def word_cells(letters="IBM",gap=1):
    cells=[]; ox=0
    for L in letters:
        g=FONT[L]
        for r,row in enumerate(g):
            for c,ch in enumerate(row):
                if ch=="1": cells.append((ox+c,6-r))
        ox+=5+gap
    return cells,ox-gap
def cryostat(loc=(0,0,0),k=1.0):
    x,y,z=loc
    M=worn("cryoS",(0.62,0.64,0.68),0.28,dark=(0.3,0.31,0.34),scale=12,metal=0.9); CU=worn("cryoCu",(0.78,0.42,0.22),0.25,dark=(0.4,0.2,0.1),scale=10,metal=0.9)
    cyl((x,y,2.0),1.1,4.0,M,seg=48); cyl((x,y,4.3),0.8,0.6,M,seg=48); cyl((x,y,1.1),1.25,0.2,M,seg=48)
    for q in range(6): tor((x,y,0.6+q*0.55),1.12,0.05,CU,seg=48,rs=8)
    for q in range(12):
        a=q*math.pi/6; cyl((x+1.18*math.cos(a),y+1.18*math.sin(a),1.1),0.05,0.22,MET2,seg=10) if False else cyl((x+1.18*math.cos(a),y+1.18*math.sin(a),1.1),0.05,0.22,CU,seg=10)
    cyl((x-1.5,y-0.3,2.0),0.1,2.6,CU,seg=12); box("pipeT",(x-0.8,y-0.3,3.3),(1.6,0.2,0.2),CU,0.05)
    # frost patches
    F=worn("frostW",(0.9,0.95,1.0),0.9,dark=(0.7,0.78,0.85),scale=40,bumps=(('noise',300,0.8,None),))
    for q in range(int(18*k)):
        a=random.uniform(0,6.28); sph((x+1.13*math.cos(a),y+1.13*math.sin(a),random.uniform(0.4,3.7)),(0.12,0.04,0.12),F,8)
def gauge(loc,val="269",neg=True,k=1.0):
    x,y,z=loc
    box("gbody",(x,y,z),(2.6,0.4,1.3),worn("gaugeB",(0.06,0.06,0.07),0.4),0.06); box("gscr",(x,y-0.22,z),(2.3,0.04,0.95),pemit("gscrM",(0.01,0.03,0.02),0.5),0.0)
    ON=pemit("segOn",(0.2,1.0,0.35),4.0*k); OFF=pemit("segOff",(0.02,0.08,0.03),0.4)
    if neg: box("minus",(x-0.95,y-0.25,z),(0.28,0.04,0.07),ON,0.0)
    for n,ch in enumerate(val): seg7((x-0.35+n*0.55,y-0.25,z),0,0.62,ON,OFF,set(DIG[ch]))
def stm(loc=(0,0,0),needle_z=1.5,glow=1.0):
    x,y,z=loc
    M=worn("stmM",(0.5,0.52,0.56),0.35,dark=(0.22,0.23,0.26),scale=12,metal=0.8); CY=pemit("stmGlow",CYAN,5.0*glow)
    box("base",(x,y,0.25),(3.2,2.4,0.5),M,0.08); cyl((x,y,2.2),0.35,3.8,M,seg=32); box("arm",(x+0.9,y,3.9),(2.0,0.5,0.4),M,0.05)
    box("head",(x+1.7,y,3.6),(0.7,0.7,0.9),M,0.06); cyl((x+1.7,y,needle_z+0.9),0.03,2.0,worn("needleM",(0.55,0.6,0.7),0.15,metal=1.0),seg=8)
    # cyan outline: thin emissive bars along the silhouette edges
    for (a,b,c) in ((3.2,0.04,0.04),):
        pass
    for dx in (-1.6,1.6): box("ol",(x+dx,y-1.2,0.25),(0.04,0.04,0.5),CY,0.0)
    box("ol",(x,y-1.2,0.5),(3.2,0.04,0.04),CY,0.0); box("ol",(x,y-1.2,0.0),(3.2,0.04,0.04),CY,0.0)
    for dx in (-0.35,0.35): box("ol",(x+dx,y-0.36,2.2),(0.04,0.04,3.8),CY,0.0)
    box("ol",(x+0.9,y-0.27,4.1),(2.0,0.04,0.04),CY,0.0); box("ol",(x+0.9,y-0.27,3.7),(2.0,0.04,0.04),CY,0.0)
    light('POINT',(x+1.7,y-1.0,3.6),80*glow,CYAN,size=0.5)
def cells_world(cells,sp=0.52,x0=-1.2,y0=-1.8):
    return [(x0+c*sp+(0.0),y0+r*sp*0.88) for c,r in cells]
cells,WW=word_cells()
if SCN==1:      # hook: low glide over the green lattice, one orange atom glowing, shallow DOF
    macro_black(); lattice(30,40,0.52,0.0,1,skip={(14,20)},cx=0,cy=0)
    orange_atom((0.0-0.26*0,(20-20)*0.52*0.88,0.2),0.26,3.5)
    cp=lerp((-3.2,-5.5,1.1),(-1.6,-3.8,0.9),eo(U)); camera(cp,(0.0,0.0,0.1),lens=60,fstop=2.0,focus=6.0)
elif SCN==2:    # lab wide: our desk + cryostat + gauge
    desk(w=40,dd=26); setdress(); sunblinds(0.3); lights(0.6); rimstrips(0.6,cx=0.5)
    cryostat((0.0,0.8,0)); gauge((2.6,-0.6,1.2),"266"); 
    for q in range(5): box("book",(-3.5+q*0.15,1.4,0.3+q*0.0),(0.12,0.9,0.6),worn("bk%d"%q,(0.2+q*0.1,0.2,0.3),0.6),0.0)
    cp=lerp((3.8,-9.0,3.4),(1.6,-7.2,3.0),eo(U)); camera(cp,(0.2,0.8,2.2),lens=34,fstop=5.0,focus=8.0)
elif SCN==3:    # gauge close-up counting -266 -> -269, frost on the copper behind
    desk(w=40,dd=26); sunblinds(0.3); lights(0.6); rimstrips(0.6,cx=0.5); cryostat((0.0,1.6,0),1.2)
    v=int(round(wv(266,269,ss2(U)))); gauge((0.7,-0.2,2.0),str(v),k=1.2)
    cp=lerp((1.4,-6.2,2.3),(1.0,-5.2,2.1),eo(U)); camera(cp,(0.7,-0.2,2.0),lens=40,fstop=2.8,focus=5.6)
elif SCN==4:    # warm vs cold: left half jitters (warm tint), right half still (cold, bluish)
    macro_black()
    for g_ in range(3):   # warm side: each atom drawn 3 times, jittered = blur
        lattice(14,34,0.52,0.11,2+g_,skip=set(),tint=1.0,cx=-3.9)
    lattice(14,34,0.52,0.0,3,skip=set(),tint=0.6,cx=3.9)
    sph((0.0,0.0,1.5),(0.06,0.06,3.5),pemit("divider",(1,1,1),1.0),8)
    l=light('AREA',(-6,-3,4),160,(1.0,0.35,0.15),size=3); aim(l,(-3.9,0,0)); l=light('AREA',(6,-3,4),160,(0.3,0.6,1.0),size=3); aim(l,(3.9,0,0))
    cp=lerp((0.0,-6.5,3.4),(0.0,-5.5,2.9),eo(U)); camera(cp,(0,0,0.0),lens=40,fstop=4.0,focus=6.0)
elif SCN==5:    # STM wide on the desk
    desk(w=40,dd=26); setdress(); sunblinds(0.3); lights(0.5); rimstrips(0.5,cx=0.5); dim(0.7)
    stm((0,0.6,0),glow=1.0)
    cp=lerp((-3.8,-8.2,2.6),(3.0,-8.0,3.2),eo(U)); camera(cp,(0.6,0.6,2.3),lens=34,fstop=5.0,focus=8.5)
elif SCN==6:    # needle over the orange atom (shallow DOF); needle descends
    macro_black(); lattice(26,34,0.52,0.0,4,skip={(13,17)},cx=0,cy=0)
    orange_atom((0.0,0.0,0.2),0.26,3.5)
    nz=lerp((0.0,),(1.0,),eo(U))[0]+0.15
    cn=cyl((0.0,0.0,nz+1.6),0.02,3.0,worn("needle6",(0.55,0.6,0.7),0.15,metal=1.0),seg=12); tipc=sph((0,0,nz),(0.045,0.045,0.12),worn("tip6",(0.55,0.6,0.7),0.15,metal=1.0),12)
    light('POINT',(0.0,-0.3,0.8),60,(1.0,0.5,0.1),size=0.3)
    cp=lerp((-1.8,-3.6,1.4),(-0.9,-2.6,1.1),eo(U)); camera(cp,(0,0,0.55),lens=70,fstop=1.8,focus=2.9)
elif SCN==7:    # needle drags the atom, a groove marked behind it
    macro_black()
    t=eo(U); ax=lerp((-2.0,),(2.0,),t)[0]; ay=-0.6+0.2*math.sin(t*3.1)
    lattice(34,30,0.52,0.0,5,skip=set(),cx=0,cy=0)
    orange_atom((ax,ay,0.2),0.26,4.0)
    G2=worn("groove",(0.02,0.1,0.03),0.8)
    for q in range(14):
        qq=q/13*t; gx=lerp((-2.0,),(ax,),qq/max(t,1e-3) if t>0 else 0)[0]; sph((gx,-0.6+0.2*math.sin(qq*3.1),-0.05),(0.1,0.1,0.04),G2,8)
    cyl((ax,ay,2.0),0.02,3.5,worn("needle7",(0.55,0.6,0.7),0.15,metal=1.0),seg=12); sph((ax,ay,0.5),(0.05,0.05,0.14),worn("tip7",(0.55,0.6,0.7),0.15,metal=1.0),12)
    light('POINT',(ax,ay-0.3,0.9),70,(1.0,0.5,0.1),size=0.3)
    cp=lerp((ax-1.4,-3.6,1.7),(ax+0.2,-3.4,1.5),eo(U)); camera(cp,(ax,ay,0.3),lens=50,fstop=2.2,focus=3.6)
elif SCN in (8,9):   # letters filled by orange atoms; 9 = complete word, pull back
    macro_black(); sp=0.52
    wc=cells_world(cells,sp,-WW*sp/2,-1.6)
    n=len(wc); k=n if SCN==9 else int(n*ss2(U))
    skip={ (int(round((x/sp)+30/2-0.5*0)),0) for x,y in []}
    lattice(40,40,0.52,0.0,6)
    OR=emat("orangeA",(1.0,0.3,0.03),1.2,rough=0.22)
    for q,(x,y) in enumerate(wc):
        if q<k: sph((x,y,0.2),(0.26,0.26,0.25),OR,16)
        elif q==k: sph((x-0.5*(1-ss2((U*n)%1)),y-0.3,0.2),(0.26,0.26,0.25),OR,16)
    light('AREA',(0,-2.0,3.5),180,(1.0,0.5,0.15),size=5); 
    if SCN==8: cp=lerp((0.0,-3.5,10.5),(0.0,-2.0,9.0),eo(U)); camera(cp,(0.0,-0.2,0.0),lens=30,fstop=4.0,focus=10.0)
    else: cp=lerp((0.0,-2.5,8.5),(0.0,-6.0,12.5),eo(U)); camera(cp,(0.0,-0.2,0.0),lens=30,fstop=5.0,focus=11.0)

elif SCN==10:   # tweezers vs sharpened needle: needle tip ends in ONE atom, tweezers jaws are thousands of atoms wide
    macro_black(); lattice(30,24,0.52,0.0,7,cx=0,cy=2.0)
    M=worn("tw",(0.55,0.6,0.7),0.15,metal=1.0)
    for sx in (-1,1): box("jaw",(sx*(2.6-1.4*ss2(U)),-1.0,2.0),(1.4,0.9,3.6),M,0.08,rot=(0,math.radians(sx*-10),0))
    cone=cyl((0.0,-1.0,2.0),0.01,0.01,M,seg=3); cone.hide_render=True
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=0.5,radius2=0.0,depth=2.8,location=(0.0,-1.0,1.9)); cc=bpy.context.object; cc.data.materials.append(M); cc.rotation_euler=(math.pi,0,0)
    sph((0.0,-1.0,0.45),(0.12,0.12,0.12),M,16); orange_atom((0.0,-1.0,0.2),0.2,3.5)
    light('POINT',(0.0,-1.6,0.7),60,(1.0,0.4,0.1),size=0.3)
    cp=lerp((-2.0,-12.0,3.4),(0.0,-9.2,2.4),eo(U)); camera(cp,(0.0,-1.0,1.5),lens=40,fstop=5.6,focus=9.5)
elif SCN==11:   # steel chamber on the desk, pump pipe, gauge: air sucked out
    desk(w=40,dd=26); setdress(); sunblinds(0.3); lights(0.6); rimstrips(0.6,cx=0.5)
    S_=worn("steelC",(0.5,0.52,0.56),0.3,dark=(0.2,0.2,0.24),scale=14,metal=0.9)
    cyl((0,0.8,2.0),1.7,3.4,S_,seg=64); cyl((0,0.8,3.9),1.2,0.5,S_,seg=64); cyl((0,-0.9,2.2),0.55,0.5,S_,rot=(math.radians(90),0,0),seg=32)
    for q in range(16):
        a=q*math.pi/8; cyl((1.75*math.cos(a)*0.0+0.0+1.4*math.cos(a),0.8+1.4*math.sin(a),3.7),0.07,0.12,worn("bolt",(0.25,0.25,0.28),0.4,metal=1.0),seg=8)
    tor((0,-0.9,2.2),0.62,0.08,S_,seg=32,rs=8,rot=(math.radians(90),0,0))
    for q in range(6): box("pipe",(2.4+q*0.0,0.8,1.0+q*0.0),(0.01,0.01,0.01),S_,0.0)
    cyl((2.6,0.8,1.0),0.2,5.0,worn("pipeS",(0.78,0.42,0.22),0.25,dark=(0.4,0.2,0.1),scale=10,metal=0.9),rot=(0,math.radians(90),0),seg=16); box("pump",(5.4,0.8,0.9),(1.6,1.4,1.8),worn("pumpB",(0.1,0.25,0.5),0.4),0.1)
    gauge((-3.2,-0.5,1.4),"000",neg=False,k=0.8)
    cp=lerp((4.5,-12.0,4.4),(1.6,-10.0,3.8),eo(U)); camera(cp,(1.4,0.8,2.2),lens=32,fstop=5.0,focus=11.5)
elif SCN==12:   # current map: a cyan arc of current leaks from the tip and hops over atoms, drawing a glowing bump line behind
    macro_black(); lattice(34,20,0.52,0.0,8,skip={(17,10)},cy=1.0)
    CY=pemit("curC",CYAN,5.0); n=60
    for q in range(n):
        x=-3.6+q*7.2/n; h=0.34+0.2*math.cos((x/0.52)*math.pi*2*0.5)**2 if False else 0.12+0.1*abs(math.sin(x/0.52*math.pi))
        if q/n<ss2(U)*1.0: sph((x,-0.3,0.3+h+0.9),(0.05,0.05,0.05),CY,8)
    tx=-3.6+ss2(U)*7.2; cyl((tx,-0.3,2.6),0.02,3.2,worn("needle12",(0.55,0.6,0.7),0.15,metal=1.0),seg=12)
    light('POINT',(tx,-0.5,1.3),150,CYAN,size=0.3)
    cp=lerp((-2.6,-3.6,1.7),(2.4,-3.4,1.7),eo(U)); camera(cp,(tx*0.6,-0.3,0.9),lens=45,fstop=2.4,focus=3.7)
elif SCN==13:   # grain of salt next to the clock: the atoms would take many universe ages
    desk(w=40,dd=26); setdress(); sunblinds(0.3); lights(0.6); rimstrips(0.6,cx=0.5)
    SW=worn("saltW",(0.95,0.95,0.93),0.35,dark=(0.8,0.82,0.85),scale=40,bumps=(('noise',600,0.5,None),))
    box("grain",(0,-0.8,0.45),(0.9,0.9,0.9),SW,0.08,rot=(0.2,0.1,0.5)); [box("g2",(1.2+q*0.5,-0.6+q*0.2,0.07),(0.14,0.14,0.14),SW,0.03,rot=(0.3,0.2,q)) for q in range(6)]
    cp=lerp((2.6,-7.2,2.4),(0.9,-5.4,1.5),eo(U)); camera(cp,(0.0,-0.8,0.45),lens=50,fstop=3.2,focus=6.2)
elif SCN==14:   # sneeze: the finished letters are blown off the lattice
    macro_black(); sp=0.52; wc=cells_world(cells,sp,-WW*sp/2,-1.6); lattice(40,40,0.52,0.0,6)
    OR=emat("orangeA",(1.0,0.3,0.03),1.2,rough=0.22); k_=ss2(max(0.0,(U-0.3)/0.7)); rr7=random.Random(9)
    for q,(x,y) in enumerate(wc):
        vx=rr7.uniform(-1,1); vy=rr7.uniform(0.3,2.0); sph((x+vx*k_*7,y+vy*k_*9,0.2+rr7.uniform(0.5,3)*k_),(0.26,0.26,0.25),OR,16)
    light('AREA',(0,-2.0,3.5),180,(1.0,0.5,0.15),size=5)
    cp=lerp((0.0,-3.5,9.5),(0.2,-4.0,9.0),eo(U)); camera(cp,(0.0,-0.2,0.0),lens=30,fstop=4.0,focus=10.0)

exec(_tail)
