import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("SCN","1")
exec(open(os.path.join(HERE,'scenes_t.py')).read().split("\nSC=int(")[0])
from mathutils import Matrix
# ---------------- render quality ----------------
S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.02
S.cycles.max_bounces=6; S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=3; S.cycles.transmission_bounces=2
S.cycles.sample_clamp_indirect=4.0
S.view_settings.exposure=-0.45
SP=1.12; GAP=1.0; CUT=8.12          # narration is sped up by SP, title gap inserted at CUT (audio seconds)
t=float(os.environ.get("TS","0"))    # video seconds
tc=CUT/SP
if t<tc: a=t*SP; gu=-1.0
elif t<tc+GAP: a=CUT; gu=(t-tc)/GAP
else: a=(t-GAP)*SP; gu=-1.0
def ss(x0,x1,x):
    x=max(0.0,min(1.0,(x-x0)/(x1-x0))); return x*x*(3-2*x)
def lerp(p,q,k): return Vector(p)*(1-k)+Vector(q)*k
def pulse(x0,x): return math.exp(-(x-x0)*7) if x>=x0 else 0.0
TR=Matrix.Rotation(-math.pi/2,4,'Z')    # track space (+Y = travel) -> world (+X)
def root_collect(before,rot=True):
    r=bpy.data.objects.new("root",None); bpy.context.collection.objects.link(r)
    for o in list(bpy.data.objects):
        if o not in before and o.parent is None and o is not r: o.parent=r
    if rot: r.rotation_euler=(0,0,-math.pi/2)
    return r
def tcam(loc,tgt,lens=30,fstop=4.0,shake=Vector((0,0,0))): return camera(TR@Vector(loc)+shake,TR@Vector(tgt),lens=lens,fstop=fstop)
CL=2.6; MH=2.2; VL=11.0
litC=mat("litC",(0.05,0.5,1.0),0.3,emit=(0.05,0.55,1.0),es=1.6); litO=mat("litO",(1.0,0.35,0.05),0.3,emit=(1.0,0.35,0.05),es=1.6)
def beam2(coil=None):
    """coil(k,yk) -> (scale 0..1, lit 0/1/2)"""
    y0=-29.0; L=58.0
    box("flange",(0,y0+L/2,(ZF0+ZF1)/2),(9.4,L,ZF1-ZF0),steel,0.07)
    box("stem",(0,y0+L/2,(ZF0+0.4)/2),(2.0,L,ZF0-0.4),steel,0.06)
    box("plinth",(0,y0+L/2,0.25),(5.6,L,0.5),dsteel,0.1)
    for k in range(10):
        for sx in (-1,1): cyl((sx*2.2,y0+1.0+k*6.2,0.56),0.22,0.14,steel,seg=6)
    for k in range(5): box("rib",(0,y0+5+k*12,(ZF0+0.4)/2),(2.3,0.5,ZF0-0.6),dsteel,0.08)
    if coil:
        for k in range(22):
            yy=y0+1.5+k*2.6; sc,lit=coil(k,yy)
            if sc<=0.02: continue
            for sx in (-1,1):
                box("pc",(sx*4.95,yy,(ZF0+ZF1)/2),(0.5*sc,1.7*sc,0.8*sc),red if k%2==0 else blue,0.08*sc)
                for j in range(5): box("pw",(sx*4.95,yy-0.68*sc+j*0.34*sc,(ZF0+ZF1)/2),(0.62*sc,0.16*sc,0.92*sc),copper,0.05*sc)
                if lit: box("glow",(sx*5.3,yy,(ZF0+ZF1)/2),(0.08,2.0,1.15),litC if lit==1 else litO,0.02)
