# Escalator v2 ("לאן נעלמות המדרגות?"), Levi's 13.12 rules: no tag, no busy mall, subject centred and close,
# named part highlighted, near side fully removed in cutaways, internals lit, one eased move per shot.
# SCN = shot 1..18 (see videos/escalator/shotlist-v2.md), TS 0..1 inside the shot, FR = frame (drives the steps).
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','solar','scenes.py')).read().split("# ---------------- the roof ----------------")[0])
exec(open(os.path.join(HERE,'..','common','fastprims.py')).read())   # fast bmesh primitives (build time)
exec(open(os.path.join(HERE,'model.py')).read())
# calmer values: the light cladding and beige tiles blew out to white under the key lights
clad=enamel('clad',(0.38,0.39,0.4),0.08); floorM=tile_mat('mallfloor',(0.5,0.46,0.4)); wallM=enamel('plaster',(0.45,0.44,0.42),0.08)
S.view_settings.exposure=0.05
SC=int(os.environ.get("SCN","1")); T=float(os.environ.get("TS","0.5")); FR=int(os.environ.get("FR","0"))
V=0.9; SHIFT=FR/15.0*V
U=sm(T)
ZZ=Z0+RISE; ZT=zpath(XU)-HC-RS
def lerp(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(len(a)))
def hl(col,es=1.6,rough=0.3,metal=0.5):
    return mat("hl",col,rough,metal=metal,emit=col,es=es,coat=0.4)
ORANGE=(1.0,0.42,0.04); BLUE=(0.08,0.42,1.0); GOLD=(1.0,0.72,0.12)
HL=set()   # what is highlighted in this shot: 'chain','rails','motor','spr','comb','hero','wheels','hand'
# ---- step mesh with separate front / trailing wheel materials (front pair rides the orange rail, trailing the blue)
def step_mesh2():
    me=bpy.data.meshes.new("stepMesh"); bm_=bmesh.new(); P=PST
    _add_box(bm_,(P/2,0,HC-0.09),(P-0.04,SW,0.18),0)
    for c in range(-49,50): _add_box(bm_,(P/2,c*0.05,HC+0.012),(P-0.08,0.022,0.03),1)
    _add_box(bm_,(0.07,0,HC+0.012),(0.1,SW,0.03),2)
    for sy in (-1,1): _add_box(bm_,(P/2,sy*(SW/2-0.05),HC+0.013),(P-0.06,0.07,0.03),2)
    _add_box(bm_,(0.02,0,HC-RISE_STEP/2-0.09),(0.05,SW,RISE_STEP),3)
    for c in range(-49,50): _add_box(bm_,(-0.01,c*0.05,HC-RISE_STEP/2-0.09),(0.02,0.022,RISE_STEP-0.05),1)
    for sy in (-1,1):
        _add_box(bm_,(P*0.45,sy*(SW/2-0.12),HC*0.45),(P*0.9,0.06,HC*0.9),3)
        _add_cyl_y(bm_,(0,sy*(SW/2+0.18),0),0.2,0.16,4)
        _add_cyl_y(bm_,(P*0.85,sy*(SW/2-0.4),0),0.18,0.14,6)
        _add_box(bm_,(P*0.85,sy*(SW/2-0.28),0.15),(0.08,0.16,0.35),3)
    _add_cyl_y(bm_,(0,0,0),0.07,SW+0.5,5,12)
    bm_.to_mesh(me); bm_.free()
    wf=hl(ORANGE,1.2) if 'wheels' in HL else wheelM; wt=hl(BLUE,1.2) if 'wheels' in HL else wheelM
    for m in (stepM,dark,yel,riserM,wf,axleM,wt): me.materials.append(m)
    return me
