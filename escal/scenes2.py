# Escalator v2 ("לאן נעלמות המדרגות?"), Levi's 13.12 rules: no tag, no busy mall, subject centred and close,
# named part highlighted, near side fully removed in cutaways, internals lit, one eased move per shot.
# SCN = shot 1..18 (see videos/escalator/shotlist-v2.md), TS 0..1 inside the shot, FR = frame (drives the steps).
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','solar','scenes.py')).read().split("# ---------------- the roof ----------------")[0])
exec(open(os.path.join(HERE,'model.py')).read())
# calmer values: the light cladding and beige tiles blew out to white under the key lights
clad=enamel('clad',(0.38,0.39,0.4),0.08); floorM=tile_mat('mallfloor',(0.5,0.46,0.4)); wallM=enamel('plaster',(0.45,0.44,0.42),0.08)
S.view_settings.exposure=-0.3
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
def steps2(hero_x=None):
    me=step_mesh2(); hero=None; best=1e9
    for k in range(NST):
        x,z,ang=chain_at(k*PST+SHIFT)
        o=bpy.data.objects.new("step%d"%k,me); bpy.context.collection.objects.link(o); o.location=(x,0,z); o.rotation_euler=(0,ang,0)
        if hero_x is not None and abs(ang)<0.01 and abs(x-hero_x)<best: best=abs(x-hero_x); hero=o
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
        tubePoly([(x,yc,zpath(x)-HC-0.22) for x in X],0.07,rc,res=6)
        tubePoly([(x+PST*0.85,yt,zpath(x)-HC-0.2) for x in X],0.07,rt,res=6)
        tubePoly([(x,yc,zpath(x)-HC-2*RS+0.22) for x in X],0.07,rc,res=6)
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
        l=light('AREA',(xi,-9,zpath(xi)-0.6),140,(1.0,0.93,0.84),size=6); aim(l,(xi,0,zpath(xi)-1.3)); l['keepgloss']=1
def build(cut=False,lift=1.0,hero_x=None,keep_hand=False):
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
        if lift<1.0:   # near cladding lifting off (shot 3): keep it, moved
            for o in bpy.data.objects:
                if o.name.split('.')[0]=='clad' and min((o.matrix_world@Vector(v)).y for v in o.bound_box)<-HY:
                    o.location.z+=lift*14; o.location.y-=lift*3; o.rotation_euler.x=-lift*0.35
        else: cut_near(keep_hand)
    if HL and not ({'comb'}&HL): dim_yellow()
    hero=steps2(hero_x)
    sm_=hl(ORANGE,1.3) if 'spr' in HL else None
    sprocket(XU,ZT,-SHIFT/RS,sm_); sprocket(XL,zpath(XL)-HC-RS,-SHIFT/RS,sm_); drive_unit(-SHIFT/RS)
    chain_links(SHIFT,hl(ORANGE,1.5,0.35,0.7) if 'chain' in HL else None)
    if 'motor' in HL:
        for o in bpy.data.objects:
            if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('motorM','gbM'):
                o.data.materials[0]=hl((0.15,0.75,0.35),0.8,0.35,0.5)
    if 'comb' in HL:
        cm=hl(GOLD,0.7,0.3,0.2)
        for o in bpy.data.objects:
            if o.name.split('.')[0] in ('comb','tooth') and o.location.x>0: o.data.materials[0]=cm
    if 'hand' in HL:
        hm=hl((1.0,0.2,0.15),0.9,0.3,0.2)
        for o in bpy.data.objects:
            if o.type=='CURVE' and o.data.materials and o.data.materials[0].name.split('.')[0]=='rail': o.data.materials[0]=hm
            if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0]=='wheelM' and o.location.x>XU-3: o.data.materials[0]=hm
    return hero
def cam(c,t,lens=30,fstop=6.0,e=1.0):
    camera(Vector(c),Vector(t),lens=lens,fstop=fstop); key_on(c,t,e)
lights_base()
if SC==1:    # hook: top landing, one step about to vanish, slow push-in
    build(hero_x=XC1-1.2)
    t=(XC1-0.6,0,ZZ+0.1); cam(lerp((XC1-4.4,0.0,ZZ+3.0),(XC1-3.4,0.0,ZZ+2.5),U),t,lens=30,fstop=3.5)
elif SC==2:  # low front at the comb: the step slides under the teeth (reverse angle, 180 deg from shot 1)
    build()
    cam(lerp((XC1+2.8,1.2,ZZ+1.3),(XC1+2.3,1.0,ZZ+1.0),U),(XC1-0.6,0,ZZ+0.0),lens=36,fstop=3.2)