def vehicle2(y0,gap,side_mag=False,sensor=0.0,beams=False,dz=0.0,tilt=0.0,glowgap=False):
    before=set(bpy.data.objects); L=VL
    zt=ZF0-gap; sb=zt-MH; bb=zt+CL
    for s in (-1,1):
        box("shelf",(s*3.75,y0+L/2,sb-0.45),(4.5,L,0.9),white,0.18)
        box("wall",(s*5.75,y0+L/2,(sb-0.9+bb)/2),(0.9,L,bb-sb+0.9),white,0.18)
        emag(s*3.6,y0+0.02,L-0.04,zt,MH)
        box("panel",(s*6.22,y0+L/2,(sb+bb)/2),(0.06,L-1.2,0.12),dsteel,0.02)
        for k in range(4): cyl((s*6.22,y0+1.5+k*2.7,sb+0.2),0.13,0.08,steel,(0,math.pi/2,0),10)
        if side_mag:
            for j,m in enumerate((red,blue,red,blue)): box("sm",(s*6.32,y0+L-4.4+j*1.05,ZF0+0.5),(0.3,0.95,0.9),m,0.06)
        if sensor>0.02:
            q=sensor
            box("sens",(s*1.45,y0+0.7,zt-0.75),(0.85*q,1.3*q,1.0*q),tealM,0.1*q); cyl((s*1.45,y0+0.03,zt-0.75),0.22*q,0.06,glowC,(math.pi/2,0,0),20)
            box("sarm",(s*2.0,y0+0.7,zt-1.0),(0.5*q,0.5*q,0.3*q),dsteel,0.05*q)
            if beams:
                for dx in (-0.14,0,0.14): tubeP([(s*1.45+dx,y0+0.5,zt-0.25),(s*1.45+dx,y0+0.5,ZF0)],0.028,glowC)
        if glowgap: box("gapglow",(s*3.6,y0+L/2,ZF0-gap/2),(1.7,L-0.3,0.05),glowC,0.02)
    box("body",(0,y0+L/2,bb+2.1),(12.4,L,4.2),white,0.55)
    box("trim",(0,y0+L/2,bb+0.5),(12.46,L-0.6,0.22),stripe,0.05)
    for k in range(4):
        for s in (-1,1): box("vent",(s*6.2,y0+2.0+k*2.4,bb+2.6),(0.07,1.5,0.5),dsteel,0.08)
    box("hatch",(0,y0+L/2,bb+4.22),(5.0,6.0,0.1),dsteel,0.05)
    g=bpy.data.objects.new("veh",None); bpy.context.collection.objects.link(g)
    for o in list(bpy.data.objects):
        if o not in before and o.parent is None and o is not g: o.parent=g
    g.location=(0,0,dz); g.rotation_euler=(0,tilt,0)
    return zt,sb,bb
def toys(ps):
    for i,(x,y) in enumerate(ps): toy(x,y,(yel,stripe,red)[i%3],1.0+0.15*(i%3),0.3+i)
def filings2(poles,avoid):
    rng=random.Random(5); me=bpy.data.meshes.new("fil"); bm=bmesh.new()
    for _ in range(2600):
        x=rng.uniform(-13,13); y=rng.uniform(-6.5,6.5); thr=rng.random(); jit=rng.uniform(-0.25,0.25); Ls=rng.uniform(0.8,1.25)
        if any(x0<x<x1 and y0<y<y1 for (x0,x1,y0,y1) in avoid): continue
        fx=fy=0.0
        for (px,py,q) in poles:
            dx,dy=x-px,y-py; d2=dx*dx+dy*dy+0.4; d=d2**0.5; fx+=q*dx/(d2*d); fy+=q*dy/(d2*d)
        m=math.hypot(fx,fy)+1e-9; k=min(1.0,m*40)
        if thr>min(1,m*14)*0.5: continue
        ang=math.atan2(fy,fx)*k+(1-k)*(thr*12.56)+jit*(1-k*0.7); ux,uy=math.cos(ang),math.sin(ang)
        Lh=0.55*Ls; hw=0.055; px_,py_=-uy,ux; vs=[]
        for (cx,cy) in ((x-ux*Lh,y-uy*Lh),(x+ux*Lh,y+uy*Lh)):
            for dzz in (0.0,0.09):
                for sgn in (-1,1): vs.append(bm.verts.new((cx+px_*hw*sgn,cy+py_*hw*sgn,dzz)))
        for f in [(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3),(0,4,5,1),(2,3,7,6)]: bm.faces.new([vs[i] for i in f])
    bm.to_mesh(me); o=bpy.data.objects.new("filings",me); bpy.context.collection.objects.link(o); o.data.materials.append(filM)
def sparks(c,n,e,seed=3,spread=3.0):
    rr=random.Random(seed)
    for k in range(n):
        an=rr.random()*6.28; r_=0.4+e*spread*rr.random()
        sph((c[0]+r_*math.cos(an),c[1]-rr.random()*1.5*e-0.2,c[2]+r_*math.sin(an)*0.6-e*e*1.5),(0.09,0.09,0.09),glowY,8)
def fill(loc=(-6,-16,1.5),e=1100,sz=14): light('AREA',loc,e,(1,0.92,0.8),size=sz,rot=(math.radians(82),0,math.radians(-20)))