def steps2(hero_x=None,inv=False):
    me=step_mesh2(); hero=None; best=1e9
    for k in range(NST):
        x,z,ang=chain_at(k*PST+SHIFT)
        o=bpy.data.objects.new("step%d"%k,me); bpy.context.collection.objects.link(o); o.location=(x,0,z); o.rotation_euler=(0,ang,0)
        if hero_x is not None and abs(ang-(math.pi if inv else 0))<0.01 and abs(x-hero_x)<best: best=abs(x-hero_x); hero=o
    if hero is not None:
        hm=hl(GOLD,0.9,0.35,0.6)
        for s in hero.material_slots:
            if s.slot_index in (0,3): s.link='OBJECT'; s.material=hm
    return hero
def tracks2():
    rc=hl(ORANGE,1.4) if 'rails' in HL else brushed("railC",(0.5,0.5,0.52),0.3,'X')
    rt=hl(BLUE,1.4) if 'rails' in HL else rc
    X=xs(XL,XU,0.1)
    for sy in (-1,1):
        yc=sy*(SW/2+0.18); yt=sy*(SW/2-0.4)
        tubePoly([(x,yc,zpath(x)-HC-0.22) for x in X],0.11,rc,res=6)
        tubePoly([(x+PST*0.85,yt,zpath(x)-HC-0.2) for x in X],0.11,rt,res=6)
        tubePoly([(x,yc,zpath(x)-HC-2*RS+0.22) for x in X],0.11,rc,res=6)
def cut_near(keep_hand=False):
    keep=('low','land','lgroove','comb','tooth','band','pit','up','edge','post','step','spr','chain')
    for o in list(bpy.data.objects):
        if o.type not in ('MESH','CURVE'): continue
        n=o.name.split('.')[0]
        if n.startswith(keep): continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box]
        if max(v.y for v in bb)<-HY+0.02 and min(v.z for v in bb)>0.02:
            if keep_hand and n in ('tp','Cylinder') and min(v.x for v in bb)>XU-3: continue
            bpy.data.objects.remove(o,do_unlink=True)
