# Escalator film ("לאן נעלמות המדרגות?") on the signature set: a mall diorama on the giant table.
# SCN = shot (1..13), TS (0..1) = time inside the shot, FR = frame number (drives the running steps).
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','solar','scenes.py')).read().split("# ---------------- the roof ----------------")[0])
exec(open(os.path.join(HERE,'model.py')).read())
S.view_settings.exposure=-0.35
SC=int(os.environ.get("SCN","1")); T=float(os.environ.get("TS","0.5")); FR=int(os.environ.get("FR","0"))
V=0.9                                   # step speed, table units per second (film at 15 fps)
SHIFT=FR/15.0*V
CUT=SC in (2,3,4,5,7,8,9,11)            # cutaway shots: near cladding off, belly off, inside visible
def lights():
    k=light('AREA',(-30,-34,34),2400,(1.0,0.88,0.72),size=16); aim(k,(0,0,8)); k['keepgloss']=1
    f=light('AREA',(30,-20,18),600,(0.7,0.8,1.0),size=14); aim(f,(0,0,8))
def build_mall(cut=False, lift=0.0):
    floors(); balustrade(); mall(); decor()
    if not cut: truss(os.path.join(HERE,"tag.png"))
    else:
        os.environ['NOBELLY']='1'; truss(os.path.join(HERE,"tag.png")); os.environ.pop('NOBELLY')
        (truss_frame() if SC not in (7,8,9) else None); tracks(); handrail_drive()
        for xi in ((XA+XB)/2-4,(XA+XB)/2+4,XU-1):
            l=light('AREA',(xi,-11,zpath(xi)-0.5),220,(1.0,0.92,0.82),size=6); aim(l,(xi,0,zpath(xi)-1.2)); l['keepgloss']=1
        for o in list(bpy.data.objects):
            n=o.name.split('.')[0]
            if n=='upblock': bpy.data.objects.remove(o,do_unlink=True)
        # the near cladding (and its tag) lifts up and away
        for o in bpy.data.objects:
            n=o.name.split('.')[0]
            if (n=='clad' and min((o.matrix_world@Vector(v)).y for v in o.bound_box)<-HY) or n=='Plane':
                o.location.z+=lift*14; o.location.y-=lift*3; o.rotation_euler.x=-lift*0.35
                if lift>=1.0: o.hide_render=True
    zt=zpath(XU)-HC-RS; zb=zpath(XL)-HC-RS; ang=-SHIFT/RS
    sprocket(XU,zt,ang); sprocket(XL,zb,ang); drive_unit(ang); chain_links(SHIFT)
    xb=XA+5*PST
    if not cut: bag(xb+0.3,1.0,zpath(xb+0.3)+0.02)
def cam(loc,tgt,lens=24,fstop=6.0): camera(Vector(loc),Vector(tgt),lens=lens,fstop=fstop)
def lerp(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(len(a)))
U=sm(T)
lights()
if SC in (1,13):
    build_mall(); moving_steps(SHIFT)
    if T<0.55 or SC==13:   # top comb: steps flatten and slip under the comb plate
        zz=Z0+RISE; cam(lerp((XC1-4.6,-2.4,zz+4.2),(XC1-3.8,-2.0,zz+3.6),U),(XC1+0.4,0.2,zz),lens=26,fstop=5.0)
    else:                   # bottom: a step comes up out of the floor
        cam(lerp((XC0-4.5,-5.0,Z0+2.6),(XC0-3.6,-4.2,Z0+2.2),U),(XC0+1.2,0,Z0+0.3),lens=26,fstop=5.0)
elif SC==2:
    build_mall(cut=True,lift=U); moving_steps(SHIFT)
    xm=(XA+XB)/2; cam(lerp((xm-5,-10.5,zpath(xm)+1.2),(xm-3.5,-9.0,zpath(xm)+0.4),U),(xm+1,0,zpath(xm)-1.2),lens=22)
