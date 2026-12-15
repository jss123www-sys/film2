# Goosebumps ("עור ברווז"), line B, 15.12.2026. Script v2 (Harvard 2020 study, in mice).
# Library: tapwater head (fivesec/caffeine/knuckles stack: skin, hand, lab_bench, lathe, tube, finish).
# Lighting rule (Levi 15.12): nothing self-lit except real lights (alarm beacon, the nerve signal, which carries its own lamp).
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler
GD=os.path.dirname(os.path.abspath(__file__)); TD=os.path.join(GD,'..','tapwater')
_t=open(os.path.join(TD,'scenes.py')).read()
_h=_t.split("\n# ---------------- scenes ----------------")[0].replace("TD=os.path.dirname(os.path.abspath(__file__))","TD=%r"%TD)
exec(_h)
GLOSS_OK=GLOSS_OK+("hairM","sig","btn","beacon","eye","snow","wet")
random.seed(7)
def studio_world(cam=(0.035,0.04,0.05),refl=(0.30,0.29,0.27)):
    nt=W.node_tree; nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputWorld"); lp=nt.nodes.new("ShaderNodeLightPath")
    b1=nt.nodes.new("ShaderNodeBackground"); b1.inputs[0].default_value=(*refl,1); b1.inputs[1].default_value=1.0
    b2=nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value=(*cam,1); b2.inputs[1].default_value=1.0
    mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); nt.links.new(b1.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
def nodome():
    d=bpy.data.objects.get('dome')
    if d: d.hide_render=True
def key3(c,k=1.0,warm=(1,0.93,0.84),cool=(0.72,0.84,1.0),d=6.0):
    c=Vector(c)
    l=light('AREA',c+Vector((-0.8*d,-0.7*d,0.8*d)),900*k*(d/6)**2,warm,size=0.5*d); aim(l,c)
    l=light('AREA',c+Vector((0.9*d,-0.4*d,0.2*d)),280*k*(d/6)**2,cool,size=0.5*d); aim(l,c)
    l=light('AREA',c+Vector((0.2*d,0.9*d,0.6*d)),420*k*(d/6)**2,(1,0.85,0.7),size=0.4*d); aim(l,c)
# ---------------- materials ----------------
HAIRM=pm("hairM",(0.06,0.04,0.028),0.38)
NEWH=pm("hairN",(0.10,0.07,0.045),0.4)
EPI=pm("epi",(0.78,0.56,0.44),0.6,sss=0.2,sss_rad=(1,0.5,0.3),bumps=(('voro',60,0.35,None),('noise',300,0.15,None)))
DERM=pm("derm",(0.80,0.42,0.40),0.55,sss=0.25,sss_rad=(1,0.4,0.3),bumps=(('wave',18,0.3,'X'),('noise',90,0.2,None)))
FAT=pm("fatM",(0.93,0.74,0.32),0.4,sss=0.3,sss_rad=(1,0.8,0.3))
FOLL=pm("foll",(0.86,0.52,0.46),0.5,sss=0.25,bumps=(('noise',120,0.2,None),))
MUSC=pm("musc",(0.70,0.16,0.16),0.45,sss=0.3,sss_rad=(1,0.3,0.2),bumps=(('wave',90,0.5,'Y'),))
NERVE=pm("nerv",(0.95,0.80,0.30),0.4,sss=0.2,bumps=(('wave',70,0.3,'X'),))
SIG=pm("sig",(1.0,0.95,0.7),0.2,emit=(1.0,0.92,0.6),es=12.0)
CELL0=(0.42,0.48,0.62); CELL1=(1.0,0.55,0.18)
SNOW=pm("snow",(0.92,0.94,0.98),0.6,sss=0.3,sss_rad=(0.6,0.8,1.0),bumps=(('noise',40,0.3,None),('voro',140,0.2,None)))
ARMSK=skin("armsk",(0.60,0.36,0.25)); ARMSK.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value=0.06
# ---------------- forearm with goosebumps ----------------
def forearm(gb=0.0,stand=0.0,x0=-4.0,x1=4.0,a0=0.15,a1=math.pi-0.15,R=1.0,nu=700,nv=280,seed=3,nh=520,taper=False,ZF=1.0):
    """top half of a forearm (axis X), a grid wrapped round a cylinder; every follicle raises a soft bump scaled by gb;
    body hairs lie along the arm and stand up with `stand`."""
    rng=np.random.default_rng(seed)
    xs=np.linspace(x0,x1,nu); an=np.linspace(a0,a1,nv); X,A=np.meshgrid(xs,an,indexing='ij'); H=np.zeros_like(X)
    nb=int((x1-x0)*(a1-a0)*R*55); bx=rng.uniform(x0,x1,nb); ba=rng.uniform(a0,a1,nb)
    dx=(x1-x0)/(nu-1); da=(a1-a0)*R/(nv-1); sig=0.045; amp=0.022*gb*rng.uniform(0.6,1.2,nb)
    if gb>0:
        r=int(3*sig/dx)+1; ra=int(3*sig/da)+1
        for k in range(nb):
            i=int((bx[k]-x0)/dx); j=int((ba[k]-a0)*R/da)
            i0,i1=max(0,i-r),min(nu,i+r+1); j0,j1=max(0,j-ra),min(nv,j+ra+1)
            ddx=X[i0:i1,j0:j1]-bx[k]; dda=(A[i0:i1,j0:j1]-ba[k])*R
            H[i0:i1,j0:j1]+=amp[k]*np.exp(-(ddx*ddx+dda*dda)/(sig*sig))
    TP=(1.1-0.25*(X-x0)/(x1-x0)) if taper else np.ones_like(X); Rr=(R+H)*TP; P=np.stack([X,Rr*np.cos(A),Rr*np.sin(A)*ZF],-1).reshape(-1,3)
    me=bpy.data.meshes.new("arm"); faces=[]
    idx=np.arange(nu*nv).reshape(nu,nv)
    q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
    me.from_pydata(P.tolist(),[],q.tolist()); me.update()
    for pg in me.polygons: pg.use_smooth=True
    o=bpy.data.objects.new("arm",me); bpy.context.collection.objects.link(o); me.materials.append(ARMSK)
    # inner half so the silhouette stays round from low cameras
    ab=lathe_m("armback",[(x0-0.01,R*0.995*(1.1 if taper else 1)),(x1+0.01,R*0.995*(0.85 if taper else 1))],ARMSK,ax='X',a0=a1-0.02,a1=a0+2*math.pi+0.02,close=False); ab.scale=(1,1,ZF)
    # hairs: the first nh follicles carry a visible hair, the rest are fine down
    cu=bpy.data.curves.new("hairs",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.0034; cu.bevel_resolution=2
    for k in range(min(nh,nb)):
        x,a=bx[k],ba[k]; n=Vector((0,math.cos(a),math.sin(a))); t=Vector((1,0,0)).lerp(Vector((0,-math.sin(a),math.cos(a))),0.15*rng.uniform(-1,1)).normalized()
        L=rng.uniform(0.18,0.34); dlie=(t*0.96+n*0.16).normalized(); dup=(n*0.88+t*0.35).normalized(); d=dlie.lerp(dup,stand).normalized()
        tp=(1.1-0.25*(x-x0)/(x1-x0)) if taper else 1.0; base=Vector((x,(R-0.006)*tp*math.cos(a),(R-0.006)*tp*math.sin(a)*ZF))
        sp=cu.splines.new('POLY'); sp.points.add(4)
        for m_ in range(5):
            f=m_/4; p=base+d*L*f+n*(-0.03*f*f*(1-0.6*stand))+t*0.03*f*f
            sp.points[m_].co=(p.x,p.y,p.z,1); sp.points[m_].radius=1.0-0.75*f
    ho=bpy.data.objects.new("hairs",cu); bpy.context.collection.objects.link(ho); cu.materials.append(HAIRM)
    return o
def arm_ends(x0,x1,R=1.0,ZF=0.88):
    root,arm,me=hand("h",'right',(0,0,0),rot=(0,0,0),scale=24.0,curl={'index':(12,18,8),'middle':(14,20,8),'ring':(16,22,10),'pinky':(18,24,12)},thumb=(10,10,5),sk=ARMSK)
    bpy.context.view_layer.update(); pb=arm.pose.bones; MW=arm.matrix_world
    w=MW@pb['wrist'].head; m=MW@pb['middle-finger-phalanx-proximal'].head; d=(m-w).normalized()
    q=d.rotation_difference(Vector((1,0,0))); root.rotation_euler=q.to_euler(); bpy.context.view_layer.update()
    # roll so the back of the hand faces up (+z): index on -y side for a right hand seen from above
    ii=MW@pb['index-finger-phalanx-proximal'].head; pp=MW@pb['pinky-finger-phalanx-proximal'].head
    side=(ii-pp); side.x=0
    if side.length>1e-6:
        ang=math.atan2(side.z,side.y); root.rotation_euler=(Euler((ang+math.pi,0,0),'XYZ').to_quaternion()@q).to_euler()
    bpy.context.view_layer.update(); w=arm.matrix_world@pb['wrist'].head
    root.location=Vector(root.location)+(Vector((x1-0.25,0,0))-w)
    knit=pm("knit",(0.20,0.26,0.36),0.85,bumps=(('wave',60,0.6,'X'),('noise',200,0.3,None)))
    cf=lathe_m("cuff",[(x0-3.0,R*1.42),(x0-0.4,R*1.40),(x0,R*1.30),(x0+0.12,R*1.18),(x0+0.12,R*1.05)],knit,ax='X',seg=64); cf.scale=(1,1,ZF)
def snowflakes(n,box_,U,seed=4,size=0.02,speed=(1.5,0,-0.6)):
    rng=random.Random(seed); m=SNOW
    for k in range(n):
        p=Vector((rng.uniform(*box_[0]),rng.uniform(*box_[1]),rng.uniform(*box_[2])))+Vector(speed)*U*rng.uniform(0.7,1.3)
        s=size*rng.uniform(0.5,1.4); sph(tuple(p),(s,s,s*0.6),m,8)
def cold_set():
    nodome(); studio_world(cam=(0.06,0.09,0.14),refl=(0.40,0.45,0.52))
# ---------------- skin cross-section ----------------
def follicle(name,exit_pt,ang,L=1.55,r=0.10,hair_out=0.9,hair_r=0.016,mat_h=HAIRM,grow=1.0):
    """follicle + hair under an empty at the skin exit point; ang = angle from the surface (deg); tilt toward -x"""
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=exit_pt; e.rotation_euler=(0,math.radians(-(90-ang)),0)
    f=lathe_m(name+"f",[(-L,0.0),(-L,r*1.25),(-L+0.25,r*1.35),(-L+0.45,r*0.9),(-0.1,r),(0.0,r*0.8)],FOLL,seg=32,a0=0.0,a1=math.pi,close=False); f.parent=e
    f.modifiers.new("t","SOLIDIFY").thickness=0.012
    b=sph((0,0,-L+0.14),(r*0.9,r*0.9,r*0.9),pm(name+"pap",(0.62,0.22,0.22),0.5,sss=0.3),16); b.parent=e
    cut=lathe_m(name+"cut",[(-L-0.03,0.0),(-L-0.03,r*1.3),(-L+0.25,r*1.4),(-L+0.45,r*0.95),(0.35,r*1.03),(0.35,0.0)],FOLL,seg=32); cut.parent=e
    cut.hide_render=True; cut.display_type='WIRE'
    for tn in ("dermB","epiS"):
        t_=bpy.data.objects.get(tn)
        if t_: bo=t_.modifiers.new("g"+name,"BOOLEAN"); bo.operation='DIFFERENCE'; bo.object=cut; bo.solver='EXACT'
    hl=(L-0.12+hair_out)*grow
    z0=-L+0.12; pts=[(0.012*math.sin(k*0.9)+0.03*(k/6)**2*(1 if hl>L else 0),0,z0+hl*k/6) for k in range(7)]
    h=tube(name+"h",pts,hair_r,mat_h,taper=[1.0,0.95,0.9,0.85,0.75,0.55,0.15]); h.parent=e
    bb=lathe_m(name+"bulb",[(-L+0.02,0.0),(-L+0.05,r*0.75),(-L+0.2,r*0.8),(-L+0.34,hair_r*1.1),(-L+0.36,0.0)],mat_h,seg=24); bb.parent=e
    return e
def section_block(bump_x=(),bump=0.0,w=7.0):
    """skin block cut at y=0 seen from -y: epidermis, dermis, fat; top at z=0 with bumps around hair exits"""
    nu,nv=360,60; xs=np.linspace(-w/2,w/2,nu); ys=np.linspace(0,2.5,nv); X,Y=np.meshgrid(xs,ys,indexing='ij'); Z=np.zeros_like(X)
    for bx in bump_x: Z+=0.12*bump*np.exp(-((X-bx)**2)/0.09)
    def sheet(name,z0,m,th):
        P=np.stack([X,Y,Z+z0],-1).reshape(-1,3); idx=np.arange(nu*nv).reshape(nu,nv)
        q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
        me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],q.tolist()); me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
        me.materials.append(m); s=o.modifiers.new("t","SOLIDIFY"); s.thickness=th; s.offset=-1.0; return o
    sheet("epiS",0.0,EPI,0.16)
    box("dermB",(0,1.255,-0.85),(w,2.49,1.62),DERM,0.0)
    box("fatB",(0,1.25,-2.05),(w,2.5,0.42),FAT,0.02)
    for k in range(26): sph((-w/2+0.15+k*w/26,0.035,-2.02+0.08*math.sin(k*2.1)),(0.15,0.10,0.16),FAT,16)
    # collagen fibres and small vessels on the cut face
    tube("ves1",[(-w/2+0.1,0.006,-1.25),(-1.2,0.006,-1.15),(0.8,0.006,-1.3),(w/2-0.1,0.006,-1.2)],0.05,pm("vesR",(0.62,0.06,0.06),0.35,sss=0.3))
    tube("ves2",[(-w/2+0.1,0.006,-1.42),(-0.6,0.006,-1.5),(1.2,0.006,-1.38),(w/2-0.1,0.006,-1.46)],0.04,pm("vesB",(0.18,0.16,0.55),0.35,sss=0.2))