def cut_slab():
    # the upper floor slab is cut back to the escalator's far skirt, so the camera can see under it from the near side
    for o in list(bpy.data.objects):
        n=o.name.split('.')[0]
        if n in ('upfloor','upband'):
            bb=[o.matrix_world@Vector(v) for v in o.bound_box]; x0=min(v.x for v in bb); x1=max(v.x for v in bb); z0=min(v.z for v in bb); z1=max(v.z for v in bb); y1=max(v.y for v in bb)
            m=o.data.materials[0]; bpy.data.objects.remove(o,do_unlink=True)
            y0=-HY-0.45; obox(n+"C",((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),m,0.04)
def dim_yellow():
    # when a part is highlighted, the yellow step trims step back so they don't compete with it
    for m in bpy.data.materials:
        if m.name.split('.')[0]=='yel':
            b=m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value=(0.32,0.27,0.12,1); b.inputs["Coat Weight"].default_value=0.0
def gearwheel(xc,y,zc,R,teeth,ang,m,w=0.14,hub=None):
    """a real-looking sprocket: rounded teeth (tip, flanks, root), a raised hub and lightening holes"""
    me=bpy.data.meshes.new("gw"); bm_=bmesh.new(); pts=[]
    for i in range(teeth):
        a0=ang+2*math.pi*i/teeth; st=2*math.pi/teeth
        for f,r in ((0.0,R-0.06),(0.18,R-0.05),(0.3,R+0.07),(0.4,R+0.13),(0.6,R+0.13),(0.7,R+0.07),(0.82,R-0.05)):
            pts.append((xc+r*math.cos(a0+f*st),zc+r*math.sin(a0+f*st)))
    f_=[bm_.verts.new((p[0],y-w/2,p[1])) for p in pts]; b_=[bm_.verts.new((p[0],y+w/2,p[1])) for p in pts]
    bm_.faces.new(f_); bm_.faces.new(b_[::-1])
    for i in range(len(pts)): bm_.faces.new((f_[i],f_[(i+1)%len(pts)],b_[(i+1)%len(pts)],b_[i]))
    bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces); bm_.to_mesh(me); bm_.free()
    o=bpy.data.objects.new("gw",me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    bv=o.modifiers.new("b","BEVEL"); bv.width=0.015; bv.segments=2
    cyl((xc,y,zc),R*0.32,w+0.12,hub or axleM,rot=(math.radians(90),0,0),seg=32)
    for k in range(6):
        a=ang+k*math.pi/3; cyl((xc+R*0.62*math.cos(a),y,zc+R*0.62*math.sin(a)),R*0.15,w+0.02,dark,rot=(math.radians(90),0,0),seg=20)
def sprocket(xc,zc,ang,m=None,teeth=16):
    m=m or brushed("sprM",(0.46,0.47,0.5),0.25,'Y')
    for sy in (-1,1): gearwheel(xc,sy*(SW/2+0.18),zc,RS,teeth,ang,m)
    cyl((xc,0,zc),0.12,SW+0.8,axleM,rot=(math.radians(90),0,0))
def drive_unit(ang):
    """electric motor (finned housing, fan cover, terminal box, feet) -> coupling -> gearbox -> small sprocket -> drive chain -> big wheel on the main shaft"""
    mx=XU+3.6; mz=ZT-0.9; mtr=MOTOR_M if 'MOTOR_M' in globals() else brushed("motorM",(0.2,0.3,0.26),0.35,'Y')
    cyl((mx,-1.0,mz),0.72,2.2,mtr,rot=(math.radians(90),0,0),seg=40)                        # housing
    for i in range(16): obox("fin",(mx,-1.0,mz),(1.62,2.1,0.06),mtr,0.0,rot=(i*math.pi/16,0,0)) if False else None
    for i in range(16):                                                                         # cooling fins all round the housing
        a=i*2*math.pi/16; obox("fin",(mx+0.78*math.cos(a),-1.0,mz+0.78*math.sin(a)),(0.18,2.0,0.05),mtr,0.0,rot=(0,-a,0))
    cyl((mx,-2.25,mz),0.8,0.35,dark,rot=(math.radians(90),0,0),seg=40)                          # fan cover with slots
    for k in range(8): obox("slot",(mx,-2.44,mz-0.5+k*0.14),(1.1,0.02,0.05),axleM,0.0)
    obox("tbox",(mx,-1.0,mz+0.98),(0.7,0.9,0.42),mtr,0.06); cyl((mx+0.36,-1.0,mz+0.98),0.08,0.3,dark,rot=(0,math.radians(90),0),seg=12)
    for sy in (-1.9,-0.1): obox("foot",(mx,sy,mz-0.78),(1.5,0.35,0.28),dark,0.04)
    obox("bed",(mx,-0.2,mz-1.0),(1.9,4.4,0.2),dark,0.04)
    cyl((mx,0.25,mz),0.3,0.5,axleM,rot=(math.radians(90),0,0),seg=24)                          # shaft coupling
    gb=GB_M if 'GB_M' in globals() else mat("gbM",(0.18,0.2,0.22),0.4,metal=0.5)
    obox("gearbox",(mx,1.2,mz),(1.6,1.3,1.6),gb,0.14); obox("gbcap",(mx,1.2,mz+0.88),(1.2,1.0,0.16),gb,0.05)
    for dx in (-0.6,0.6):
        for dz in (-0.6,0.6): cyl((mx+dx,1.86,mz+dz),0.06,0.06,axleM,rot=(math.radians(90),0,0),seg=10)   # bolts
    dm=DRV_M if 'DRV_M' in globals() else brushed("chainM",(0.35,0.35,0.37),0.3,'X')
    gearwheel(mx,2.05,mz,0.45,10,ang*2.2,brushed("sprS",(0.46,0.47,0.5),0.25,'Y'),0.12)          # small sprocket on the gearbox
    gearwheel(XU,2.05,ZT,0.62,14,ang,brushed("sprB",(0.46,0.47,0.5),0.25,'Y'),0.12)               # big wheel on the main shaft
    # the drive chain as real links round both wheels
    P=[Vector(p) for p in [(mx,2.05,mz+0.5),(XU,2.05,ZT+0.67),(XU-0.67,2.05,ZT),(XU,2.05,ZT-0.67),(mx,2.05,mz-0.5),(mx+0.5,2.05,mz),(mx,2.05,mz+0.5)]]
    P=catmull([tuple(p) for p in P],8)
    Ls=[0.0]
    for q0,q1 in zip(P,P[1:]): Ls.append(Ls[-1]+(q1-q0).length)
    s_=(ang*0.6)%0.16
    while s_<Ls[-1]-0.01:
        p0=along(P,s_/Ls[-1]); p1=along(P,min(1,(s_+0.14)/Ls[-1])); d=p1-p0; a=math.atan2(d.z,d.x)
        obox("dl",tuple((p0+p1)/2),(0.16,0.16,0.09),dm,0.02,rot=(0,-a,0)); s_+=0.16
def lights_base():
    k=light('AREA',(-30,-34,34),750,(1.0,0.88,0.72),size=16); aim(k,(0,0,8)); k['keepgloss']=1
    f=light('AREA',(30,-20,18),500,(0.7,0.8,1.0),size=14); aim(f,(0,0,8))
def key_on(c,t,e=1.0,side=(-0.35,0.0,0.55)):
    """soft key from just above/left of the camera onto the subject: the named part is always well lit"""
    c=Vector(c); t=Vector(t); d=(t-c); L=d.length
    p=c+Vector(side)*L+Vector((0,0,0.25*L))
    l=light('AREA',tuple(p),e*9*L*L/9,(1.0,0.93,0.84),size=max(1.5,L*0.45)); aim(l,tuple(t)); l['keepgloss']=1
    r=light('AREA',tuple(t+Vector((2.5,4.0,2.5))),e*40,(0.75,0.85,1.0),size=4); aim(r,tuple(t))
def inner_lights():
    for xi in (XA-2,(XA+XB)/2-4,(XA+XB)/2+4,XU-1):
        l=light('AREA',(xi,-9,zpath(xi)-0.6),260,(1.0,0.93,0.84),size=6); aim(l,(xi,0,zpath(xi)-1.3)); l['keepgloss']=1
def build(cut=False,lift=1.0,hero_x=None,keep_hand=False,inv=False):
    floors(); balustrade(); mall()
    for _l in bpy.data.objects:
        if _l.type=='LIGHT' and _l.get('shop'): _l.data.energy*=0.35
    if cut: cut_slab()
    if cut: os.environ['NOBELLY']='1'
    truss(None); os.environ.pop('NOBELLY',None)
    if cut:
        for o in list(bpy.data.objects):
            if o.name.split('.')[0]=='upblock': bpy.data.objects.remove(o,do_unlink=True)
        tracks2(); handrail_drive(); inner_lights()
        for xi in xs(XL+1,XU+3,4.0):     # warm work lights inside the truss: you can see what happens in there
            l=light('AREA',(xi,0,zpath(min(xi,XU))-0.2),70,(1.0,0.9,0.75),size=2.0); aim(l,(xi,0,zpath(min(xi,XU))-2.5))
        if lift<1.0:   # the whole near side (cladding, glass, handrail) lifts up and away (shot 3)
            for o in bpy.data.objects:
                if o.type not in ('MESH','CURVE'): continue
                n=o.name.split('.')[0]
                if n.startswith(('low','land','lgroove','comb','tooth','band','pit','up','edge','post','step','spr','chain')): continue
                bb=[o.matrix_world@Vector(v) for v in o.bound_box]
                if max(v.y for v in bb)<-HY+0.02 and min(v.z for v in bb)>0.02:
                    o.location.z+=lift*16; o.location.y-=lift*6
        else: cut_near(keep_hand)
    if HL: dim_yellow()
    hero=steps2(hero_x,inv)
    global MOTOR_M,GB_M,DRV_M
    if 'motor' in HL: MOTOR_M=hl((0.15,0.75,0.35),0.6,0.35,0.5); GB_M=hl((0.15,0.6,0.3),0.4,0.4,0.5); DRV_M=hl((0.15,0.75,0.35),0.8)
    sm_=hl(ORANGE,1.3) if 'spr' in HL else None
    sprocket(XU,ZT,-SHIFT/RS,sm_); sprocket(XL,zpath(XL)-HC-RS,-SHIFT/RS,sm_); drive_unit(-SHIFT/RS)
    chain_links(SHIFT,hl(ORANGE,1.5,0.35,0.7) if 'chain' in HL else None)
    if 'comb' in HL:
        cm=hl((1.0,0.6,0.05),0.5,0.3,0.2)
        for o in bpy.data.objects:
            if o.name.split('.')[0] in ('comb','tooth') and o.location.x>0: o.data.materials[0]=cm
    if 'hand' in HL:
        hm=hl((0.95,0.12,0.05),0.5,0.3,0.2)
        for o in bpy.data.objects:
            if o.type=='CURVE' and o.data.materials and o.data.materials[0].name.split('.')[0]=='rail': o.data.materials[0]=hm
            if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0]=='wheelM' and o.location.x>XU-3: o.data.materials[0]=hm
    return hero