elif SC==3:   # camera travels along the chain loop
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    x=XA-2+(XB-XA+4)*U; cam((x-2.5,-6.5,zpath(x)-0.8),(x+2,0,zpath(x)-1.3),lens=20,fstop=5.0)
elif SC==4:   # motor and gearbox at the top
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    zt=zpath(XU)-HC-RS; cam(lerp((XU-7.5,-8.5,zt+1.5),(XU-6.5,-7.0,zt+1.0),U),(XU-1.6,0,zt-0.2),lens=26,fstop=5.5)
elif SC==5:   # follow line: the whole machine running, wide
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    cam(lerp((-3,-25,9.5),(-1,-23,9.0),U),(1,0,7.5),lens=22,fstop=9.0)
elif SC==6:   # one step hangs in the air, camera circles it
    build_mall(); moving_steps(SHIFT)
    me=step_mesh(); o=bpy.data.objects.new("hero",me); bpy.context.collection.objects.link(o)
    c=Vector((XA+1,-10.0,Z0+4.0)); o.location=c; o.rotation_euler=(-0.35,-0.55,math.radians(90)+(U-0.5)*0.5)
    cam((c.x+0.2-1.5*(U-0.5),c.y-7.0,c.z+4.2),(c.x,c.y+0.3,c.z-0.2),lens=30,fstop=4.0)