elif SC==3:  # wide 3/4: the near side panels lift off
    build(cut=True,lift=0.15+0.2*U)
    cam(lerp((-21,-23,11),(-19,-21,10.5),U),(3,0,7.5),lens=28,fstop=4.0,e=0.6)
elif SC==4:  # side cutaway, chain highlighted, camera tracks one link
    HL.update({'chain'}); build(cut=True)
    x=XA+2+5*U; cam((x-1.0,-7.2,zpath(x)+0.2),(x,-2.6,zpath(x)-0.8),lens=30,fstop=5.0)
elif SC==5:  # bicycle chain on its two gears (match cut)
    for o in list(bpy.data.objects):
        if o.type in ('MESH','CURVE') and o.location.z>0.2: pass
    blk=mat("bk",(0.02,0.02,0.022),0.35,metal=0.8); chm=hl(ORANGE,1.2,0.3,0.8); fr=mat("frame",(0.05,0.25,0.55),0.25,coat=1.0)
    cz=4.2; R1,R2,dx=2.2,0.9,7.0
    def gear(xc,r,n,ang):
        me=bpy.data.meshes.new("g"); bm_=bmesh.new(); pts=[]
        for i in range(n*2):
            a=ang+math.pi*i/n; rr=r+0.14 if i%2==0 else r-0.04; pts.append((xc+rr*math.cos(a),cz+rr*math.sin(a)))
        f=[bm_.verts.new((p[0],-0.08,p[1])) for p in pts]; b=[bm_.verts.new((p[0],0.08,p[1])) for p in pts]
        bm_.faces.new(f); bm_.faces.new(b[::-1])
        for i in range(len(pts)): bm_.faces.new((f[i],f[(i+1)%len(pts)],b[(i+1)%len(pts)],b[i]))
        bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces); bm_.to_mesh(me); o=bpy.data.objects.new("g",me); bpy.context.collection.objects.link(o); o.data.materials.append(brushed("gear",(0.6,0.6,0.62),0.2,'Y'))
        cyl((xc,0,cz),r*0.45,0.3,blk,rot=(math.radians(90),0,0))
    gear(0,R1,40,SHIFT*0.3); gear(dx,R2,16,SHIFT*0.7)
    # chain: upper and lower straight runs + arcs, links as small rounded plates
    pth=[]
    for i in range(41): a=math.pi/2+math.pi*i/40; pth.append((R1*math.cos(a),cz+R1*math.sin(a)))
    for i in range(41): a=-math.pi/2+math.pi*i/40; pth.append((dx+R2*math.cos(a),cz+R2*math.sin(a)))
    pth.append(pth[0]); P=[Vector((p[0],0,p[1])) for p in pth]
    Ls=[0.0]
    for a,b in zip(P,P[1:]): Ls.append(Ls[-1]+(b-a).length)
    k=0; s=(SHIFT*0.3)%0.32
    while s<Ls[-1]-0.01:
        p=along(P,s/Ls[-1]); q=along(P,min(1,(s+0.3)/Ls[-1])); d=q-p; a=math.atan2(d.z,d.x)
        for y in (-0.12,0.12): obox("bl",(((p+q)/2).x,y,((p+q)/2).z),(0.34,0.04,0.16),chm,0.03,rot=(0,-a,0))
        cyl((p.x,0,p.z),0.07,0.3,blk,rot=(math.radians(90),0,0),seg=12); s+=0.32
    tubePoly([(0,0.35,cz),(dx,0.35,cz)],0.18,fr); tubePoly([(0,0.35,cz),(3.0,0.35,cz+5.5)],0.2,fr)
    tubePoly([(0,-0.3,cz),(-0.6,-0.3,cz-1.8),(-1.6,-0.3,cz-3.2)],0.13,blk)
    tubePoly([(dx*0.55,0.35,cz),(dx*0.5+0.8,1.2,0.05)],0.09,blk)     # kickstand to the table
    tubePoly([(0,-0.5,cz),(-0.2,-0.6,cz-0.1)],0.05,blk); obox("pedal",(-1.6,-0.9,cz-3.2),(1.2,0.8,0.15),blk,0.05)
    cam(lerp((3.4,-17.5,cz+2.0),(3.4,-15.5,cz+1.6),U),(3.3,0,cz),lens=26,fstop=4.0)
elif SC==6:  # pull out: the whole chain loop, from the low end, both sprockets
    HL.update({'chain'}); build(cut=True)
    cam(lerp((-19,-15,5.0),(-21,-17,5.5),U),(1,-2.6,6.5),lens=34,fstop=4.5,e=0.8)