def cam(c,t,lens=30,fstop=6.0,e=1.0):
    camera(Vector(c),Vector(t),lens=lens,fstop=fstop); key_on(c,t,e)
lights_base()
if SC==1:    # hook: riding up to the top: handrails on both sides, the steps ahead go flat and slide under the glowing teeth plate
    HL.update({'comb'}); xs_=XB-1.5; build(hero_x=XC1-1.6)
    cam(lerp((xs_-3.2,0.0,zpath(xs_-3.2)+3.8),(xs_+0.4,0.0,zpath(xs_+0.4)+3.3),U),(XC1+0.6,0,ZZ+0.4),lens=26,fstop=5.0)    # we ride up: a real move toward the top
elif SC==2:  # reverse angle from the landing: the treads slide under the teeth
    HL.update({'comb'}); build()
    cam(lerp((XC1+4.2,1.8,ZZ+2.6),(XC1+2.2,1.0,ZZ+1.3),U),(XC1-0.3,0,ZZ+0.0),lens=40,fstop=3.2)
elif SC==3:  # wide 3/4: the near side panels lift off
    build(cut=True,lift=0.45+0.4*U)
    cam(lerp((-21,-25,11),(-19,-23,10.5),U),(2,-1,8.0),lens=28,fstop=4.0,e=0.6)