elif SC==7:   # wheels close up: front pair on the chain track, back pair on the trailing track
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    x=(XA+XB)/2-1+U*1.5; cam((x-1.5,-6.2,zpath(x)-1.0),(x+0.6,-SW/2,zpath(x)-0.7),lens=30,fstop=3.5)
elif SC==8:   # side view: tracks apart in the middle, steps stack into stairs
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    xm=(XA+XB)/2; cam(lerp((xm-2,-14,zpath(xm)-0.4),(xm,-13,zpath(xm)-0.2),U),(xm,0,zpath(xm)-0.9),lens=24,fstop=8.0)
elif SC==9:   # top end: tracks meet, steps go flat, round the sprocket and back upside down
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    zt=zpath(XU)-HC-RS; cam(lerp((XU-5,-15,zt+1.5),(XU-4,-13,zt+0.6),U),(XU-3.0,0,zt+0.2),lens=28,fstop=7.0)
elif SC==10:  # comb macro with a small shoe sliding off over the teeth
    build_mall(); moving_steps(SHIFT)
    zz=Z0+RISE; sx=XC1-1.4+U*2.2
    soleM=mat("soleM",(0.9,0.9,0.88),0.55); fab=nodes_mat("knit")
    m_,nt_,b_=fab; b_.inputs["Base Color"].default_value=(0.42,0.05,0.06,1); b_.inputs["Roughness"].default_value=0.85
    tc_=nt_.nodes.new("ShaderNodeTexCoord"); wv=nt_.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=60; wv.inputs["Distortion"].default_value=2
    nt_.links.new(tc_.outputs["Object"],wv.inputs["Vector"]); bp=nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.35
    nt_.links.new(wv.outputs["Fac"],bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"],b_.inputs["Normal"])
    sole=obox("sole",(sx,0.6,zz+0.11),(1.5,0.56,0.16),soleM,0.07)
    for j in range(9): obox("tread",(sx-0.62+j*0.155,0.6,zz+0.035),(0.08,0.5,0.03),dark,0.0)
    up=obox("upper",(sx-0.05,0.6,zz+0.4),(1.35,0.5,0.55),m_,0.0)
    for v in up.data.vertices:
        if v.co.x>0 and v.co.z>0: v.co.z-=0.22; v.co.x-=0.12     # toe slopes down
    sd=up.modifiers.new("s","SUBSURF"); sd.levels=3; sd.render_levels=3
    for p in up.data.polygons: p.use_smooth=True
    obox("collar",(sx-0.5,0.6,zz+0.66),(0.42,0.36,0.06),dark,0.03)
    obox("toecap",(sx+0.55,0.6,zz+0.22),(0.38,0.55,0.12),soleM,0.05)
    obox("tongue",(sx-0.05,0.6,zz+0.68),(0.35,0.3,0.1),m_,0.04,rot=(0,math.radians(-18),0))
    for j in range(5): tubePoly([(sx+0.08-j*0.11,0.42,zz+0.6-j*0.025),(sx+0.08-j*0.11,0.78,zz+0.6-j*0.025)],0.018,soleM)
    cam(lerp((XC1-2.2,-2.0,zz+1.1),(XC1-1.8,-1.6,zz+0.9),U),(XC1+0.2,0.4,zz+0.05),lens=40,fstop=2.8)
elif SC==11:  # handrail: same motor turns the handrail drive
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    zt=zpath(XU)-HC-RS; cam(lerp((XU-6,-10,zt+3.5),(XU-5,-8.5,zt+3.0),U),(XU-1.2,-HY,zt+1.6),lens=28,fstop=5.0)
elif SC==12:  # the first escalator: a ride on an old pier
    wm,wnt,wb=nodes_mat("seaM"); wb.inputs["Base Color"].default_value=(0.02,0.09,0.1,1); wb.inputs["Roughness"].default_value=0.05
    wb.inputs["Transmission Weight"].default_value=0.6; wb.inputs["IOR"].default_value=1.33
    wtc=wnt.nodes.new("ShaderNodeTexCoord"); wn=wnt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value=1.6; wn.inputs["Detail"].default_value=8
    wnt.links.new(wtc.outputs["Object"],wn.inputs["Vector"]); wbp=wnt.nodes.new("ShaderNodeBump"); wbp.inputs["Strength"].default_value=0.6
    wnt.links.new(wn.outputs["Fac"],wbp.inputs["Height"]); wnt.links.new(wbp.outputs["Normal"],wb.inputs["Normal"])
    obox("sea",(0,-2,0.15),(50,30,0.3),wm,0.02)
    def wood(name,col):
        m,nt,b=nodes_mat(name); tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.15,1.0,1.0)
        nt.links.new(tc.outputs["Object"],mp.inputs["Vector"]); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=14; n.inputs["Detail"].default_value=10; n.inputs["Distortion"].default_value=3
        nt.links.new(mp.outputs["Vector"],n.inputs["Vector"]); cr=nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color=(col[0]*0.3,col[1]*0.3,col[2]*0.32,1); cr.color_ramp.elements[0].position=0.3; cr.color_ramp.elements[1].position=0.7; cr.color_ramp.elements[1].color=(*col,1)
        nt.links.new(n.outputs["Fac"],cr.inputs[0]); nt.links.new(cr.outputs["Color"],b.inputs["Base Color"])
        bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.4; nt.links.new(n.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
        b.inputs["Roughness"].default_value=0.75; return m
    rr=random.Random(4)
    planks=[wood("plank%d"%i,(0.3+0.05*rr.random(),0.22+0.03*rr.random(),0.15)) for i in range(4)]
    for i in range(14): obox("deck",(-14+i*1.6,-2,4.2+rr.uniform(-0.03,0.03)),(1.5,9,0.3),planks[i%4],0.04,rot=(0,0,rr.uniform(-0.01,0.01)))
    pileM=wood("pile",(0.22,0.15,0.09))
    for i in range(7):
        for sy in (-1,1): cyl((-13+i*3.6,-2+sy*4,2.0),0.35,4.2,pileM)
        tubePoly([(-13+i*3.6,-6.2,5.6),(-13+i*3.6+3.6,-6.2,5.6)],0.06,mat("rope",(0.55,0.45,0.3),0.9)) if i<6 else None
        cyl((-13+i*3.6,-6.2,4.9),0.12,1.5,pileM)
    a=math.radians(25); L=12
    for j in range(16):
        t=(j/16+U*0.2)%1.0; x=-3+t*L*math.cos(a); z=4.4+t*L*math.sin(a)
        obox("slat",(x,-2,z),(0.65,3.2,0.12),planks[j%4],0.02)
    for sy in (-1,1):
        tubePoly([(-3,-2+sy*1.8,4.9),(-3+L*math.cos(a),-2+sy*1.8,4.9+L*math.sin(a))],0.12,planks[1])
        obox("side",(-3+L/2*math.cos(a),-2+sy*1.75,4.4+L/2*math.sin(a)-0.3),(L,0.12,1.0),planks[2],0.03,rot=(0,-a,0))
    for x in (-12,6):
        cyl((x,-6,6.4),0.1,4.4,dark); sph((x,-6,8.8),(0.3,0.3,0.3),emit("lampE",(1,0.82,0.55),2),16)
    cam(lerp((-11,-15,8.5),(-9.5,-13.5,8.0),U),(1,-2,7),lens=26,fstop=6.0)
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False; _o.visible_glossy=False; _o.visible_transmission=False
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; cam(v[0:3],v[3:6],lens=v[6] if len(v)>6 else 24)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.05; S.cycles.adaptive_min_samples=8
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