def muscle(e,anchor,k,name="mu"):
    """arrector muscle: from the follicle's side (a point in the follicle's frame) to an anchor under the epidermis"""
    bpy.context.view_layer.update(); p0=e.matrix_world@Vector((0.11,0,-0.75)); p1=Vector(anchor)
    mid=(p0+p1)/2+Vector((0,0.0,-0.05)); r0=0.035+0.03*k
    return tube(name,[tuple(p0),tuple(mid),tuple(p1)],r0,MUSC,taper=[0.5,1.0,0.6])
def section_lights(c=(0,0,-0.6),k=1.0):
    nodome(); studio_world(cam=(0.05,0.035,0.045),refl=(0.26,0.23,0.22)); c=Vector(c)
    l=light('AREA',c+Vector((-6.0,-1.8,5.5)),2100*k,(1,0.93,0.84),size=4.5); aim(l,c)       # key: from the side and above
    l=light('AREA',c+Vector((0.5,-0.6,7.5)),800*k,(1,0.97,0.92),size=6); aim(l,c)          # soft top light
    l=light('AREA',c+Vector((3.5,-7.0,0.8)),260*k,(0.75,0.85,1.0),size=5); aim(l,c)         # weak front fill
    l=light('AREA',c+Vector((2.0,5.0,3.5)),600*k,(1,0.85,0.7),size=3); aim(l,c)             # rim