elif SC==4:  # side cutaway, pulled back: one long chain (orange) running under many steps, so you see it ties them all together
    HL.update({'chain'}); build(cut=True)
    xm=(XA+XB)/2+1.0*U; cam((xm+0.6,-11.5,zpath(xm)+0.4),(xm+1.6,-2.6,zpath(xm+1.6)-0.9),lens=34,fstop=6.0)
elif SC==5:  # match cut: a bicycle chain on its two gears, close, on a real bike in the mall
    floors(); mall()
    for _l in bpy.data.objects:
        if _l.type=='LIGHT' and _l.get('shop'): _l.data.energy*=0.35
    BX,BY=-20.0,-9.0
    blk=mat("bk",(0.02,0.02,0.022),0.35,metal=0.8); chm=hl(ORANGE,1.2,0.3,0.8); fr=mat("frame",(0.05,0.25,0.55),0.25,coat=1.0); tyre=mat("tyre",(0.015,0.015,0.015),0.7)
    cz=Z0+4.6; R1,R2,dx=2.2,0.9,7.0
    def gear(xc,r,n,ang):
        me=bpy.data.meshes.new("g"); bm_=bmesh.new(); pts=[]
        for i in range(n*2):
            a=ang+math.pi*i/n; rr=r+0.14 if i%2==0 else r-0.04; pts.append((BX+xc+rr*math.cos(a),cz+rr*math.sin(a)))
        f=[bm_.verts.new((p[0],BY-0.08,p[1])) for p in pts]; b=[bm_.verts.new((p[0],BY+0.08,p[1])) for p in pts]
        bm_.faces.new(f); bm_.faces.new(b[::-1])
        for i in range(len(pts)): bm_.faces.new((f[i],f[(i+1)%len(pts)],b[(i+1)%len(pts)],b[i]))
        bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces); bm_.to_mesh(me); o=bpy.data.objects.new("g",me); bpy.context.collection.objects.link(o); o.data.materials.append(brushed("gear",(0.6,0.6,0.62),0.2,'Y'))
        cyl((BX+xc,BY,cz),r*0.45,0.3,blk,rot=(math.radians(90),0,0))
    gear(0,R1,40,SHIFT*0.3); gear(dx,R2,16,SHIFT*0.7)
    ring((BX+dx,BY+0.4,cz),4.4,0.32,tyre,'Y'); ring((BX+dx,BY+0.4,cz),3.9,0.1,alu,'Y')          # rear wheel: tyre and rim
    for k in range(16): a=k*math.pi/8; tubePoly([(BX+dx,BY+0.4,cz),(BX+dx+3.85*math.cos(a),BY+0.4,cz+3.85*math.sin(a))],0.025,alu)
    pth=[]
    for i in range(41): a=math.pi/2+math.pi*i/40; pth.append((R1*math.cos(a),cz+R1*math.sin(a)))
    for i in range(41): a=-math.pi/2+math.pi*i/40; pth.append((dx+R2*math.cos(a),cz+R2*math.sin(a)))
    pth.append(pth[0]); P=[Vector((BX+p[0],BY,p[1])) for p in pth]
    Ls=[0.0]
    for a,b in zip(P,P[1:]): Ls.append(Ls[-1]+(b-a).length)
    s_=(SHIFT*0.3)%0.32
    while s_<Ls[-1]-0.01:
        p=along(P,s_/Ls[-1]); q=along(P,min(1,(s_+0.3)/Ls[-1])); d=q-p; a=math.atan2(d.z,d.x)
        for y in (-0.12,0.12): obox("bl",(((p+q)/2).x,BY+y,((p+q)/2).z),(0.34,0.04,0.16),chm,0.03,rot=(0,-a,0))
        cyl((p.x,BY,p.z),0.07,0.3,blk,rot=(math.radians(90),0,0),seg=12); s_+=0.32
    tubePoly([(BX,BY+0.35,cz),(BX+dx,BY+0.35,cz)],0.18,fr); tubePoly([(BX,BY+0.35,cz),(BX+3.0,BY+0.35,cz+5.5)],0.2,fr); tubePoly([(BX,BY+0.35,cz),(BX-3.5,BY+0.35,cz+5.0)],0.2,fr)
    tubePoly([(BX,BY-0.3,cz),(BX-0.6,BY-0.3,cz-1.8),(BX-1.6,BY-0.3,cz-3.2)],0.13,blk)
    obox("pedal",(BX-1.6,BY-0.9,cz-3.2),(1.2,0.8,0.15),blk,0.05)
    cam(lerp((BX+3.6,BY-12.5,cz+1.0),(BX+3.5,BY-11.6,cz+0.9),U),(BX+3.5,BY,cz),lens=34,fstop=2.8)
