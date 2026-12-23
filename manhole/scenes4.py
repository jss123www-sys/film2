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
        grp(lambda:cover_w(r),(x,y,0.025)); cyl((x,y,0.01),r*1.28,0.02,pm("frR",(0.10,0.08,0.06),0.9,bumps=(('noise',200,0.4,None),)),seg=64); cyl((x,y,0.012),r*1.04,0.022,pm("gapM",(0.004,0.004,0.004),0.9),seg=64)
if SCN==21:                                    # hook: a street corner full of round things
    nodesk(); worldW(); street_bg(0.0); lite4()
    street_cover(1.0,-2.3,0.31)
    camera(lerp((0.7,-4.6,1.0),(1.0,-4.2,1.15),eo(U)),(1.0,1.5,1.0),28,8.0)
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
                    b.inputs["Base Color"].default_value=(1.0,0.38,0.02,1); b.inputs["Roughness"].default_value=0.6
    return rig,end
def attach(rig,obj,bone,frame=1):
    sc=bpy.context.scene; con=obj.constraints.new('CHILD_OF'); con.target=rig; con.subtarget=bone
    sc.frame_set(frame); con.inverse_matrix=(rig.matrix_world@rig.pose.bones[bone].matrix).inverted(); return con
def hardhat(rig):
    h=sph((0,0,0),(0.098,0.108,0.068),pm("hatY",(1.0,0.78,0.05),0.35),24)
    pb=rig.pose.bones["head"]; sc=bpy.context.scene; sc.frame_set(1)
    top=rig.matrix_world@pb.tail; h.location=(top.x,top.y,top.z+0.015); bpy.context.view_layer.update(); attach(rig,h,"head",1); return h
def hand(rig,side="r"):
    return rig.matrix_world@rig.pose.bones["hand_"+side].tail
def hole_at(x,y,r=0.31):
    cyl((x,y,0.011),r*1.28,0.02,pm("frR",(0.10,0.08,0.06),0.9,bumps=(('noise',200,0.4,None),)),seg=64)
    cyl((x,y,0.014),r*1.04,0.03,pm("gapM",(0.004,0.004,0.004),0.9),seg=64)
    tor((x,y,0.03),r*0.99,0.018,pm("ledgeR",(0.12,0.05,0.025),0.9),seg=64,rs=8)
def hook(P,E):
    d=Vector(E)-Vector(P); L=d.length; mid=(Vector(P)+Vector(E))/2
    o=cyl(tuple(mid),0.012,L,pm("hookM",(0.25,0.25,0.27),0.4),seg=8)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    cyl(tuple(Vector(P)),0.018,0.16,pm("hookH",(0.02,0.02,0.02),0.7),rot=(0,math.radians(90),0),seg=8)
def worker_shot(clip,src0,src1,yaw,wloc,tilt,spin,lift_dz,hole_off,cam,tgt):
    rig,end=human("man",wloc,yaw,clip,src0,src1,"wk",hivis=True); hardhat(rig)
    FR=1+int(U*(min(end,150)-1)); S.frame_set(FR); bpy.context.view_layer.update()
    P=hand(rig,"r"); fy=math.radians(yaw); f=Vector((math.sin(fy),-math.cos(fy),0))
    C=Vector((P.x,P.y,0))+f*0.30; C.z=max(0.06,P.z-lift_dz)
    hole_at(C.x+hole_off[0],C.y+hole_off[1])
    e=grp(lambda:cover_w(0.31),tuple(C)); e.rotation_euler=(math.radians(tilt)*(-f.y),math.radians(tilt)*f.x,math.radians(spin))
    hook(tuple(P),tuple(C-f*0.12))
    camera(cam,tgt,32,3.4); return rig
if SCN==23:                                    # worker lifts the round cover with a hook
    nodesk(); worldW(); street_bg(0.0); lite4()
    worker_shot("80_08",190,190+480,70,(0.2,-2.2,0.0),22,35,0.12,(0,0),(0.4,-5.2,1.35),(0.8,-2.1,0.55))
elif SCN==24:                                  # he turns it and sets it back at an angle
    nodesk(); worldW(); street_bg(0.0); lite4()
    worker_shot("69_72",60,60+480,110,(0.5,-1.9,0.0),12,80,0.10,(0,0),(0.9,-5.0,1.35),(0.9,-2.0,0.55))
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
elif SCN==26:                                  # triangle cover must be turned to match its triangular hole, on a real street
    nodesk(); worldW(); road(40,-10,10); lite4()
    Rc=0.34
    tri_prism(Rc*1.28,0.008,pm("frameT",(0.10,0.08,0.06),0.9),loc=(0,0,0.004)); tri_prism(Rc*1.02,0.01,pm("holeT",(0.002,0.002,0.002),0.9),loc=(0,0,0.006))
    t=eo(min(1,U/0.5)); d=eo(min(1,max(0,(U-0.55)/0.4))); ang=lerp((math.radians(38),),(0,),t)[0]
    def _ct():
        th=0.034; M=ironW(); tri_prism(Rc*0.97,th,M); tri_prism(Rc*0.78,th*0.4,M,loc=(0,0,th*0.6)); etext("ביוב",(0,-0.02,th*0.9),0.10,0.004,M,rot=(0,0,0))
    e=grp(_ct,(0,0,lerp((0.13,),(0.02,),d)[0]+0.014)); e.rotation_euler=(0,0,ang)
    camera((0,-0.22,1.55),(0,0.03,0),34,8.0)
