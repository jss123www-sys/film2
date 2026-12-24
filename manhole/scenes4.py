# manhole round 4 (23.12.2026): Israeli street, worn covers with Hebrew text, real humans. SCN 21..32.
import os, sys
MD0=os.path.dirname(os.path.abspath(__file__))
_s=open(os.path.join(MD0,"scenes.py")).read()
exec(compile(_s[:_s.index("# ---------------------------------------------------------------- scenes\n")],"scenes_pre","exec"))
exec(compile(open(os.path.join(MD0,"kit.py")).read(),"kit","exec"))
S.view_settings.exposure=0.0
def street_cover(x,y,r=0.3,sq=False):
    if sq: grp(lambda:cover_sqw(r),(x,y,0.025)); box("frameQ",(x,y,0.012),(2*r*1.25,2*r*1.25,0.02),pm("frQ",(0.10,0.08,0.06),0.9),0.0)
    else:
        frame_sq(x,y,r); grp(lambda:cover_w(r),(x,y,0.040)); cyl((x,y,0.045),r*1.03,0.002,pm("gapM",(0.004,0.004,0.004),0.9),seg=64)
def round_stuff(x0,y0):
    C=pm("conc",(0.55,0.54,0.5),0.9,bumps=(('noise',250,0.5,None),))
    for (dx,dz) in ((0,0.45),(1.0,0.45),(0.5,1.3)):               # stacked concrete pipes
        o=tor((x0+dx,y0,dz),0.45,0.12,C,rot=(math.radians(90),0,0),seg=40,rs=10); cyl((x0+dx,y0,dz),0.55,0.6,C,rot=(math.radians(90),0,0),seg=40)
        cyl((x0+dx,y0-0.31,dz),0.34,0.02,pm("pipeIn",(0.01,0.01,0.01),0.9),rot=(math.radians(90),0,0),seg=40)
    TB=pm("tabM",(0.75,0.7,0.6),0.5); cyl((x0+3.2,y0+0.3,0.72),0.45,0.04,TB,seg=40); cyl((x0+3.2,y0+0.3,0.36),0.04,0.72,pm("tabL",(0.1,0.1,0.1),0.5),seg=8)
    for a_ in (0.6,2.7,4.4): cyl((x0+3.2+0.8*math.cos(a_),y0+0.3+0.8*math.sin(a_),0.23),0.18,0.04,pm("stool",(0.7,0.12,0.1),0.5),seg=24); cyl((x0+3.2+0.8*math.cos(a_),y0+0.3+0.8*math.sin(a_),0.11),0.03,0.22,pm("tabL",(0.1,0.1,0.1),0.5),seg=8)
    tor((x0-1.2,y0-0.2,0.35),0.28,0.1,pm("tireC",(0.012,0.012,0.013),0.85),rot=(math.radians(80),0,0),seg=32,rs=10)    # tire leaning
    for i in range(3): cyl((x0-2.0-i*0.5,y0+0.1,0.15),0.17,0.3,pm("pail%d"%i,[(0.8,0.7,0.1),(0.7,0.15,0.1),(0.1,0.3,0.6)][i],0.5),seg=24)

# ======================= round 13: narration-driven scenes (41..45), T = seconds inside the shot (DUR env) =======================
DUR=float(os.environ.get("DUR","2.0")); TT=U*DUR
def sstep(a,b,x): t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)
def lid_pose(R,loc,eul,mat_fn=None,sq=False,spin=0.0,parent_eul=(0,0,0)):
    """lid (round or square) with an outer pivot: parent_eul tilts it, spin turns it about its own axis"""
    e=grp((lambda:cover_sqw(R)) if sq else (lambda:cover_w(R)),(0,0,0)); e.rotation_euler=eul
    o=bpy.data.objects.new("pv",None); S.collection.objects.link(o); e.parent=o; o.location=loc; o.rotation_euler=parent_eul; return e,o
