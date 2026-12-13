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
        truss_frame(); tracks(); handrail_drive()
        for o in list(bpy.data.objects):
            n=o.name.split('.')[0]
            if n=='upblock': bpy.data.objects.remove(o,do_unlink=True)
        # the near cladding (and its tag) lifts up and away
        for o in bpy.data.objects:
            n=o.name.split('.')[0]
            if (n=='clad' and min((o.matrix_world@Vector(v)).y for v in o.bound_box)<-HY) or n=='Plane':
                o.location.z+=lift*16; o.location.y-=lift*10; o.rotation_euler.x=-lift*0.5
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
        zz=Z0+RISE; cam(lerp((XC1-5.5,-5.5,zz+3.2),(XC1-4.2,-4.6,zz+2.6),U),(XC1+0.3,0,zz+0.2),lens=26,fstop=5.0)
    else:                   # bottom: a step comes up out of the floor
        cam(lerp((XC0-4.5,-5.0,Z0+2.6),(XC0-3.6,-4.2,Z0+2.2),U),(XC0+1.2,0,Z0+0.3),lens=26,fstop=5.0)
elif SC==2:
    build_mall(cut=True,lift=U); moving_steps(SHIFT)
    xm=(XA+XB)/2; cam(lerp((xm-6,-24,zpath(xm)+2),(xm-3,-20,zpath(xm)+1),U),(xm+1,0,zpath(xm)-1),lens=24)
elif SC==3:   # camera travels along the chain loop
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    x=XA-2+(XB-XA+4)*U; cam((x-3,-9.5,zpath(x)-0.6),(x+2,0,zpath(x)-1.4),lens=22,fstop=5.0)
elif SC==4:   # motor and gearbox at the top
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    zt=zpath(XU)-HC-RS; cam(lerp((XU-7.5,-8.5,zt+1.5),(XU-6.5,-7.0,zt+1.0),U),(XU-1.6,0,zt-0.2),lens=26,fstop=5.5)
elif SC==5:   # follow line: the whole machine running, wide
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    cam(lerp((-4,-36,9),(-2,-33,9.5),U),(1,0,7.0),lens=22,fstop=9.0)
elif SC==6:   # one step hangs in the air, camera circles it
    build_mall(); moving_steps(SHIFT)
    me=step_mesh(); o=bpy.data.objects.new("hero",me); bpy.context.collection.objects.link(o)
    c=Vector((XA+4,-0.5,zpath(XA+4)+5.0)); o.location=c; o.rotation_euler=(0.15,0,0.3+U*0.6)
    a=math.radians(-120+U*70); cam((c.x+9*math.cos(a),c.y+9*math.sin(a),c.z+2.5),(c.x+0.4,c.y,c.z),lens=30,fstop=4.0)
elif SC==7:   # wheels close up: front pair on the chain track, back pair on the trailing track
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    x=(XA+XB)/2-1+U*1.5; cam((x-1.5,-6.2,zpath(x)-1.0),(x+0.6,-SW/2,zpath(x)-0.7),lens=30,fstop=3.5)
elif SC==8:   # side view: tracks apart in the middle, steps stack into stairs
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    xm=(XA+XB)/2; cam(lerp((xm-2,-30,zpath(xm)-0.5),(xm,-28,zpath(xm)),U),(xm,0,zpath(xm)-0.5),lens=40,fstop=8.0)
elif SC==9:   # top end: tracks meet, steps go flat, round the sprocket and back upside down
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    zt=zpath(XU)-HC-RS; cam(lerp((XU-5,-15,zt+1.5),(XU-4,-13,zt+0.6),U),(XU-3.0,0,zt+0.2),lens=28,fstop=7.0)
elif SC==10:  # comb macro with a small shoe sliding off over the teeth
    build_mall(); moving_steps(SHIFT)
    zz=Z0+RISE; sx=XC1-1.4+U*2.2
    obox("sole",(sx,0.6,zz+0.12),(1.45,0.55,0.16),mat("soleM",(0.92,0.92,0.9),0.6),0.07)
    obox("upper",(sx-0.1,0.6,zz+0.42),(1.1,0.5,0.5),mat("shoeM",(0.12,0.25,0.6),0.5,coat=0.2),0.18)
    cam(lerp((XC1-2.2,-2.0,zz+1.1),(XC1-1.8,-1.6,zz+0.9),U),(XC1+0.2,0.4,zz+0.05),lens=40,fstop=2.8)
elif SC==11:  # handrail: same motor turns the handrail drive
    build_mall(cut=True,lift=1.0); moving_steps(SHIFT)
    zt=zpath(XU)-HC-RS; cam(lerp((XU-6,-10,zt+3.5),(XU-5,-8.5,zt+3.0),U),(XU-1.2,-HY,zt+1.6),lens=28,fstop=5.0)
elif SC==12:  # the first escalator: a ride on an old pier
    water=mat("seaM",(0.03,0.18,0.25),0.08,coat=0.8); obox("sea",(0,-2,0.15),(50,30,0.3),water,0.02)
    plank=mat("plankM",(0.42,0.27,0.15),0.65,noise=0.2,nscale=60)
    for i in range(14): obox("deck",(-14+i*1.6,-2,4.2),(1.5,9,0.3),plank,0.04)
    for i in range(7):
        for sy in (-1,1): cyl((-13+i*3.6,-2+sy*4,2.0),0.35,4.2,mat("pile",(0.25,0.16,0.09),0.7))
    a=math.radians(25); L=12
    for j in range(16):
        t=(j/16+U*0.2)%1.0; x=-3+t*L*math.cos(a); z=4.4+t*L*math.sin(a)
        obox("slat",(x,-2,z),(0.65,3.2,0.12),plank,0.02)
    for sy in (-1,1):
        tubePoly([(-3,-2+sy*1.8,4.9),(-3+L*math.cos(a),-2+sy*1.8,4.9+L*math.sin(a))],0.12,plank)
        obox("side",(-3+L/2*math.cos(a),-2+sy*1.75,4.4+L/2*math.sin(a)-0.3),(L,0.12,1.0),plank,0.03,rot=(0,-a,0))
    for x in (-12,6):
        cyl((x,-6,6.4),0.1,4.4,dark); sph((x,-6,8.8),(0.35,0.35,0.35),emit("lampE",(1,0.85,0.6),3),16)
    cam(lerp((-14,-20,10),(-12,-18,9),U),(1,-2,7),lens=26,fstop=8.0)
for _o in bpy.data.objects:
    if _o.type=='LIGHT' and not _o.get('shop'): _o.visible_camera=False
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; cam(v[0:3],v[3:6],lens=v[6] if len(v)>6 else 24)
S.cycles.samples=SMP
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