elif SC==6:  # pull out: the whole chain loop, from the low end, both sprockets
    HL.update({'chain'}); build(cut=True)
    cam(lerp((-19,-15,5.0),(-21,-17,5.5),U),(1,-2.6,6.5),lens=34,fstop=4.5,e=0.8)
elif SC==7:  # the motor at the top, beyond the steps, whole and centred
    HL.update({'motor'}); build(cut=True)
    mx=XU+3.6; mz=ZT-0.9; cam(lerp((mx-2.0,-8.2,mz-0.4),(mx-1.6,-7.0,mz+0.5),U),(mx-0.6,-0.2,mz),lens=34,fstop=4.5)
elif SC==8:  # the toothed wheel pulls the step chain round (lower, so the landing slab doesn't cover it)
    HL.update({'chain'}); build(cut=True)
    cam(lerp((XU-1.0,-7.6,ZT-1.3),(XU-0.8,-6.8,ZT-1.2),U),(XU,-2.6,ZT-0.4),lens=32,fstop=4.0)
elif SC==9:  # calm view from the bottom while the follow card shows (new low angle)
    build(cut=True)
    cam(lerp((XN0-9,-9,Z0+2.2),(XN0-8,-8,Z0+2.0),U),(2,0,9.0),lens=28,fstop=4.0,e=0.6)