def signal(p,s=0.09,e=1.0):
    o=sph(tuple(p),(s,s,s),SIG,16); l=light('POINT',tuple(Vector(p)+Vector((0,-0.15,0))),40*e,(1,0.9,0.6),size=0.05); return o
def along(pts,u):
    seg=[(Vector(a),Vector(b)) for a,b in zip(pts[:-1],pts[1:])]; Ls=[(b-a).length for a,b in seg]; T=sum(Ls)*max(0,min(1,u))
    for (a,b),L_ in zip(seg,Ls):
        if T<=L_: return a+(b-a)*(T/L_)
        T-=L_
    return seg[-1][1]
HX=(-2.0,0.4,2.6)
def section_scene(contract=0.0,bump=0.0,sig_u=None,cells=None,newgrow=None):
    section_block(bump_x=HX,bump=bump)
    es=[]
    for i,x in enumerate(HX):
        ang=32+40*contract
        e=follicle("fo%d"%i,(x,0.0,0.02),ang); es.append(e)
        an=(x-0.55,0.0,-0.22); muscle(e,an,contract,"mu%d"%i)
    nv=[(-3.4,-0.012,-0.95),(-2.4,-0.012,-0.95),(-0.6,-0.012,-1.0),(1.0,-0.012,-0.92),(3.4,-0.012,-0.98)]
    tube("nerve",nv,0.045,NERVE)
    br=[]
    for i,x in enumerate(HX):
        bpy.context.view_layer.update(); tgt=es[i].matrix_world@Vector((0.11,0,-0.8))
        b0=Vector((x-0.2,-0.012,-0.96)); pts=[tuple(b0),tuple((b0+tgt)/2+Vector((0.05,0,0))),tuple(tgt)]
        tube("nb%d"%i,pts,0.018,NERVE); br.append(pts)
    if sig_u is not None:
        if sig_u<0.55: signal(along(nv,sig_u/0.55*0.92))
        else:
            for pts in br: signal(along(pts,(sig_u-0.55)/0.45),s=0.045,e=0.7)
    if cells is not None:
        for i,e in enumerate(es):
            rng=random.Random(i)
            for j in range(9):
                p=e.matrix_world@Vector((rng.uniform(0.08,0.16)*(1 if j%2 else -1),0,-0.6-0.05*j+rng.uniform(-0.03,0.03)))
                c=tuple(a+(b-a)*cells for a,b in zip(CELL0,CELL1)); s=0.05*(1+0.25*cells*abs(math.sin(j*1.7+cells*9)))
                sph((p.x,-0.02,p.z),(s,s,s),pm("cell%d%d"%(i,j),c,0.4,sss=0.3,sss_rad=(1,0.6,0.4)),14)
    if newgrow is not None:
        for i,x in enumerate(HX):
            follicle("nf%d"%i,(x+0.45,0.0,0.02),52,L=1.1,r=0.07,hair_out=0.7,hair_r=0.011,mat_h=NEWH,grow=max(0.05,newgrow))
    return es