elif SC==7:  # crane up to the motor: motor centred and highlighted
    HL.update({'motor'}); build(cut=True)
    mx=XU-3.2; mz=ZT-0.6; cam(lerp((mx-1.5,-7.5,mz-0.6),(mx-1.2,-6.6,mz+0.4),U),(mx,-1.0,mz),lens=36,fstop=4.0)
elif SC==8:  # sprocket teeth grab the chain links
    HL.update({'chain'}); build(cut=True)
    cam(lerp((XU-1.2,-7.0,ZT+0.2),(XU-0.9,-6.2,ZT+0.1),U),(XU,-2.6,ZT),lens=32,fstop=4.0)
elif SC==9:  # calm wide while the follow card shows (subject in the upper half)
    build(cut=True)
    cam(lerp((-12,-24,6),(-9,-25,6),U),(1,0,9.0),lens=30,fstop=4.0,e=0.6)
elif SC==10: # push in to one step at the bottom bend: a flat step becoming a stair
    hx=XA-1.0; build(cut=True,hero_x=hx)
    cam(lerp((hx-2.5,-9.0,zpath(hx)+2.5),(hx-1.6,-6.8,zpath(hx)+1.6),U),(hx+0.8,-1.0,zpath(hx)+0.2),lens=34,fstop=5.0)
elif SC==11: # under the step: four wheels on two rails (orange = front wheels, blue = trailing wheels)
    HL.update({'rails','wheels'}); xm=(XA+XB)/2; build(cut=True,hero_x=xm)
    o=(xm-2.3+0.8*U,-5.6,zpath(xm)-1.9+0.4*U); cam(o,(xm+0.4,-2.4,zpath(xm)-0.6),lens=30,fstop=5.0)
elif SC==12: # side, camera rides with one step: the rails spread, the neighbour drops
    HL.update({'rails','wheels'}); xm=(XA+XB)/2-1+1.5*U; build(cut=True,hero_x=xm)
    cam((xm+0.4,-9.5,zpath(xm)-0.2),(xm+0.4,-2.6,zpath(xm)-0.4),lens=34,fstop=8.0)
elif SC==13: # top end: rails come together, steps go flat
    HL.update({'rails','wheels'}); build(cut=True,hero_x=XB+1.5)
    cam(lerp((XU-6,-11,ZT+1.6),(XU-5,-10,ZT+1.2),U),(XU-3.2,-2.6,ZT+0.8),lens=30,fstop=7.0)
elif SC==14: # under the floor: steps travel back down upside down
    HL.update({'chain'}); build(cut=True)
    cam(lerp((XU-5.5,-6.5,ZT-2.2),(XU-6.5,-6.0,ZT-2.0),U),(XU-3.0,-0.5,ZT-0.8),lens=28,fstop=6.0)
elif SC==15: # the part with the teeth, close and centred, highlighted
    HL.update({'comb'}); build()
    cam(lerp((XC1+2.4,-2.2,ZZ+1.9),(XC1+1.9,-1.8,ZZ+1.5),U),(XC1-0.1,0,ZZ+0.05),lens=40,fstop=3.5)
elif SC==16: # teeth in the grooves, a shoe toe stops at the teeth
    HL.update({'comb'}); build()
    exec(open(os.path.join(HERE,'shoe.py')).read())
    sh=make_shoe(1.45); sh.location=(XC1-1.6+0.3*U,0.4,ZZ+0.02)
    cam(lerp((XC1+1.6,-2.4,ZZ+1.4),(XC1+1.3,-2.0,ZZ+1.1),U),(XC1-0.2,0.3,ZZ+0.15),lens=38,fstop=3.4)
elif SC==17: # same motor drives the handrail
    HL.update({'motor','hand'}); build(cut=True,keep_hand=True)
    cam(lerp((XU-7.0,-11.0,ZT+0.8),(XU-8.5,-13.0,ZT+1.8),U),(XU-3.5,-2.4,ZT+1.2),lens=30,fstop=4.5)
elif SC==18: # ending: dive under the top floor after an upside-down step, back toward shot 1's framing
    build(cut=True)
    cam(lerp((XU-2.2,-10.5,ZZ+0.2),(XU-1.6,-9.5,ZZ-0.6),U),(XU-0.6,-1.5,ZT+0.2),lens=30,fstop=5.0)
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False; _o.visible_transmission=False
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 24)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.05; S.cycles.adaptive_min_samples=8
if OUT.lower().endswith((".jpg",".jpeg")):
    S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