def stress_overlay(c,half,sq,A_c,A_k,sig=0.30,ring=0.0,z=0.002):
    """transparent emissive stress map on a plane over the lid: centre push (yellow-white), four corner glows (red), or an even ring"""
    bpy.ops.mesh.primitive_plane_add(size=2*half,location=(0,0,0)); pl=bpy.context.active_object; pl.name="stress"; pl.location=c
    m=bpy.data.materials.new("stressM"); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    N=lambda t,**k:(lambda q:(q,[setattr(q,a,b) for a,b in k.items()])[0])(nt.nodes.new(t))
    tc=N("ShaderNodeTexCoord"); sp=N("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"],sp.inputs[0])
    def mth(op,a,b=0.0,cl=False):
        q=N("ShaderNodeMath",operation=op,use_clamp=cl)
        for i,v in enumerate((a,b)):
            if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    px=mth("MULTIPLY",mth("SUBTRACT",sp.outputs[0],0.5),2.0); py=mth("MULTIPLY",mth("SUBTRACT",sp.outputs[1],0.5),2.0)
    def gauss(cx,cy,sg):
        dx=mth("SUBTRACT",px,cx); dy=mth("SUBTRACT",py,cy); d2=mth("ADD",mth("MULTIPLY",dx,dx),mth("MULTIPLY",dy,dy))
        return mth("EXPONENT",mth("MULTIPLY",d2,-1.0/(sg*sg)))
    gc=mth("MULTIPLY",gauss(0,0,0.34),A_c)
    corners=[(-0.86,-0.86),(0.86,-0.86),(-0.86,0.86),(0.86,0.86)]
    if sq:
        kk=None
        for (cx,cy),a in zip(corners,A_k):
            g=mth("MULTIPLY",gauss(cx,cy,sig),a); kk=g if kk is None else mth("ADD",kk,g)
    else:
        r=mth("SQRT",mth("ADD",mth("MULTIPLY",px,px),mth("MULTIPLY",py,py)))
        band=mth("MULTIPLY",mth("EXPONENT",mth("MULTIPLY",mth("MULTIPLY",mth("SUBTRACT",r,0.92),mth("SUBTRACT",r,0.92)),-1.0/(0.075*0.075))),mth("SUBTRACT",1.0,mth("MINIMUM",mth("MAXIMUM",mth("MULTIPLY",mth("SUBTRACT",r,0.97),25.0),0.0),1.0)))
        fill=mth("MULTIPLY",mth("MINIMUM",mth("MAXIMUM",mth("MULTIPLY",mth("SUBTRACT",ring,r),7.0),0.0),1.0),mth("SUBTRACT",1.0,mth("MINIMUM",mth("MAXIMUM",mth("MULTIPLY",mth("SUBTRACT",r,0.97),25.0),0.0),1.0)))
        kk=mth("ADD",mth("MULTIPLY",band,A_k[0]),mth("MULTIPLY",fill,0.16))
    kk=mth("MINIMUM",kk,1.0); gc=mth("MINIMUM",gc,1.0)
    ek=N("ShaderNodeEmission"); ec=N("ShaderNodeEmission"); tr=N("ShaderNodeBsdfTransparent")
    ek.inputs["Color"].default_value=(1.0,0.04,0.02,1) if sq else (0.15,0.75,1.0,1); ek.inputs["Strength"].default_value=9.0 if sq else 6.0
    ec.inputs["Color"].default_value=(1.0,0.85,0.25,1); ec.inputs["Strength"].default_value=9.0
    m1=N("ShaderNodeMixShader"); nt.links.new(kk,m1.inputs[0]); nt.links.new(tr.outputs[0],m1.inputs[1]); nt.links.new(ek.outputs[0],m1.inputs[2])
    m2=N("ShaderNodeMixShader"); nt.links.new(gc,m2.inputs[0]); nt.links.new(m1.outputs[0],m2.inputs[1]); nt.links.new(ec.outputs[0],m2.inputs[2])
    o=N("ShaderNodeOutputMaterial"); nt.links.new(m2.outputs[0],o.inputs[0]); pl.data.materials.append(m); pl.visible_shadow=False; return pl
def press_pad(c,depth):
    """a dark rubber push-pad coming down on the lid with a short stem"""
    cyl((c[0],c[1],c[2]+0.28+depth),0.07,0.045,pm("padM",(0.03,0.03,0.035),0.8),seg=32); cyl((c[0],c[1],c[2]+0.62+depth),0.022,0.6,MET("padS",(0.5,0.5,0.55),0.3),seg=16)
def bounce(t,t0,amp=0.03,k=14.0,w=26.0):
    """damped bounce after an impact at t0"""
    return 0.0 if t<t0 else amp*math.exp(-k*(t-t0))*abs(math.sin(w*(t-t0)))

if SCN==21:                                    # hook: a street corner full of round things
    nodesk(); worldW(); street_bg(0.0); lite4()
    if not os.environ.get('S2'): round_stuff(-1.7,-5.0)
    street_cover(0.5,-7.3,0.31)
    camera(lerp((-1.0,-9.8,1.1),(0.4,-9.0,1.4),eo(U)),(0.3,-1.0,0.8),26,10.0)
elif SCN==22:                                  # hero: the worn cover in low sun
    nodesk(); worldW(); street_bg(0.0); lite4()
    street_cover(1.0,-2.0,0.31)
    camera(lerp((-0.2,-2.0,0.45),(0.35,-2.0,0.62),eo(U)),(1.0,-2.0,0.03),34,5.6)