elif SCN in (27,28):                           # a truck wheel presses on the cover (square, then round); the glow marks where the load goes
    nodesk(); worldW(); street_bg(0.0,with_cars=False); lite4()
    R=0.30; cx,cy=1.0,-2.3; k=eo(min(1,U*1.3)); zw=lerp((1.05,),(0.50,),k)[0]
    street_cover(cx,cy,R,sq=(SCN==27))
    T=pm("tireT",(0.015,0.015,0.016),0.9,bumps=(('noise',400,0.5,None),))
    tor((cx,cy,zw),0.45,0.17,T,rot=(0,math.radians(90),0),seg=64,rs=16); tor((cx,cy,zw),0.31,0.05,T,rot=(0,math.radians(90),0),seg=48,rs=8)
    h=cyl((cx,cy,zw),0.30,0.30,MET("wheelHub",(0.22,0.23,0.25),0.5),rot=(0,math.radians(90),0),seg=48)
    for q in h.data.polygons: q.use_smooth=False
    for i in range(10):
        a_=2*math.pi*i/10; cyl((cx+0.17,cy+0.2*math.cos(a_),zw+0.2*math.sin(a_)),0.022,0.03,MET("lug",(0.5,0.5,0.52),0.3),rot=(0,math.radians(90),0),seg=8)
    box("arch",(cx,cy,zw+0.75),(0.5,1.5,0.7),pm("truckB",(0.85,0.84,0.8),0.5),0.05)
    box("tbody",(cx,cy-0.1,zw+1.9),(0.55,3.5,1.9),pm("truckB",(0.85,0.84,0.8),0.5),0.05)
    es=5.0*k; sz=lerp((0.12,),(0.36,),k)[0]
    camera((cx+2.0,cy-1.3,0.8),(cx,cy,0.28),32,5.6)
    if SCN==27:
        for sx in (-1,1):
            for sy in (-1,1): sprite("hot",(cx+sx*R,cy+sy*R,0.06),sz,"blob.png",es,rot=(0,0,0))
    else: sprite("ringh",(cx,cy,0.06),2*R*1.06,"ring.png",es*0.45,rot=(0,0,0))
elif SCN==30:                                  # shekel coins at a vending machine slot: the round one enters, the square one jams
    nodesk(); wenv((0.55,0.6,0.7),(1.0,0.82,0.62),(0.25,0.22,0.2),1.0)
    S.view_settings.exposure=0.0
    box("wall",(0,2.0,1.0),(12,0.2,6),pm("wallV",(0.78,0.72,0.6),0.9,bumps=(('noise',80,0.3,None),)),0.0)
    box("floorV",(0,-0.5,-0.05),(12,6,0.1),tilemat("tilesV",(0.50,0.48,0.44),(0.42,0.41,0.38),1,0.5),0.0)
    RED=pm("vendR",(0.55,0.04,0.05),0.35,spec=0.8)
    box("vend",(0,0.4,0.95),(1.1,0.7,1.9),RED,0.03)
    box("vglass",(-0.12,0.04,1.2),(0.62,0.02,0.9),pm("vglassM",(0.02,0.04,0.06),0.12,spec=1.0),0.0)
    box("vplate",(0.38,0.03,1.1),(0.2,0.04,0.55),MET("plateS",(0.55,0.56,0.58),0.35),0.01)
    for px in (0.38,):
        for sy,zz in ((0,1.28),(0,1.03)): box("slot",(px,0.0,zz),(0.006,0.03,0.07),pm("slotM",(0.002,0.002,0.002),0.9),0.0)
    box("coinfrm",(0.38,0.0,1.45),(0.12,0.02,0.04),pm("lcd",(0.05,0.35,0.15),0.4),0.0)
    SIL=MET("shekS",(0.62,0.63,0.66),0.28); GLD=MET("shekG",(0.82,0.60,0.18),0.3)
    def shekel(loc,rot,r=0.0115,sq=False,name="coin"):
        e=grp(lambda:(
            (box("sqc",(0,0,0),(r*2,r*2,0.0018),GLD,0.0006) if sq else (cyl((0,0,0),r,0.0018,GLD,seg=48),cyl((0,0,0.0001),r*0.70,0.0019,SIL,seg=40),tor((0,0,0.0009),r*0.98,0.00055,GLD,seg=48,rs=6))),
            etext("₪",(0,0.0,0.0011),r*0.9,0.0003,GLD if not sq else GLD)),loc); e.rotation_euler=rot; return e
    # round coin sliding into the upper slot (descends with U), square coin jammed at the lower slot
    d=eo(U); shekel((0.38,-0.014,1.37-0.08*d),(math.radians(90),0,0),r=0.024)
    shekel((0.38,-0.012,1.06),(math.radians(90),0,math.radians(34)),sq=True,r=0.024)
    rig,end=human("man",(0.95,-0.55,0.0),-5,"82_08",30,30+300,"vm")
    FR=1+int(U*120); S.frame_set(FR)
    l=light('AREA',(-1.5,-2.5,2.6),900,(1.0,0.85,0.65),size=2.0); aim(l,(0.38,0,1.2)); l2=light('SUN',(0,0,5),1.6,(1.0,0.8,0.55)); l2.rotation_euler=(math.radians(60),0,math.radians(-30))
    camera((0.42,-0.5,1.24),(0.385,0.0,1.2),50,2.6)
elif SCN==31:                                  # two carts: square wheels bump, round wheels glide, pushed along the sidewalk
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
    camera((0.3,sw-4.2,1.15),(0.0,sw+1.8,0.75),26,6.0)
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
elif SCN not in (21,22): raise SystemExit("unknown SCN")
exec(_tail)