# =========================== TIMELINE (a = narration seconds) ===========================
if a<4.05 and gu<0:                      # A: like poles pushed together spring apart
    L=7.0; w=3.0; h=2.4
    if a<2.45: g=6.2-5.2*ss(0.15,2.1,a)+0.07*math.sin(a*40)*ss(1.9,2.3,a)
    else: g=1.0+5.0*(1-math.exp(-(a-2.45)*4.5)*math.cos((a-2.45)*8))
    bar_magnet(-g/2-L/2,0,L,w,h,redleft=False); bar_magnet(g/2+L/2,0,L,w,h,redleft=True)
    filings2([(-g/2-L,0,-1),(-g/2,0,1),(g/2,0,1),(g/2+L,0,-1)],[(-g/2-L-0.2,-g/2+0.2,-w/2-0.2,w/2+0.2),(g/2-0.2,g/2+L+0.2,-w/2-0.2,w/2+0.2)])
    kk=0.55+0.45*ss(1.0,2.3,a)
    for yy in (-0.9,0,0.9):
        k=(1-abs(yy)*0.3)*kk
        for sgn in (-1,1):
            xn=sgn*g/2; xs=sgn*(g/2+L)
            tubeP([(xn,yy,h*0.55),(xn,yy*1.8,h+2.6*k),(xn+sgn*L*0.5,yy*1.8,h+3.8*k),(xs-sgn*0.2,yy*1.4,h+2.0*k),(xs,yy,h*0.55)],0.07,glowC)
    if a<2.35:
        for sgn in (-1,1): arrow((sgn*(g/2+L/2),-w/2-1.6,1.2),(-sgn,0,0),2.4,glowO,0.2)
    elif a>2.5:
        q=min(1.0,(a-2.5)*4)
        for sgn in (-1,1): arrow((sgn*(g/2+0.2),-w/2-1.6,1.2),(sgn,0,0),2.6*q+0.2,glowO,0.2)
    toys([(-11,9),(9,10),(13,7.5),(-3,11)])
    if a<2.3: k=ss(0,2.3,a); camera(lerp((-17,-15,9.5),(-14,-13.5,8.0),k),Vector((-0.6,0,-1.6)),lens=28,fstop=4.0)
    else: k=ss(2.3,4.05,a); camera(lerp((4,-15,4.2),(7,-17.5,5.6),k),Vector((0.3,0,1.6)),lens=25,fstop=4.0)
elif a<13.75:                            # B + title + C: magnet under something heavy; it flips and slams
    h=2.2; HOV=5.0
    bx=-24+24*ss(4.1,5.0,a)
    rise=11.0*(1-ss(4.9,6.2,a))
    bob=0.22*math.sin((t-5.5)*4.2)*ss(6.2,6.7,a)
    wob=ss(8.4,10.3,a)
    yaw=math.pi*ss(10.4,11.25,a); hop=1.1*math.sin(math.pi*max(0,min(1,(a-10.4)/0.85)))
    drop=(HOV-h)*ss(11.6,11.85,a)
    if a>=12.55:
        up=ss(12.55,12.9,a); yaw=math.pi*(1-up)+math.pi*ss(12.95,13.25,a); hop=0.8*math.sin(math.pi*max(0,min(1,(a-12.95)/0.3)))
        drop=(HOV-h)*(1-up)+(HOV-h)*ss(13.22,13.42,a)
    hit=max(pulse(11.85,a),pulse(13.42,a))
    eb=bar_magnet(bx,0,9,3.2,h,redleft=False); pre=1 if a<10.4 else 0
    eb.location.z+=hop; eb.rotation_euler=(0.10*wob*math.sin(a*13)*pre,0,yaw+0.07*wob*math.sin(a*17)*pre)
    grp=bpy.data.objects.new("grp",None); bpy.context.collection.objects.link(grp)
    et=bar_magnet(0,0,9,3.2,h,redleft=False,z=HOV,rot=(math.pi,0,0)); et.parent=grp
    for o in (box("block",(0,0,9.6),(12,7,4.6),white,0.6),box("btrim",(0,0,7.5),(12.06,7.06,0.25),stripe,0.05),
              box("rib",(-4.2,-3.52,9.6),(0.5,0.06,3.2),dsteel,0.02),box("rib",(4.2,-3.52,9.6),(0.5,0.06,3.2),dsteel,0.02),
              box("hatch",(0,0,11.92),(6,3.5,0.1),dsteel,0.05)): o.parent=grp
    gone=(drop>0.5)
    grp.location=(0,0,rise+bob-drop+0.25*hit*math.sin(a*60))
    grp.rotation_euler=(0.05*wob*math.sin(a*9)*(0 if gone else 1),0.07*wob*math.sin(a*11+1)*(0 if gone else 1)+0.03*hit,0)
    if (6.4<a<10.3) or (12.9<a<12.97):
        for sx in (-3,0,3):
            for sy in (-0.9,0.9): arrow((sx,sy,2.45),(0,0,1),1.6+0.5*math.sin(t*6+sx),glowC,0.1)
    if hit>0.12: sparks((0,-3.3,2.3),22,1-hit,spread=7)
    toys([(-11,6),(10.5,7.5),(-8,9),(13,-4),(-14,-5)])
    fill()
    sh=Vector((0.35*hit*math.sin(a*70),0,0.3*hit*math.cos(a*55)))
    if gu>=0:   # title: wide orbit over the whole table
        an=math.radians(-125+35*gu); R=70
        camera(Vector((R*math.cos(an),R*math.sin(an),26-4*gu)),Vector((0,0,2)),lens=30,fstop=5.6)
    elif a<8.12: k=ss(4.05,8.12,a); camera(lerp((-14,-22,9.0),(-9.5,-23,7.6),k),Vector((0,0,5.4)),lens=29,fstop=4.0)
    elif a<10.3: k=ss(8.12,10.3,a); camera(lerp((13,-21,7.6),(10.5,-19.5,6.6),k),Vector((0,0,4.8)),lens=30,fstop=4.0)
    elif a<12.55: k=ss(10.3,12.55,a); camera(lerp((5,-17,3.6),(2,-15.5,3.2),k)+sh,Vector((0,0,3.4-0.5*ss(11.5,12.0,a))),lens=27,fstop=4.0)
    else: k=ss(12.55,13.75,a); camera(lerp((-9,-21,6.5),(-6,-20,5.6),k)+sh,Vector((0,0,4.2)),lens=30,fstop=4.0)