# ---------------- alarm panel ----------------
def alarm_panel(press=0.0,spin=0.0,on=0.0):
    box("wallA",(0,3.0,4),(30,0.4,16),pm("wallA",(0.55,0.57,0.60),0.7,bumps=(('noise',30,0.2,None),('voro',90,0.1,None))),0.0)
    box("floorA",(0,-4,-0.2),(30,16,0.4),pm("floorA",(0.42,0.42,0.43),0.6,bumps=(('noise',20,0.2,None),)),0.0)
    hz=bpy.data.materials.new("hazard"); hz.use_nodes=True; nt=hz.node_tree; b=nt.nodes["Principled BSDF"]
    wv=nt.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.bands_direction='DIAGONAL'; wv.inputs["Scale"].default_value=1.2; wv.wave_profile='SAW'
    tcc=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tcc.outputs["Object"],wv.inputs[0])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation='CONSTANT'; cr.color_ramp.elements[0].color=(0.02,0.02,0.02,1); cr.color_ramp.elements[1].position=0.5; cr.color_ramp.elements[1].color=(0.95,0.68,0.02,1)
    nt.links.new(wv.outputs["Fac"],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.5
    box("plate",(0,2.7,2.4),(4.2,0.3,4.2),hz,0.08)
    box("plateIn",(0,2.52,2.4),(3.0,0.1,3.0),pm("plateIn",(0.20,0.21,0.23),0.5,bumps=(('noise',200,0.1,None),)),0.05)
    for sx in (-1.8,1.8):
        for sz in (0.5,4.3): cyl((sx,2.5,sz),0.08,0.06,STEELP,rot=(math.pi/2,0,0),seg=16)
    dz=-0.18*press
    btn=lathe_m("btn",[(0,0.0),(0,0.95),(0.25,1.0),(0.45,0.95),(0.6,0.7),(0.66,0.0)],pm("btn",(0.85,0.03,0.02),0.25,coat=0.6),loc=(0,2.45+0.0-dz,2.4),rot=(math.pi/2,0,0),seg=48)
    lathe_m("collar",[(0,0.0),(0,0.75),(0.35,0.75),(0.35,0.0)],pm("collar",(0.85,0.78,0.10),0.4),loc=(0,2.47,2.4),rot=(math.pi/2,0,0),seg=48)
    # beacon on top: a real red lamp with a reflector that spins
    lathe_m("bbase",[(0,0.0),(0,0.55),(0.3,0.55),(0.3,0.0)],pm("bbase",(0.1,0.1,0.11),0.4),loc=(0,2.62,4.5),seg=32)
    box("bmount",(0,2.78,4.55),(0.9,0.12,0.5),STEELP,0.03)
    lathe_m("beacon",[(0,0.5),(0.5,0.5),(0.75,0.42),(0.9,0.0)],pm("beacon",(0.95,0.12,0.06),0.08,trans=0.85,ior=1.45),loc=(0,2.62,4.8),seg=48)
    bulb=sph((0,2.62,5.15),(0.12,0.12,0.12),pm("bulb",(1,0.4,0.3),0.3,emit=(1.0,0.15,0.05),es=40*on),12)
    if on>0:
        a=spin*2*math.pi
        l=light('SPOT',(0,2.62,5.15),2500*on,(1,0.1,0.04)); l.data.spot_size=math.radians(40); l.rotation_euler=(math.radians(90),0,a)
        l=light('POINT',(0,2.2,5.15),400*on,(1,0.15,0.06),size=0.2)
# ---------------- microscope ----------------
def microscope(x,y):
    """lab microscope: rounded enamel base with a lamp, C-shaped arm, black stage with clips and a slide,
    turret with three objectives, binocular head, focus knobs"""
    wm=pm("scopeW",(0.90,0.90,0.88),0.3,coat=0.4,bumps=(('noise',80,0.03,None),)); dk=pm("scopeD",(0.06,0.06,0.07),0.4,bumps=(('noise',200,0.1,None),))
    st=STEELP
    box("msb",(x,y,0.22),(2.0,2.6,0.44),wm,0.2)
    lathe_m("lamp",[(0,0.0),(0,0.22),(0.06,0.22),(0.06,0.0)],dk,loc=(x,y-0.35,0.44),seg=24)
    sph((x,y-0.35,0.5),(0.14,0.14,0.04),pm("lampL",(1,0.95,0.85),0.1,emit=(1,0.95,0.85),es=3.0),16)
    l=light('POINT',(x,y-0.35,0.75),25,(1,0.95,0.85),size=0.1)
    tube("msarm",[(x,y+0.9,0.4),(x,y+1.05,1.6),(x,y+0.95,2.8),(x,y+0.4,3.5),(x,y-0.05,3.6)],0.28,wm)
    box("mss",(x,y-0.35,1.35),(1.7,1.5,0.12),dk,0.05)
    for sx in (-0.45,0.45): box("clip",(x+sx,y-0.55,1.43),(0.12,0.6,0.03),st,0.01)
    box("slide",(x,y-0.45,1.42),(1.0,0.38,0.02),pm("slideG",(0.9,0.95,1.0),0.05,trans=0.8),0.0)
    sph((x,y-0.45,1.435),(0.08,0.08,0.008),pm("sample",(0.85,0.35,0.45),0.4),16)
    cyl((x,y-0.35,2.55),0.42,0.18,dk,seg=32)
    for k,c in enumerate(((0.8,0.1,0.1),(0.9,0.7,0.1),(0.15,0.35,0.85))):
        a=k*2.1+0.4; ox,oy=0.22*math.cos(a),0.22*math.sin(a)
        lathe_m("obj%d"%k,[(0,0.0),(0,0.06),(0.06,0.07),(0.40,0.09),(0.42,0.10),(0.6,0.10),(0.6,0.0)],st,loc=(x+ox,y-0.35+oy,1.9),seg=20)
        cyl((x+ox,y-0.35+oy,2.28),0.105,0.05,pm("ring%d"%k,c,0.4),seg=20)
    box("mshead",(x,y-0.15,3.55),(1.0,1.0,0.6),wm,0.18)
    for sx in (-0.2,0.2):
        tube("eyep%d"%int(sx*10),[(x+sx,y-0.4,3.75),(x+sx*1.2,y-0.9,4.35)],0.11,dk)
        lathe_m("cup%d"%int(sx*10),[(0,0.0),(0,0.12),(0.12,0.13),(0.12,0.0)],pm("rubber",(0.03,0.03,0.03),0.8),loc=(x+sx*1.2,y-0.95,4.38),rot=(math.radians(45),0,0),seg=20)
    for sx in (-1,1):
        cyl((x+sx*0.42,y+0.95,1.0),0.26,0.16,dk,rot=(0,math.pi/2,0),seg=32)
        cyl((x+sx*0.55,y+0.95,1.0),0.14,0.12,st,rot=(0,math.pi/2,0),seg=24)
# ---------------- mouse in the snow ----------------
def mouse(loc,fur=0.0,rz=0.0,breathe=0.0,seed=5):
    rng=np.random.default_rng(seed)
    root=bpy.data.objects.new("mouse",None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,0,rz)
    furc=(0.42,0.35,0.29); body=pm("mbody",furc,0.7,sss=0.2,bumps=(('noise',300,0.4,None),)); pink=pm("mpink",(0.92,0.58,0.58),0.45,sss=0.4)
    def p(o): o.parent=root; return o
    # body: one smooth mesh, the smooth union of five ellipsoids (body, haunch, neck, head, snout), found by marching rays
    E=[((0,0,0.40),(0.55,0.38*(1+0.02*breathe),0.36)),((-0.25,0,0.38),(0.42,0.37,0.35)),((0.40,0,0.46),(0.26,0.25,0.24)),
       ((0.64,0,0.52),(0.30,0.26,0.25)),((0.88,0,0.47),(0.17,0.12,0.10))]
    C=np.array([e_[0] for e_ in E]); Sz=np.array([e_[1] for e_ in E]); c0=np.array([0.25,0,0.45])
    nu_,nv_=96,48; th=np.linspace(0,2*np.pi,nu_,endpoint=False); ph=np.linspace(0.02,np.pi-0.02,nv_)
    TH,PH=np.meshgrid(th,ph,indexing='ij'); D=np.stack([np.sin(PH)*np.cos(TH),np.sin(PH)*np.sin(TH),np.cos(PH)],-1).reshape(-1,3)
    def G(P):
        q=np.linalg.norm((P[:,None,:]-C[None])/Sz[None],axis=2)-1.0; return -np.log(np.exp(-16*q).sum(1))/16
    lo=np.zeros(len(D)); hi=np.full(len(D),1.6)
    for _ in range(40):
        md=(lo+hi)/2; ins=G(c0+D*md[:,None])<0; lo=np.where(ins,md,lo); hi=np.where(ins,hi,md)
    V=(c0+D*lo[:,None]).reshape(nu_,nv_,3)
    verts=V.reshape(-1,3).tolist()+[list(c0+np.array([0,0,lo.reshape(nu_,nv_)[0,0]])),list(c0-np.array([0,0,lo.reshape(nu_,nv_)[0,-1]]))]
    idx=np.arange(nu_*nv_).reshape(nu_,nv_); faces=[]
    for i in range(nu_):
        for j in range(nv_-1): faces.append((idx[i,j],idx[(i+1)%nu_,j],idx[(i+1)%nu_,j+1],idx[i,j+1]))
    me_=bpy.data.meshes.new("mbodyM"); me_.from_pydata(verts,[],faces); me_.update()
    for pg in me_.polygons: pg.use_smooth=True
    bo=bpy.data.objects.new("mbodyM",me_); bpy.context.collection.objects.link(bo); me_.materials.append(body); p(bo)
    bo.modifiers.new("s","SUBSURF").levels=1
    p(sph((1.03,0,0.48),(0.035,0.035,0.03),pink,12))
    for s_ in (-1,1):
        p(sph((0.80,s_*0.19,0.60),(0.045,0.045,0.05),pm("eye",(0.01,0.01,0.01),0.05,coat=1.0),14))
        e=p(sph((0.58,s_*0.17,0.76),(0.035,0.16,0.16),body,24)); e.rotation_euler=(s_*0.35,0.15,0)
        e2=p(sph((0.565,s_*0.17,0.765),(0.02,0.125,0.125),pink,20)); e2.rotation_euler=(s_*0.35,0.15,0)
        for j in range(3): p(tube("wh%d%d"%(s_,j),[(0.98,s_*0.05,0.47),(1.08,s_*0.25,0.47+0.04*(j-1)),(1.18,s_*0.38,0.44+0.07*(j-1))],0.003,pm("whisk",(0.9,0.9,0.88),0.4)))
        for fx in (0.35,-0.3): p(sph((fx,s_*0.2,0.07),(0.09,0.05,0.05),pink,12))
    p(tube("tail",[(-0.62,0,0.30),(-1.0,0.1,0.12),(-1.4,0.35,0.05),(-1.7,0.3,0.1)],0.03,pink,taper=[1,0.8,0.5,0.2]))
    polys=[(Vector(pg.center),Vector(pg.normal),pg.area) for pg in me_.polygons]
    cu=bpy.data.curves.new("fur",'CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.0022; cu.bevel_resolution=1
    Lf=0.004+0.11*fur; cu.bevel_depth=0.0018+0.0016*fur
    ar=np.array([q[2] for q in polys]); ar=ar/ar.sum(); pick=rng.choice(len(polys),size=int(8000+10000*fur),p=ar)
    for k in pick:
        c_,n,_a=polys[k]
        if n.dot(c_-Vector((0.25,0,0.45)))<0: n=-n
        if c_.z<0.1 or c_.x>0.93: continue
        base=c_-n*0.004; d=(n*(0.35+0.55*fur)+Vector((-1.0,0,0.06))).normalized(); sp=cu.splines.new('POLY'); sp.points.add(2)
        Lk=Lf*rng.uniform(0.6,1.3)*(0.55 if c_.x>0.5 else 1.0)
        for m_ in range(3):
            q=base+d*Lk*m_/2-n*0.004*m_*m_*(1-0.7*fur)+Vector((0,0,0.01*fur*rng.uniform(-1,1)))*m_; sp.points[m_].co=(q.x,q.y,q.z,1); sp.points[m_].radius=1.0-0.45*m_
    fo=bpy.data.objects.new("fur",cu); bpy.context.collection.objects.link(fo); fo.parent=root
    fm=pm("furM",(0.42,0.34,0.27),0.6,sss=0.2); cu.materials.append(fm)
    return root
def snow_ground():
    nu=200; xs=np.linspace(-8,8,nu); X,Y=np.meshgrid(xs,xs,indexing='ij'); rng=np.random.default_rng(2)
    Z=0.08*np.sin(X*0.9)*np.cos(Y*0.7)+0.05*np.sin(X*2.3+Y*1.7)
    P=np.stack([X,Y,Z-0.02],-1).reshape(-1,3); idx=np.arange(nu*nu).reshape(nu,nu)
    q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new("snowG"); me.from_pydata(P.tolist(),[],q.tolist()); me.update()
    for pg in me.polygons: pg.use_smooth=True
    o=bpy.data.objects.new("snowG",me); bpy.context.collection.objects.link(o); me.materials.append(SNOW)
    for k in range(40): sph((rng.uniform(-6,6),rng.uniform(1,7),0.0),(rng.uniform(0.1,0.4),rng.uniform(0.1,0.4),rng.uniform(0.05,0.15)),SNOW,12)
# ---------------- scenes ----------------
if SCN in (1,10):     # forearm in the cold: bumps rise, hairs stand (10 = the same arm at the end, already full)
    cold_set()
    if SCN==1: gb=eo((U-0.15)/0.55); st=eo((U-0.25)/0.55)
    else: gb=1.0; st=1.0
    forearm(gb,st)
    snowflakes(60,((-3,2),(0.5,3),(1.3,3.2)),U,size=0.012)
    l=light('AREA',(-6,-1.0,3.2),1500,(1,0.93,0.86),size=3.0); aim(l,(0,0,1.0))     # key from the side and a little above: bumps cast soft shadows
    l=light('AREA',(0.5,0.0,7.0),700,(0.95,0.97,1.0),size=6); aim(l,(0,0,1))          # soft top light
    l=light('AREA',(4,-5,2.5),160,(0.75,0.85,1.0),size=4); aim(l,(0,0,1)); l=light('AREA',(1,5,3),380,(1,0.85,0.7),size=3); aim(l,(0,0,1))
    if SCN==1: cp=lerp((-1.8,-3.2,2.6),(-0.7,-1.7,1.75),eo(U)); camera(cp,(0.2,0.0,0.95),lens=45,fstop=5.0)
    else: cp=lerp((0.6,-1.4,1.6),(-1.6,-3.6,2.8),eo(U)); camera(cp,(0.0,0.0,0.95),lens=45,fstop=5.0)
elif SCN==2:   # the body's emergency button: a fist comes down, the beacon starts spinning
    press=eo((U-0.55)/0.12)*(1-eo((U-0.85)/0.15)*0.6); on=eo((U-0.6)/0.08)
    alarm_panel(press,spin=U*2.5,on=on)
    root,arm,me=hand("h",'right',(0,0,0),rot=(math.radians(90),math.radians(0),math.radians(90)),curl=FIST,thumb=(40,40,30))
    root.location=(0.1,-0.2+0.9*eo((U-0.35)/0.3)-0.2*press,2.5); arm_sleeve(arm,me,(0.06,0.08,0.14),k=1.04,L=1.3,back=0.05)
    l=light('AREA',(-5,-6,6),1500,(1,0.94,0.86),size=4); aim(l,(0,2,2.5)); l=light('AREA',(5,-4,2),400,(0.75,0.85,1.0),size=4); aim(l,(0,2,2.5))
    if U<0.5: cp=lerp((-3.0,-7.5,4.6),(-2.0,-6.5,4.0),eo(U/0.5)); camera(cp,(0,2.3,3.2),lens=32,fstop=6.0)
    else: cp=lerp((2.2,-4.2,4.6),(1.6,-3.6,4.2),eo((U-0.5)/0.5)); camera(cp,(0,2.3,3.6),lens=35,fstop=5.0)
elif SCN==3:   # a nerve carries the signal to every hair at once
    section_lights(); section_scene(contract=0.0,sig_u=U*1.05)
    cp=lerp((-0.9,-3.8,1.6),(0.3,-3.1,1.1),eo(U)); camera(cp,(0.2,0.4,-0.6),lens=35,fstop=8.0)
elif SCN==4:   # the tiny muscle under each hair contracts and pulls the hair upright
    k=eo((U-0.35)/0.4); section_lights(c=(0.4,0,-0.4)); section_scene(contract=k,bump=k)
    cp=lerp((-0.4,-3.2,1.3),(0.9,-2.6,0.8),eo(U)); camera(cp,(0.4,0.2,-0.45),lens=35,fstop=6.0)
elif SCN==5:   # surface macro: the skin round each hair is pulled into a bump
    cold_set(); gb=0.25+0.75*eo(U/0.6); forearm(gb,gb,x0=-1.5,x1=1.5,a0=1.0,a1=2.1,nu=600,nv=400,nh=150,seed=8)
    l=light('AREA',(-4,0.4,2.4),1000,(1,0.93,0.86),size=1.8); aim(l,(0,0.3,1.0)); l=light('AREA',(0.3,0.2,6),400,(0.95,0.97,1.0),size=4); aim(l,(0,0.3,1))
    l=light('AREA',(3,-3,2),120,(0.75,0.85,1.0),size=3); aim(l,(0,0,1))
    cp=lerp((-0.9,-0.9,1.45),(-0.45,-0.55,1.25),eo(U)); camera(cp,(0.25,0.15,0.95),lens=50,fstop=7.0)
elif SCN==6:   # researchers at Harvard: microscope, samples, notes
    lab_bench(); microscope(0.5,1.0); lights(0.85)
    for on_,c in (("labwall",(0.26,0.34,0.42)),("labtop",(0.20,0.22,0.25))):
        o_=bpy.data.objects.get(on_)
        if o_: o_.active_material=pm(on_+"M2",c,0.55,bumps=(('noise',60,0.1,None),))
    for k in range(3):   # wall shelf with reagent bottles
        box("shelf%d"%k,(-2+0.0,8.1,3.2+2.2*k),(16,0.9,0.12),pm("shelfM",(0.85,0.86,0.85),0.5),0.03)
        for j in range(9):
            c=[(0.55,0.25,0.08),(0.2,0.35,0.6),(0.85,0.85,0.8)][(j+k)%3]
            lathe_m("bot%d%d"%(k,j),[(0,0.0),(0,0.35),(0.9,0.35),(1.1,0.18),(1.3,0.18),(1.32,0.0)],pm("botM",c,0.15,trans=0.6,ior=1.45),loc=(-8.5+1.9*j,8.1,3.26+2.2*k),seg=24)
    pass
    l=light('AREA',(-6,-5,9),900,(1,0.95,0.9),size=5); aim(l,(0,1,1.5))
    cp=lerp((-3.2,-6.6,3.9),(-1.5,-4.6,3.0),eo(U)); camera(cp,(0.3,1.2,1.9),lens=30,fstop=6.0)
elif SCN==7:   # long cold: the same nerve wakes the sleeping cells at the base of each hair
    k=eo((U-0.45)/0.4); section_lights(c=(0,0,-0.7)); section_scene(contract=0.7,bump=0.6,sig_u=(U*1.6 if U<0.62 else None),cells=k)
    snowflakes(25,((-3.5,3.5),(-1.5,-0.5),(0.3,1.8)),U,size=0.03)
    if U<0.5: cp=lerp((-0.5,-3.8,1.6),(0.2,-3.2,1.2),eo(U/0.5)); camera(cp,(0.2,0.4,-0.7),lens=35,fstop=8.0)
    else: cp=lerp((-1.3,-2.5,-0.3),(-0.9,-2.0,-0.5),eo((U-0.5)/0.5)); camera(cp,(-1.4,0,-0.75),lens=40,fstop=5.0)
elif SCN==8:   # and they start growing new hairs
    section_lights(c=(0,0,-0.4)); section_scene(contract=0.7,bump=0.6,cells=1.0,newgrow=eo(U/0.9))
    cp=lerp((0.6,-3.4,1.5),(0.8,-2.8,1.1),eo(U)); camera(cp,(0.6,0.4,-0.35),lens=35,fstop=8.0)
elif SCN==9:   # mice kept in the cold grew a new coat in under two weeks
    nodome(); studio_world(cam=(0.40,0.47,0.56),refl=(0.55,0.60,0.68)); snow_ground()
    mouse((0,2.0,0.0),fur=eo((U-0.1)/0.7),rz=math.radians(-25),breathe=math.sin(U*20))
    snowflakes(90,((-4,4),(-1,5),(0.3,3.5)),U,size=0.03,speed=(0.3,0,-1.2))
    l=light('SUN',(0,0,10),2.2,(0.9,0.95,1.0)); l.rotation_euler=(math.radians(50),0,math.radians(-30)); l.data.angle=math.radians(8)
    l=light('AREA',(-3,-1,2),300,(1,0.85,0.7),size=3); aim(l,(0,2,0.4))
    a=math.radians(-118+28*eo(U)); r=5.4-0.6*eo(U); camera((r*math.cos(a),2.0+r*math.sin(a),1.5),(0.15,2.0,0.45),lens=45,fstop=4.0)
finish()
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.camera.data.clip_start=0.01
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':
    S.cycles.max_bounces=8; S.cycles.transmission_bounces=8; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