elif SC==10: # push in to one step at the bottom bend: a flat step becoming a stair
    hx=XA-1.0; build(cut=True,hero_x=hx)
    cam(lerp((hx-2.5,-9.0,zpath(hx)+2.5),(hx-1.6,-6.8,zpath(hx)+1.6),U),(hx+0.8,-1.0,zpath(hx)+0.2),lens=34,fstop=5.0)
elif SC==11: # under the step: four wheels on two rails (orange = front wheels, blue = trailing wheels)
    HL.update({'rails','wheels'}); xm=(XA+XB)/2; build(cut=True,hero_x=xm)
    o=(xm-2.3+0.8*U,-5.6,zpath(xm)-1.9+0.4*U); cam(o,(xm+0.4,-2.4,zpath(xm)-0.6),lens=30,fstop=5.0)
elif SC==12: # straight side view of the bottom bend: rails together on the flat, apart up the slope; one gold step stays level
    HL.update({'rails','wheels'}); xm=XA+1.2+0.6*U; build(cut=True,hero_x=xm)
    for o in list(bpy.data.objects):
        n=o.name.split('.')[0]
        if n in ('lowfloor','lowedge','band'):
            bb=[o.matrix_world@Vector(v) for v in o.bound_box]
            if n=='lowedge' or (max(v.y for v in bb)<-3.0 and max(v.x for v in bb)<XA+7): bpy.data.objects.remove(o,do_unlink=True)
    wm=mat("gapA",(1,1,1),0.3,emit=(1,1,1),es=3)        # a white double arrow shows the gap between the two rails growing up the slope
    for xa_ in (XA+2.6,):
        z1=zpath(xa_)-HC-0.22; z2=zpath(xa_-PST*0.85)-HC-0.2; zc=(z1+z2)/2
        arrow((xa_,-3.2,zc),(0,0,1),abs(z1-z2)/2+0.12,wm,0.04); arrow((xa_,-3.2,zc),(0,0,-1),abs(z1-z2)/2+0.12,wm,0.04)
    cam((XA+1.0,-15.0,zpath(XA+1.0)-0.2),(XA+1.0,-2.6,zpath(XA+1.0)-0.5),lens=60,fstop=8.0)
elif SC==13: # top bend: the rails come back together and the steps go flat
    HL.update({'rails','wheels'}); x0=XB+0.5; build(cut=True,hero_x=x0)
    cam(lerp((x0-0.6,-9.0,zpath(x0)+1.4),(x0-0.2,-8.2,zpath(x0)+1.2),U),(x0,-2.6,zpath(x0)-0.4),lens=40,fstop=5.0)