elif a<61.8 or (a<63.9):                 # D..I: steel beam, hanging vehicle
    before=set(bpy.data.objects)
    y0v=-29.0; gap=0.55; dz=0.0; tilt=0.0; sens=0.0; beams=False; side=False; glowgap=False; coil=None; hit=0.0; shk=Vector((0,0,0))
    arrows=None; extra=[]
    GMAX=1.6
    if a<19.75:      # D
        y0v=-8+(-29+8)*ss(13.95,15.9,a)
        gap=GMAX-(GMAX-0.55)*ss(17.7,18.5,a)+0.04*math.sin(a*5)*ss(18.5,19,a)
        if a>17.6: arrows=(2.2,glowO,0.2)
    elif a<28.8:     # E
        if a<23.2: gap=0.62+0.3*math.sin((a-19.75)*2.2); arrows=(0.9+1.3*(0.95-gap)/0.6,glowO,0.14+0.12*(0.95-gap)/0.6)
        elif a<26.2:
            gap=0.62-0.6*ss(24.5,25.15,a)+ (0.34*math.sin((23.2-19.75)*2.2))*(1-ss(23.2,24.0,a)); gap=max(0.02,gap)
            hit=pulse(25.15,a); arrows=(1.6+2.0*ss(24.2,25.1,a),glowO,0.2+0.14*ss(24.2,25.1,a))
        else:
            up=ss(26.25,27.0,a); gap=0.02+0.95*up; fall=ss(27.75,28.0,a); gap+= (GMAX-0.97)*fall
            hit=pulse(28.0,a); tilt=0.05*hit*math.sin(a*40); arrows=(1.5-1.1*up,glowC if up>0.6 else glowO,0.18-0.1*up)
            if fall>0.3: arrows=None
    elif a<33.85:    # F: follow line, unstable bob
        y0v=-20; gap=0.62+0.42*math.sin(a*2.6)*math.sin(a*0.9); tilt=0.02*math.sin(a*3.1)
    elif a<43.0:     # G: sensor
        sens=ss(34.0,34.7,a)*(1+0.25*pulse(34.7,a)); beams=(a>35.2 and (int(t*30)%3!=0 or a>38.0))
        gap=0.55+0.38*math.exp(-(max(0,a-35.3))*0.9)*math.sin(a*6.0)
        if a>=40.3: y0v=-20; glowgap=True; gap=0.55+0.03*math.sin(a*3)
    elif a<56.6:     # H: propulsion coils
        sens=1.0; side=True; glowgap=True
        y0v=-22+2.6*ss(50.75,52.8,a)+10.4*ss(53.0,56.6,a)+0.0
        gap=0.55+0.03*math.sin(a*3)
        front=y0v+VL
        def coil(k,yy):
            sc=ss(47.0+k*0.075,47.35+k*0.075,a)*(1+0.2*pulse(47.35+k*0.075,a))
            if a<48.9: lit=0
            elif a<50.55: lit=(1+(k%2)) if (int(a*5)+k*7)%3==0 else 0
            else: lit=(1+(k%2)) if front+0.3<yy<front+0.3+2.7 else 0
            return sc,lit
    elif a<61.8:     # I: chasing, accelerating
        sens=1.0; side=True; glowgap=True; u=(a-56.6)/5.2
        y0v=-27+38*(0.25*u+0.75*u**2.4); gap=0.55+0.03*math.sin(a*3); front=y0v+VL
        def coil(k,yy): return 1.0,((1+(k%2)) if front+0.3<yy<front+0.3+2.7*(1+1.2*u) else 0)
    else:            # J0: tight tracking, coils rushing past
        sens=1.0; side=True; glowgap=True; u=(a-61.8)/2.1
        y0v=-12+((a-61.8)*(26+30*u))%5.2; gap=0.55+0.02*math.sin(a*9); front=y0v+VL
        def coil(k,yy): return 1.0,((1+(k%2)) if front+0.3<yy<front+0.3+8 else 0)
    beam2(coil)
    zt,sb,bb=vehicle2(y0v,gap,side_mag=side,sensor=sens,beams=beams,dz=dz,tilt=tilt,glowgap=glowgap)
    if arrows:
        ln,m,r_=arrows
        for s in (-1,1): arrow((s*3.6,y0v-0.3,zt-2.0),(0,0,1),max(0.4,ln),m,r_)
    if hit>0.12 and 24<a<26.2:
        for s in (-1,1): sparks((s*3.6,y0v-0.1,ZF0),14,1-hit,seed=3+s,spread=2.2)
    if 38.0<a<40.3:
        for zz in (ZF0,zt): box("dm",(-2.55,y0v-0.3,zz),(0.8,0.06,0.07),glowY)
        box("dm",(-2.55,y0v-0.3,(ZF0+zt)/2),(0.07,0.06,abs(ZF0-zt)),glowY)
    if 44.5<a<46.7: arrow((7.4,y0v-3.4,ZF0+2.2),(0,1,0),2.6*ss(44.5,45.0,a)*(1-ss(46.2,46.7,a))+0.3,glowO,0.2)
    if a>=56.6:
        rr=random.Random(int(t*30)); n=int(4+10*min(1,(a-56.6)/5))
        for k in range(n): box("streak",(rr.choice((-1,1))*rr.uniform(6.8,9),y0v-rr.uniform(0,9),rr.uniform(3,11)),(0.05,rr.uniform(2,6),0.05),glowC,0.02)
    root_collect(before)
    toys([(-20,-9),(-6,-12),(8,-10),(21,-8),(-14,10),(2,11),(17,9)])
    if hit>0.05: shk=Vector((0.3*hit*math.sin(a*70),0,0.3*hit*math.cos(a*55)))
    cf=y0v   # cut face (track y)
    if a<16.1:   k=ss(13.75,16.1,a); tcam(lerp((-30,-12,15),(-27,-24,12.5),k),(0,-10-10*k,5.2),lens=27)
    elif a<19.75: k=ss(16.1,19.75,a); fill((-34,-14,4),1500,8); tcam(lerp((5,cf-27,8.4),(3,cf-19,6.8),k),(0,cf,4.9),lens=31,fstop=4.5)
    elif a<23.2: k=ss(19.75,23.2,a); fill((-34,-14,4),1500,8); tcam(lerp((-5.5,cf-17,6.2),(-3.5,cf-14.5,5.6),k),(1.2,cf,4.6),lens=33,fstop=4.5)
    elif a<26.2: k=ss(23.2,26.2,a); fill((-34,-14,4),1500,8); tcam(lerp((7.5,cf-16,4.4),(5.5,cf-13,4.9),k),(2.2,cf,5.0),lens=33,fstop=4.5,shake=shk)
    elif a<28.8: k=ss(26.2,28.8,a); fill((-34,-14,4),1500,8); tcam(lerp((-3,cf-23,8.6),(0,cf-21,7.8),k),(0,cf,5.4),lens=30,fstop=4.5,shake=shk)
    elif a<33.85: k=ss(28.8,33.85,a); an=math.radians(205+38*k); tcam((26*math.cos(an),y0v+5.5+26*math.sin(an),9.5-2*k),(0,y0v+5.5,6.4),lens=30)
    elif a<38.0: k=ss(33.85,38.0,a); fill((-34,-14,4),1500,8); tcam(lerp((-9,cf-15,6.6),(-6.5,cf-10.5,5.6),k),(-1.0,cf,4.6),lens=36,fstop=4.5)
    elif a<40.3: k=ss(38.0,40.3,a); fill((-34,-14,4),1500,8); tcam(lerp((-4.5,cf-10.5,5.4),(-3.6,cf-8.5,5.2),k),(-2.0,cf,4.9),lens=42,fstop=5.6)
    elif a<43.0: k=ss(40.3,43.0,a); tcam(lerp((17,y0v-10,4.2),(13,y0v-6,3.4),k),(0,y0v+5,5.9),lens=27)
    elif a<46.8: k=ss(43.0,46.8,a); tcam(lerp((37,y0v-4,12),(34,y0v+10,10.5),k),(0,y0v+6,5.6),lens=27)
    elif a<50.6: k=ss(46.8,50.6,a); tcam(lerp((27,-31,16),(31,-10,13.5),k),(0,-10+8*k,5.2),lens=27)
    elif a<56.6: k=ss(50.6,56.6,a); tcam((33-3*k,y0v+17-4*k,10.5-1.0*k),(0,y0v+9,5.8),lens=28)
    elif a<59.5: k=ss(56.6,59.5,a); tcam((22,y0v+35-6*k,6+k),(0,y0v+9,6.0),lens=26)
    elif a<61.8: k=ss(59.5,61.8,a); tcam((-27+2*k,y0v-13+4*k,13.5-2*k),(0,y0v+9,5.8),lens=25)
    else: k=ss(61.8,63.9,a); tcam((9.5-1.5*k,y0v+15+1.5*k,5.2-0.6*k),(4.2,y0v+9,6.1),lens=30,fstop=2.8)