# ---- humans
sys.path.insert(0,os.path.join(MD0,"..","humans")); sys.path.insert(0,os.path.join(MD0,"..","common"))
def human(ch,loc,yaw,clip,src0,src1,tag,scale=1.0,hivis=False,inplace=True):
    import hload,hmotion
    rig=hload.load_character(ch,lib=os.environ.get("HLIB","/home/user/film2-out"),location=loc,yaw=0.0,scale=scale,suffix=tag)
    end=hmotion.apply_bvh(rig,os.path.join(MD0,"..","humans","mocap",clip+".bvh"),frame_start=1,src_start=src0,src_end=src1,in_place=inplace,yaw=yaw)
    if hivis:
        for o in bpy.data.objects:
            if o.type=='MESH' and o.name.startswith(tag) and "suit" in o.name:
                for ms in o.material_slots:
                    m=ms.material; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
                    for l in list(b.inputs["Base Color"].links): nt.links.remove(l)
                    b.inputs["Base Color"].default_value=(1.0,0.38,0.02,1); b.inputs["Roughness"].default_value=0.7
                    wv=nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=900; wv.inputs["Distortion"].default_value=3.0
                    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=60; nz.inputs["Detail"].default_value=8
                    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.inputs[6].default_value=(1.0,0.30,0.01,1); mx.inputs[7].default_value=(1.0,0.45,0.03,1); nt.links.new(nz.outputs["Fac"],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
                    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.6; bp.inputs["Distance"].default_value=0.002; nt.links.new(wv.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return rig,end
def attach(rig,obj,bone,frame=1):
    sc=bpy.context.scene; con=obj.constraints.new('CHILD_OF'); con.target=rig; con.subtarget=bone
    sc.frame_set(frame); con.inverse_matrix=(rig.matrix_world@rig.pose.bones[bone].matrix).inverted(); return con
def vest(rig):
    R=pm("reflM",(0.85,0.85,0.8),0.25,spec=1.0)
    for dz in (0.0,0.14):
        t=tor((0,0,0),0.16,0.012,R,seg=24,rs=6); pb=rig.pose.bones["spine_02"]; p=rig.matrix_world@pb.head
        t.location=(p.x,p.y,p.z+dz); t.scale=(1.0,0.75,1.0); bpy.context.view_layer.update(); attach(rig,t,"spine_02",1)
    for sx in (-0.07,0.07):
        b=box("vstripe",(0,0,0),(0.025,0.02,0.34),R,0.0); pb=rig.pose.bones["spine_02"]; p=rig.matrix_world@pb.head; b.location=(p.x+sx,p.y-0.13,p.z+0.06); bpy.context.view_layer.update(); attach(rig,b,"spine_02",1)
def hardhat(rig):
    """safety helmet: dome sitting low on the skull + brim ring + front peak + ridge"""
    Y=pm("hatY",(1.0,0.78,0.05),0.35,spec=0.8)
    pb=rig.pose.bones["head"]; sc=bpy.context.scene; sc.frame_set(1)
    top=rig.matrix_world@pb.tail; z0=top.z-0.035
    parts=[sph((0,0,0),(0.108,0.118,0.085),Y,24),cyl((0,0,0),0.128,0.012,Y,seg=32),box("peak",(0,0,0),(0.12,0.06,0.012),Y,0.003),box("ridge",(0,0,0),(0.02,0.16,0.012),Y,0.003)]
    offs=[(0,0,0.005),(0,0,-0.045),(0,-0.115,-0.04),(0,0,0.078)]
    for p,o in zip(parts,offs): p.location=(top.x+o[0],top.y+o[1],z0+o[2])
    bpy.context.view_layer.update()
    for p in parts: attach(rig,p,"head",1)
    return parts[0]
def hand(rig,side="r"):
    return rig.matrix_world@rig.pose.bones["hand_"+side].tail
def hole_at(x,y,r=0.31):
    frame_sq(x,y,r)
    cyl((x,y,0.046),r*1.04,0.004,pm("gapM",(0.004,0.004,0.004),0.9),seg=64)
    tor((x,y,0.048),r*1.0,0.014,pm("ledgeR",(0.08,0.05,0.035),0.9),seg=64,rs=8)
def hook(P,E):
    d=Vector(E)-Vector(P); L=d.length; mid=(Vector(P)+Vector(E))/2
    o=cyl(tuple(mid),0.012,L,pm("hookM",(0.25,0.25,0.27),0.4),seg=8)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    cyl(tuple(Vector(P)),0.018,0.16,pm("hookH",(0.02,0.02,0.02),0.7),rot=(0,math.radians(90),0),seg=8)
def walker(x,y,yaw,name="woman"):
    rg,en=human(name,(x,y,0.0),yaw,"16_15",60,460,"pd"); return rg
def worker_shot(clip,src0,src1,yaw,wloc,tilt,spin,lift_dz,hole_off,cam,tgt):
    rig,end=human("man",wloc,yaw,clip,src0,src1,"wk",hivis=True); hardhat(rig)
    FR=1+int(U*(min(end,150)-1)); S.frame_set(FR); bpy.context.view_layer.update()
    P=hand(rig,"r"); fy=math.radians(yaw); f=Vector((math.sin(fy),-math.cos(fy),0))
    C=Vector((P.x,P.y,0))+f*0.62; C.z=max(0.10,P.z-lift_dz-0.15)
    hole_at(C.x+hole_off[0],C.y+hole_off[1])
    e=grp(lambda:cover_w(0.31),tuple(C)); e.rotation_euler=(math.radians(tilt)*(-f.y),math.radians(tilt)*f.x,math.radians(spin))
    P2=rig.matrix_world@rig.pose.bones["hand_l"].tail
    d=(C-f*0.30+Vector((0,0,0.06)))-P; d.normalize(); Pa=Vector(P)-d*0.55
    hook(tuple(Pa),tuple(C-f*0.30+Vector((0,0,0.06))))
    walker(-3.0+3.0*U,4.2,90); camera(cam,tgt,32,3.4); return rig
if SCN==23:                                    # worker lifts the round cover with a hook
    nodesk(); worldW(); street_bg(0.0); lite4()
    worker_shot("80_08",190,190+480,70,(0.2,-2.2,0.0),22,35,0.12,(0,0),(0.4,-5.2,1.35),(0.8,-2.1,0.55))
elif SCN==24:                                  # he turns it and sets it back at an angle
    nodesk(); worldW(); street_bg(0.0); lite4()
    worker_shot("69_72",60,60+480,110,(0.5,-1.9,0.0),35,80,0.10,(0,0),(1.9,-5.0,1.0),(1.1,-1.9,0.75))
elif SCN==25:                                  # cutaway: the square cover tilts and falls into the shaft; the street stays visible above
    nodesk(); wenv((0.32,0.52,0.92),(1.0,0.80,0.58),(0.3,0.28,0.26),1.0)
    R=3.1; cutblock(False,R,sq=True)
    box("capFar",(0,21,-0.4),(240,6,0.8),pm("capF",(0.20,0.19,0.18),0.9),0.0)
    def _bg():
        box("curbK",(0,1.9,0.07),(80,0.22,0.16),pm("curbM",(0.62,0.60,0.56),0.85),0.01); box("walkK",(0,4.2,0.05),(80,4.6,0.1),tilemat(),0.0)
        facade(-3,6.8,22,5,seed=3); tree_f(-4.5,3.6,5.5,2); pcar(-2.5,0.5,0.0,(0.12,0.2,0.4)); pcar(6,0.5,0.0,(0.72,0.72,0.74)); pole_sign(3.0,3.2)
    e=grp(_bg,(0,4,0)); e.scale=(6,6,6); e.location=(0,4,-0.0)
    a=3.05; k=eo(min(1,max(0,(U-0.25)/0.55))); s_=min(1,U/0.25)
    tilt=lerp((0,),(1.25,),eo(s_))[0]; zc=lerp((6.0,),(-9.0,),k)[0]; rot=lerp((0,),(2.2,),k)[0]
    e2=grp(lambda:cover_sqw(a),(0,0,0)); e2.rotation_euler=(tilt,rot*0.3,0.78+0.4*k); e2.location=(0,0.5*k,zc)
    l=light('SUN',(0,0,10),4.0,(1.0,0.75,0.5)); l.rotation_euler=(math.radians(70),0,math.radians(-40))
    l=light('AREA',(0,-9,9),9000,(1.0,0.9,0.75),size=8.0); aim(l,(0,1,-2)); l=light('AREA',(0,-16,8),6000,(1.0,0.95,0.9),size=10.0); aim(l,(0,0,-1))
    camera(lerp((0,-23,1.2),(2,-21,0.6),eo(U)),(0,1,-2.2),34,9.0)
elif SCN==40:                                  # debug: top view of the lid text
    nodesk(); worldW(); lite4(); box("g",(0,0,-0.05),(5,5,0.1),pm("gg",(0.2,0.2,0.2),0.9),0.0)
    grp(lambda:cover_w(0.31),(0,0,0.0)); camera((0,0,1.4),(0,0,0),50,8.0)
elif SCN in (33,34):                           # top-down: the lid dropped on the hole at any angle (33) / the square lid on its diagonal (34)
    nodesk(); worldW(); road(40,-10,10); lite4(); R=0.31
    if SCN==33:
        hole_at(0,0,R); ang=lerp((0,),(2.6,),eo(U))[0]; e=grp(lambda:cover_w(R*1.0),(0,0,0.045+0.12*(1-eo(min(1,U*3))))); e.rotation_euler=(0,0,ang)
        camera((0.0,-0.35,1.7),(0,0.0,0),34,8.0)
    else:
        box("hq",(0,0,0.012),(2*R*1.25,2*R*1.25,0.02),pm("frQ",(0.10,0.08,0.06),0.9),0.0); box("hq2",(0,0,0.016),(2*R*0.98,2*R*0.98,0.03),pm("gapM",(0.004,0.004,0.004),0.9),0.0)
        k=eo(U); e=grp(lambda:cover_sqw(R),(0,0,0.03+0.0)); e.rotation_euler=(math.radians(10)*k,math.radians(6)*k,math.radians(45)*(0.2+0.8*k)); e.location=(0,0,0.06-0.05*k)
        camera((0.0,-0.5,1.6),(0,0.0,0),34,8.0)
elif SCN==37:                                  # wide: the worker walks to the open hole, truck parked behind
    nodesk(); worldW(); street_bg(0.0); lite4(); street_cover(2.6,-1.3,0.31)
    rig,end=human("man",(lerp((-2.8,),(0.6,),eo(U))[0],-3.0,0.0),90,"16_15",60,460,"wk",hivis=True); hardhat(rig)
    FR=1+int(U*120); S.frame_set(FR)
    camera((-1.5,-8.5,1.5),(0.8,-1.3,0.8),30,8.0)
elif SCN==26:                                  # triangle cover must be turned to match its triangular hole, on a real street
    nodesk(); worldW(); road(40,-10,10); lite4()
    Rc=0.34
    tri_prism(Rc*1.28,0.008,pm("frameT",(0.10,0.08,0.06),0.9),loc=(0,0,0.004)); tri_prism(Rc*1.02,0.01,pm("holeT",(0.002,0.002,0.002),0.9),loc=(0,0,0.006))
    t=eo(min(1,U/0.5)); d=eo(min(1,max(0,(U-0.55)/0.4))); ang=lerp((math.radians(38),),(0,),t)[0]
    def _ct():
        th=0.034; M=ironW(); tri_prism(Rc*0.97,th,M); tri_prism(Rc*0.78,th*0.4,M,loc=(0,0,th*0.6)); etext("ביוב",(0,-0.02,th*0.9),0.10,0.004,M,rot=(0,0,0))
    e=grp(_ct,(0,0,lerp((0.13,),(0.02,),d)[0]+0.014)); e.rotation_euler=(0,0,ang)
    camera((0,-0.22,1.55),(0,0.03,0),34,8.0)
elif SCN in (27,28,35,36):                           # a truck wheel presses on the cover (square, then round); the glow marks where the load goes
    nodesk(); worldW(); street_bg(0.0,with_cars=False); lite4()
    R=0.30; cx,cy=1.0,-2.3; k=eo(min(1,U*1.3)); zw=lerp((1.05,),(0.50,),k)[0]
    street_cover(cx,cy,R,sq=(SCN in (27,35)))
    T=pm("tireT",(0.015,0.015,0.016),0.9,bumps=(('noise',400,0.5,None),))
    tor((cx,cy,zw),0.45,0.17,T,rot=(0,math.radians(90),0),seg=64,rs=16); tor((cx,cy,zw),0.31,0.05,T,rot=(0,math.radians(90),0),seg=48,rs=8)
    h=cyl((cx,cy,zw),0.30,0.30,MET("wheelHub",(0.22,0.23,0.25),0.5),rot=(0,math.radians(90),0),seg=48)
    for q in h.data.polygons: q.use_smooth=False
    for i in range(10):
        a_=2*math.pi*i/10; cyl((cx+0.17,cy+0.2*math.cos(a_),zw+0.2*math.sin(a_)),0.022,0.03,MET("lug",(0.5,0.5,0.52),0.3),rot=(0,math.radians(90),0),seg=8)
    box("arch",(cx,cy,zw+0.75),(0.5,1.5,0.7),pm("truckB",(0.85,0.84,0.8),0.5),0.05)
    box("tbody",(cx,cy-0.1,zw+1.9),(0.55,3.5,1.9),pm("truckB",(0.85,0.84,0.8),0.5),0.05)
    es=5.0*k; sz=lerp((0.12,),(0.36,),k)[0]
    camera((cx+2.0,cy-1.3,0.8),(cx,cy,0.28),32,5.6) if SCN<35 else camera((cx-0.9,cy-2.1,0.22),(cx,cy,0.15),30,2.5)
    if SCN in (27,35):
        for sx in (-1,1):
            for sy in (-1,1): sprite("hot",(cx+sx*R,cy+sy*R,0.06),sz,"blob.png",es,rot=(0,0,0))
    else: sprite("ringh",(cx,cy,0.06),2*R*1.06,"ring.png",es*0.45,rot=(0,0,0))
elif SCN in (30,38):                                  # shekel coins at a vending machine slot: the round one enters, the square one jams
    nodesk(); wenv((0.55,0.6,0.7),(1.0,0.82,0.62),(0.25,0.22,0.2),1.0)
    box("wall",(0,2.0,1.0),(12,0.2,6),pm("wallV",(0.78,0.72,0.6),0.9,bumps=(('noise',80,0.3,None),('noise',500,0.4,None))),0.0)
    box("floorV",(0,-0.5,-0.05),(12,6,0.1),tilemat("tilesV",(0.50,0.48,0.44),(0.42,0.41,0.38),1,0.5),0.0)
    RED=pm("vendR",(0.5,0.03,0.04),0.3,spec=0.8,bumps=(('noise',600,0.1,None),)); DK=pm("vendD",(0.03,0.03,0.035),0.5); GL=pm("vglassM",(0.02,0.03,0.04),0.1,spec=1.0)
    box("vend",(0.1,0.45,1.0),(1.5,0.8,2.0),RED,0.03)
    [box("vbz",(-0.12+dx,0.05,1.2+dz),(sx,0.04,sz),DK,0.01) for dx,dz,sx,sz in ((0,0.73,0.92,0.04),(0,-0.73,0.92,0.04),(0.46,0,0.04,1.46),(-0.46,0,0.04,1.46))]; box("vback",(-0.12,0.042,1.2),(0.9,0.02,1.4),pm("vbk",(0.08,0.08,0.09),0.6),0.0); pass
    rr=random.Random(9); cols=[(0.8,0.1,0.1),(0.1,0.35,0.7),(0.9,0.75,0.1),(0.1,0.5,0.2),(0.85,0.85,0.85),(0.9,0.4,0.05)]
    for row in range(6):
        zz=0.68+row*0.21; box("shelf",(-0.12,0.0,zz-0.1),(0.84,0.08,0.012),MET("shelfM",(0.6,0.6,0.62),0.4),0.0)
        for cx in range(8):
            c=rr.choice(cols); box("prod",(-0.5+cx*0.105,0.0,zz),(0.08,0.07,0.15),pm("prod%d"%int(c[0]*100+c[1]*10),c,0.35),0.01)
    PL=MET("plateS",(0.55,0.56,0.58),0.35)
    box("vplate",(0.58,0.03,1.15),(0.26,0.04,0.95),PL,0.01)
    box("lcd",(0.58,0.0,1.52),(0.2,0.02,0.07),emat("lcdE",(0.2,0.9,0.3),1.5),0.0)
    for r_ in range(4):
        for c_ in range(3):
            box("key",(0.51+c_*0.07,0.0,1.38-r_*0.07),(0.05,0.015,0.05),pm("keyM",(0.46,0.43,0.36),0.55,spec=0.4,bumps=(('noise',900,0.35,None),('noise',60,0.25,None))),0.008)
            etext("123456789*0#"[r_*3+c_],(0.51+c_*0.07,-0.0079,1.38-r_*0.07),0.028,0.0002,pm("keyT",(0.02,0.02,0.025),0.8),rot=(math.radians(90),0,0))
            box("keyRim",(0.51+c_*0.07,0.004,1.38-r_*0.07),(0.058,0.012,0.058),pm("keyRimM",(0.05,0.05,0.06),0.6),0.004)
    box("slotP",(0.58,0.0,1.03),(0.1,0.02,0.16),DK,0.01); box("slot",(0.58,-0.002,1.03),(0.006,0.02,0.1),pm("slotM",(0.002,0.002,0.002),0.9),0.0)
    box("retp",(0.58,0.0,0.82),(0.1,0.02,0.06),DK,0.01); box("flap",(-0.12,0.05,0.28),(0.5,0.03,0.2),DK,0.02)
    box("stripe",(0.1,0.0,1.93),(1.4,0.02,0.1),pm("vendS",(0.95,0.85,0.2),0.5),0.0)
    SIL=MET("shekS",(0.62,0.63,0.66),0.28); GLD=MET("shekG",(0.82,0.60,0.18),0.3)
    def shekel(loc,rot,r=0.0115,sq=False):
        e=grp(lambda:(
            (box("sqc",(0,0,0),(r*2,r*2,0.0018),GLD,0.0006) if sq else (cyl((0,0,0),r,0.002,GLD,seg=48),cyl((0,0,0.0001),r*0.70,0.0023,SIL,seg=40),tor((0,0,0.001),r*0.97,0.0006,GLD,seg=48,rs=6),tor((0,0,0.0012),r*0.71,0.0003,GLD,seg=40,rs=6))),
            etext("₪",(0,0.0,0.0015),r*0.95,0.0004,GLD)),loc); e.rotation_euler=rot; return e
    d=eo(U); shekel((0.58,-0.012,1.15-0.10*d),(math.radians(90),0,0),r=0.024)
    shekel((0.58,-0.012,0.935),(math.radians(90),0,math.radians(34)),sq=True,r=0.024)
    l=light('AREA',(-1.5,-2.5,2.6),900,(1.0,0.85,0.65),size=2.0); aim(l,(0.38,0,1.2)); l2=light('SUN',(0,0,5),1.6,(1.0,0.8,0.55)); l2.rotation_euler=(math.radians(60),0,math.radians(-30))
    if SCN==30: camera(lerp((0.3,-1.4,1.35),(0.55,-0.75,1.2),eo(U)),(0.58,0.0,1.2),40,2.8)
    else:
        rig,end=human('man',(0.75,-0.7,0.0),-8,'82_08',30,330,'vm'); S.frame_set(1+int(U*100)); camera((0.05,-3.2,1.5),(0.3,0.0,1.1),34,3.2)
elif SCN in (31,39):                                  # two carts: square wheels bump, round wheels glide, pushed along the sidewalk
    nodesk(); worldW(); street_bg(0.0,with_cars=False); lite4()
    sw=2.6+0.11; z0=0.1
    def cart(x,y,sq,dist,rr=0.17):
        th=dist/rr; ph=((th+math.pi/4)%(math.pi/2))-math.pi/4
        bob=(rr*(math.cos(ph)+abs(math.sin(ph)))-rr)*1.0 if sq else 0.0
        z=z0+rr+bob+0.02
        grp(lambda:(box("bed",(0,0,0.28),(0.95,0.52,0.05),MET("cartM",(0.55,0.56,0.58),0.4),0.0),
            *[box("sideR",(0,sy*0.26,0.40),(0.95,0.02,0.25),MET("cartM",(0.55,0.56,0.58),0.4),0.0) for sy in (-1,1)],
            box("hnd",(-0.55,0,0.62),(0.03,0.52,0.03),pm("hndM",(0.05,0.05,0.05),0.6),0.0),
            *[box("hp",(-0.5,sy*0.25,0.5),(0.03,0.03,0.25),pm("hndM",(0.05,0.05,0.05),0.6),0.0) for sy in (-1,1)],
            box("cargo",(0.1,0,0.5),(0.5,0.4,0.3),pm("cargoB",(0.55,0.38,0.2),0.8,bumps=(('noise',200,0.3,None),)),0.02))
            ,(x,y,z-0.28+0.0))
        for wx in (-0.35,0.35):
            for sy in (-0.27,0.27):
                if sq:
                    w=box("wsq",(x+wx,y+sy,z0+rr+bob*0+0.0-(0 if False else 0)),(2*rr,0.05,2*rr),pm("wheelQ",(0.03,0.03,0.03),0.7),0.01,rot=(0,th,0))
                else:
                    w=cyl((x+wx,y+sy,z0+rr),rr,0.05,pm("wheelC",(0.03,0.03,0.03),0.7),rot=(math.radians(90),0,0),seg=32); cyl((x+wx,y+sy+(0.03 if sy>0 else -0.03),z0+rr),rr*0.5,0.03,pm("hubC",(0.5,0.5,0.52),0.4),rot=(math.radians(90),0,0),seg=16)
                w.location.z=z0+(rr*(math.cos(ph)+abs(math.sin(ph))) if sq else rr)
    FR=1+int(U*120); S.frame_set(FR)
    for (yy,sq,ch,tag,yaw) in ((sw+1.0,True,"man","pq",90),(sw+2.4,False,"woman","pr",90)):
        dist=U*3.0; x=-1.9+dist+(0 if sq else 2.2)
        cart(x,yy,sq,dist)
        rig,end=human(ch,(x-0.95,yy,0.0),yaw,"16_15",60,460,tag,scale=1.0)
        rig.location=(x-0.95,yy,z0)
    camera((0.3,sw-4.2,1.15),(0.0,sw+1.8,0.75),26,6.0) if SCN==31 else camera((-1.9+U*3.0-0.2,sw-1.9,0.35),(-1.9+U*3.0,sw+1.0,0.28),30,2.5)
elif SCN==29:                                  # pipes and a pressure tank in a street works yard
    nodesk(); worldW(); street_bg(0.0,with_cars=False); lite4()
    TKM=MET("tankW",(0.70,0.71,0.72),0.32); PP=MET("pipeS",(0.50,0.51,0.54),0.34)
    cyl((-1.5,6.5,1.45),1.4,6.0,TKM,rot=(0,math.radians(90),0),seg=64)
    for sx in (-1,1): sph((-1.5+sx*3.0,6.5,1.45),(0.7,1.4,1.4),TKM,48)
    for sx in (-3.0,0.0): box("saddle",(sx,6.5,0.3),(0.5,2.2,0.6),STEEL("sadl"),0.05)
    cyl((0.6,-1.0,0.65),0.65,3.4,PP,rot=(math.radians(90),0,0),seg=64); cyl((0.6,-2.72,0.65),0.52,0.04,pm("pipeIn",(0.003,0.003,0.003),0.9),rot=(math.radians(90),0,0),seg=64)
    tor((0.6,-2.7,0.65),0.585,0.07,PP,rot=(math.radians(90),0,0))
    es=3.0*eo(min(1,U*1.6)); sprite("ringp",(0.6,-2.82,0.65),1.45,"ring.png",es,rot=(math.radians(90),0,0))
    camera(lerp((-0.3,-6.4,1.1),(0.5,-6.0,1.0),eo(U)),(0.6,0.5,0.8),30,6.0)
elif SCN==32:                                  # end: the same street corner, pulling back
    nodesk(); worldW(); street_bg(0.0); lite4(); street_cover(1.0,-2.3,0.31)
    camera(lerp((0.9,-4.6,1.0),(1.4,-8.4,2.4),eo(U)),(1.0,1.5,1.0),28,8.0)
elif SCN==41:                                  # hook: a lid rolls on its edge across the frame, wobbles, tips and rings down flat ON the open hole
    nodesk(); worldW(); street_bg(0.0); lite4(); HX=1.0; hole_at(HX,-7.3,0.30)
    Rl=0.31; t=TT; roll_end=1.0; x0,x1=HX-0.66,HX-0.12
    p=sstep(0,roll_end,t); xx=x0+(x1-x0)*(1-(1-p)**1.7) if t<roll_end else x1+0.12*sstep(roll_end,1.4,t)
    spin=-(xx-x0)/Rl; yaw=0.0; th=math.radians(90)
    if t>=roll_end:
        f=sstep(roll_end,1.4,t); th=math.radians(90)*(1-f**1.5); yaw=1.5*f*(1-f*0.6)
    wob=math.radians(2.5)*math.sin(2*math.pi*7*t)*min(1.0,t/roll_end)*(1 if t<roll_end else 0.5)
    zc=Rl*math.sin(th)+0.05+bounce(t,1.4,0.04)
    e=grp(lambda:cover_w(Rl),(0,0,0)); e.rotation_euler=(0,0,spin)
    o=bpy.data.objects.new("pv",None); S.collection.objects.link(o); e.parent=o; o.location=(xx,-7.3,zc); o.rotation_euler=(th+wob,0,yaw)
    camx=lerp((HX-0.2,),(HX,),sstep(0,1.5,t))[0]
    camera((camx+0.2,-9.5,0.5+0.05*sstep(roll_end,1.5,t)),(camx,-7.3,0.34),28,3.0)
elif SCN==42:                                  # "one: it can't fall through" - standing on its edge at the rim it tips in, jams on both sides of the rim, then lies flat
    nodesk(); worldW(); street_bg(0.0); lite4(); hole_at(1.0,-7.3,0.30); Rl=0.325; t=TT; HX=1.0
    # phase 1 (0-0.55): upright on the road at the rim; 2 (0.55-1.1): leans in and slides down edge-on; 3: jams; 4 (1.65-2.35): tips over flat on the opening
    zs=0.125; lean=math.radians(18)*sstep(0.55,0.95,t)*(1-sstep(1.0,1.15,t))
    px=HX-0.40*(1-sstep(0.55,1.0,t)); zz=Rl-(Rl-zs)*sstep(0.7,1.05,t)
    if t>=1.05: zz=zs+bounce(t,1.05,0.035,10.0,24.0); px=HX
    ang=0.0; cx,cz=px,zz
    if t>=1.65:
        f=sstep(1.65,2.35,t); ang=math.radians(90)*f; cx=HX+(-0.0)*f; cz=zz*(1-f)+0.05*f+bounce(t,2.35,0.03,12.0,26.0)
    jit=math.radians(3.0)*math.sin(34*t)*math.exp(-6*max(0,t-1.05)) if 1.05<t<1.65 else 0.0
    e=grp(lambda:cover_w(Rl),(0,0,0)); o=bpy.data.objects.new("pv",None); S.collection.objects.link(o); e.parent=o; o.location=(cx,-7.3,cz)
    o.rotation_euler=(jit,-(lean) if ang==0 else 0,0); e.rotation_euler=(0,math.radians(90)-ang,0)
    camera(lerp((HX+0.9,-9.4,0.55),(HX+0.55,-8.9,1.0),sstep(0,2.7,t)),(HX,-7.3,0.2),34,2.6)
elif SCN==43:                                  # "two: it sits perfectly, however you put it" - gloved hands on a T-handle lift it by the hook, turn it, drop it three times
    nodesk(); worldW(); road(40,-10,10); lite4(); hole_at(0,0,0.30); Rl=0.325; t=TT
    drops=[(0.55,25,0.18,-0.12),(1.75,110,-0.20,0.15),(2.95,205,0.06,-0.22)]
    z=0.62; yaw=0.0; ox=oy=0.0
    for i,(td,yd,dx,dy) in enumerate(drops):
        tl0=td-0.7 if i==0 else td-1.0
        if t<td+0.7:
            u=sstep(tl0,td,t)
            z=0.045+(0.60)*(1-u**2.2) if t<td else 0.045+bounce(t,td,0.04)
            yaw=math.radians(yd)*sstep(tl0,td,t)+ (0 if i==0 else math.radians(drops[i-1][1])*(1-sstep(tl0,td,t)))
            ox=dx*(1-u**1.4); oy=dy*(1-u**1.4); break
    e=grp(lambda:cover_w(Rl),(0,0,0)); e.rotation_euler=(0,0,yaw); o=bpy.data.objects.new("pv",None); S.collection.objects.link(o); e.parent=o; o.location=(ox,oy,z)
    if z>0.07:   # hook in the lid slot, straight steel rod up to a T-handle, two gloved hands (the arms come in from the top of the frame)
        slot=Vector((ox+0.0,oy+0.20,z+0.03)); top=slot+Vector((0.0,-0.30,0.62)); d=top-slot
        rod=cyl(tuple((slot+top)/2),0.016,d.length,MET("hookRod",(0.55,0.56,0.6),0.25),seg=12); rod.rotation_mode='QUATERNION'; rod.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
        cyl(tuple(slot+Vector((0,0,0.0))),0.03,0.02,MET("hookTip",(0.5,0.5,0.55),0.3),seg=12)
        cyl(tuple(top),0.018,0.34,pm("tHandle",(0.02,0.02,0.02),0.7),rot=(0,math.radians(90),0),seg=12)
        GL=pm("glove",(0.16,0.16,0.17),0.85,bumps=(('noise',500,0.5,None),)); SL=pm("sleeve",(1.0,0.38,0.02),0.7)
        for sx in (-1,1):
            g=top+Vector((sx*0.10,0,0)); sph(tuple(g),(0.06,0.05,0.05),GL,16)
            for fk in range(4): sph(tuple(g+Vector((sx*(-0.015+fk*0.012),-0.03,-0.018))),(0.014,0.02,0.014),GL,8)
            cyl(tuple(g+Vector((sx*0.02,0.20,0.115))),0.035,0.40,SL,rot=(math.radians(-60),0,0),seg=16)
    camera(lerp((0.0,-1.25,1.5),(0.25,-1.15,1.3),sstep(0,DUR,t)),(0.0,-0.05,0.18),38,1.8)
elif SCN in (44,45):                           # pressure: a pad pushes the middle; square -> each corner lights on its own "כאן"; circle -> thin even ring on the rim
    nodesk(); worldW(); road(40,-10,10); lite4(); t=TT; sq=(SCN==44); a=0.34
    if sq:
        frame_sq(0,0,0.26); box("hq2",(0,0,0.046),(2*0.31,2*0.31,0.004),pm("gapM",(0.004,0.004,0.004),0.9),0.0); cl=grp(lambda:cover_sqw(a),(0,0,0.095))
        top=0.095+a*0.17/2
    else:
        hole_at(0,0,0.31); cl=grp(lambda:cover_w(0.34),(0,0,0.045)); top=0.045+0.34*0.055
    push=sstep(0.15,0.85,t) if sq else sstep(0.0,0.5,t)
    dep=0.45*(1-push)+(0.012*abs(math.sin(3.5*t)) if push>0.99 else 0.0)
    cyl((0,0,top+0.0225+dep),0.07,0.045,pm("padM",(0.03,0.03,0.035),0.8),seg=32); cyl((0,0,top+0.0225+dep+0.45),0.022,0.9,MET("padS",(0.5,0.5,0.55),0.3),seg=16)
    if sq:
        kt=[5.17,5.81,6.33,7.04]; order=[0,1,3,2]; Ak=[0.0]*4
        for n_,ci in enumerate(order):
            on=sstep(kt[n_]-0.03,kt[n_]+0.08,t); nxt=sstep(kt[n_+1]-0.03,kt[n_+1]+0.08,t) if n_<3 else 0.0
            Ak[ci]=on*(1.0-0.65*nxt)
        stress_overlay((0,0,top+0.004),a*1.0,True,0.0,Ak,sig=0.30)
    else:
        front=sstep(0.4,1.9,t)*1.0; A=sstep(1.3,2.0,t); stress_overlay((0,0,top+0.03),0.34,False,0.0,[A],0.0,front)
    camera(lerp((1.0,-1.35,1.5),(-0.6,-1.45,1.45),sstep(0,DUR,t)) if sq else lerp((0.7,-1.5,1.55),(0.35,-1.25,1.5),sstep(0,DUR,t)),(0,0,0.08),36,1.75)
elif SCN not in (21,22): raise SystemExit("unknown SCN")
# ---- round 11 look pass (learned from the angler film): AgX, cool rim opposite the warm key, thin depth haze, drifting dust
def look_pass():
    try: S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
    except Exception: pass
    cam=S.camera; 
    if cam is None: return
    cp=Vector(cam.location); fw=(cam.matrix_world.to_quaternion()@Vector((0,0,-1))); fw.z=0
    if fw.length>0.01:
        fw.normalize(); rim=light('AREA',tuple(cp+fw*7.0+Vector((0,0,3.2))+Vector((-fw.y,fw.x,0))*2.5),1400,(0.55,0.72,1.0),size=3.0); aim(rim,tuple(cp+fw*3.0+Vector((0,0,0.8)))); rim.visible_camera=False
    rr=random.Random(5); DM=pm("dust",(1,0.95,0.85),0.5)
    for i in range(260):
        p=cp+fw*rr.uniform(1.0,9.0)+Vector((-fw.y,fw.x,0))*rr.uniform(-2.5,2.5)+Vector((0,0,rr.uniform(0.2,3.0)))
        o=sph(tuple(p),(0.006,0.006,0.006),DM,6); o.visible_shadow=False
look_pass()

exec(_tail)