elif SC==14: # side cutaway of the top end, nothing in front: one gold step goes round the wheel and rides back upside down; the arrow follows its path
    hero=build(cut=True,hero_x=XU-1.2,inv=True)
    for o in list(bpy.data.objects):
        n=o.name.split('.')[0]
        if n in ('landing','upfloorC','upbandC','lgroove','comb','tooth','post','edgeglass','upblock','upfloor','upband'):
            bb=[o.matrix_world@Vector(v) for v in o.bound_box]
            if max(v.x for v in bb)>XC1-4: bpy.data.objects.remove(o,do_unlink=True)
    wm=mat("flipA",(1,1,1),0.3,emit=(1,1,1),es=3.5); R_=RS+HC+0.7; yA=-HY+0.35
    A=[math.radians(95-205*i/30) for i in range(31)]
    tubePoly([(XU+R_*math.cos(a),yA,ZT+R_*math.sin(a)) for a in A[:-3]],0.08,wm,res=10)
    a=A[-4]; p=Vector((XU+R_*math.cos(a),yA,ZT+R_*math.sin(a))); arrow(tuple(p),(math.sin(a),0,-math.cos(a)),0.8,wm,0.08)
    l=light('AREA',(XU-1.0,-6,ZT+0.5),360,(1.0,0.93,0.84),size=6); aim(l,(XU-1.0,0,ZT))
    xc=XU-0.2; zc=ZT-0.2
    cam(lerp((xc-0.3,-10.8,zc+0.4),(xc-0.2,-10.0,zc+0.3),U),(xc,-2.6,zc),lens=36,fstop=7.0)
elif SC==15: # the part with the teeth (orange glow), close: its teeth sit in the grooves of the step
    HL.update({'comb'}); build()
    cam(lerp((XC1-3.6,-3.4,ZZ+2.4),(XC1-3.0,-2.9,ZZ+2.0),U),(XC1-0.3,0,ZZ+0.0),lens=38,fstop=4.0)
elif SC==16: # a shoe toe rides up to the teeth and is lifted off, not pulled in
    HL.update({'comb'}); build()
    exec(open(os.path.join(HERE,'shoe.py')).read())
    sh=make_shoe(1.45); sh.location=(XC1-1.9+0.3*U,0.2,ZZ+0.02)
    cam(lerp((XC1-0.3,-2.9,ZZ+0.9),(XC1-0.2,-2.5,ZZ+0.7),U),(XC1-0.5,0.4,ZZ+0.2),lens=40,fstop=3.4)
elif SC==17: # same motor turns the handrail too: handrail (red) on top, its drive wheel below, the motor beside
    HL.update({'motor','hand'}); build(cut=True,keep_hand=True)
    cam(lerp((XU-3.5,-13.5,ZT+3.8),(XU-4.5,-14.5,ZT+4.4),U),(XU+0.6,-2.6,ZT+0.9),lens=30,fstop=5.0)
elif SC==18: # ending: your shoes on a step, and right under them the same kind of step riding back upside down (gold)
    hero=build(cut=True,hero_x=XB-3,inv=True); bpy.context.view_layer.update(); h=hero.location   # fresh matrices: fast prims do not update them
    up=min((o for o in bpy.data.objects if o.name.startswith('step') and abs(o.rotation_euler.y)<0.01), key=lambda o: abs(o.location.x-h.x))
    top=max((up.matrix_world@Vector(v)).z for v in up.bound_box)
    exec(open(os.path.join(HERE,'shoe.py')).read())
    for yy in (-0.45,0.45): sh=make_shoe(1.3); sh.location=(up.location.x-0.15,yy,top+0.01); sh.rotation_euler=(0,0,0)
    l=light('AREA',(h.x-1,-6,h.z-2.5),300,(1.0,0.93,0.84),size=5); aim(l,tuple(h))
    zc=(h.z+top)/2+0.3
    cam(lerp((h.x-0.4,-8.0,zc+0.3),(h.x-0.9,-9.0,zc+0.5),U),(h.x,-1.0,zc),lens=62,fstop=7.0)
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False; _o.visible_transmission=False
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 24)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.05; S.cycles.adaptive_min_samples=8
if OUT.lower().endswith((".jpg",".jpeg")):
    S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