else:                                    # J: it is a real maglev train. K: teaser
    RZ=4.2; guideway(-31,31,2.0,RZ); railway_props(); zc=RZ+1.6+1.28+0.35
    toys([(-24,-12),(24,-13),(-27,13)])
    if a<65.0:
        u=(a-63.9)/1.1; make_train(-58+50*u,2.0,zc)
        camera(Vector((6+2*u,-9,5.6+0.6*u)),Vector((0,2,7.2)),lens=24,fstop=3.5)
    elif a<69.2:
        u=ss(65.0,69.2,a)*0.5+0.5*(a-65.0)/4.2; x0=-33+26*u; make_train(x0,2.0,zc)
        rr=random.Random(int(t*30))
        for k in range(10): box("streak",(x0-rr.uniform(2,14),2.0+rr.choice((-1,1))*rr.uniform(2.0,3.2),zc+rr.uniform(-1,1.6)),(rr.uniform(3,7),0.05,0.05),glowC,0.02)
        camera(lerp((-24,-27,11.5),(-9,-28,9.5),u),Vector((x0+18,2,6.4)),lens=27,fstop=4.5)
    else:
        u=min(1.0,(a-69.2)/4.0); x0=-7+9*u; make_train(x0,2.0,zc)
        an=math.radians(-112+30*u); R=74
        camera(Vector((R*math.cos(an),R*math.sin(an),27-3*u)),Vector((0,0,1)),lens=30,fstop=5.6)
S.cycles.samples=SMP
if os.environ.get("NORENDER"): raise SystemExit(0)
RP=os.path.splitext(OUT)[0]+'_raw.png'; S.render.image_settings.file_format='PNG'; S.render.filepath=RP
bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter
import numpy as np
im=Image.open(RP).convert('RGB'); os.remove(RP); arr=np.asarray(im).astype(np.float32)/255
hh,ww,_=arr.shape; yy,xx=np.mgrid[0:hh,0:ww]; r=np.hypot((xx-ww/2)/(ww/2),(yy-hh/2)/(hh/2))
arr=arr*(1-0.3*np.clip(r-0.4,0,1)**1.6)[...,None]
o=Image.fromarray((np.clip(arr,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=1.5,percent=35,threshold=2))
if OUT.lower().endswith(".jpg"): o.save(OUT,quality=95,subsampling=0)
else: o.save(OUT)
