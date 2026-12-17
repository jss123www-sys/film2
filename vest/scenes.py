# Bulletproof vest ("איך אפוד מגן עוצר כדור"), line B, 15.12.2026. Units: 1 = 10 cm.
# Adapted from Professor Of How's 3D short (~190M views): bullet in slow motion, the cover peels off, the layers inside,
# the aramid weave stretches like a net, the bullet mushrooms, the dense plastic back layer stops it.
# Content safety: the vest is worn by a rubber range target dummy (Levi 17.12) in an indoor range. No real person, no injury.
# Library: tapwater set (sky, materials, ribbed cladding, text3d, lathe vessels) on fivesec/caffeine/knuckles.
# Lighting rule (Levi 15.12): nothing self-lit except real light sources and the muzzle flash.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler
VD=os.path.dirname(os.path.abspath(__file__)); TD=os.path.join(VD,'..','tapwater')
_t=open(os.path.join(TD,'scenes.py')).read()
_h=_t.split("\n# ---------------- scenes ----------------")[0].replace("TD=os.path.dirname(os.path.abspath(__file__))","TD=%r"%TD)
exec(_h)
GLOSS_OK=GLOSS_OK+("brassB","copperB","lead","kev","uhm","shock","navy")
random.seed(31)
def studio_world(cam=(0.035,0.04,0.05),refl=(0.30,0.29,0.27)):
    # camera sees a dark backdrop; reflections and bounce see a soft grey studio, so copper reads as copper
    nt=W.node_tree; nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputWorld"); lp=nt.nodes.new("ShaderNodeLightPath")
    b1=nt.nodes.new("ShaderNodeBackground"); b1.inputs[0].default_value=(*refl,1); b1.inputs[1].default_value=1.0
    b2=nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value=(*cam,1); b2.inputs[1].default_value=1.0
    mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); nt.links.new(b1.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
def nodome():
    d=bpy.data.objects.get('dome')
    if d: d.hide_render=True
# ---------------- materials ----------------
COPPER=metal(pm("copperB",(0.80,0.42,0.24),0.22,bumps=(('noise',300,0.05,None),)),1.0)
BRASSB=metal(pm("brassB",(0.85,0.66,0.32),0.25),1.0)
LEAD=metal(pm("lead",(0.42,0.43,0.46),0.45,bumps=(('noise',200,0.2,None),)),0.7)
SHOCK=pm("shock",(0.95,0.97,1.0),0.0,trans=1.0,ior=1.03)
def fabric(name,col,scale=60.0,strength=0.5):
    """woven fabric: two crossing wave bands make the weave, plus fuzz"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord")
    w1=nt.nodes.new("ShaderNodeTexWave"); w1.wave_type='BANDS'; w1.bands_direction='X'; w1.inputs["Scale"].default_value=scale; w1.inputs["Distortion"].default_value=0.0
    w2=nt.nodes.new("ShaderNodeTexWave"); w2.wave_type='BANDS'; w2.bands_direction='Z'; w2.inputs["Scale"].default_value=scale; w2.inputs["Distortion"].default_value=0.0
    for w in (w1,w2): nt.links.new(tc.outputs["Object"],w.inputs[0])
    mx=nt.nodes.new("ShaderNodeMath"); mx.operation='MULTIPLY'; nt.links.new(w1.outputs["Fac"],mx.inputs[0]); nt.links.new(w2.outputs["Fac"],mx.inputs[1])
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=scale*6; nz.inputs["Detail"].default_value=6; nt.links.new(tc.outputs["Object"],nz.inputs[0])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=0.01; nt.links.new(mx.outputs[0],bp.inputs["Height"])
    bp2=nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value=0.2; nt.links.new(nz.outputs["Fac"],bp2.inputs["Height"]); nt.links.new(bp2.outputs["Normal"],bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value=0.75; mr.inputs["To Max"].default_value=1.05; nt.links.new(mx.outputs[0],mr.inputs[0])
    mc=nt.nodes.new("ShaderNodeMix"); mc.data_type='RGBA'; mc.blend_type='MULTIPLY'; mc.inputs[0].default_value=1.0; mc.inputs[6].default_value=(*col,1)
    cb=nt.nodes.new("ShaderNodeCombineXYZ"); [nt.links.new(mr.outputs[0],cb.inputs[k]) for k in range(3)]; nt.links.new(cb.outputs[0],mc.inputs[7]); nt.links.new(mc.outputs[2],b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.8; b.inputs["Sheen Weight"].default_value=0.15; return m
NAVY=fabric("navy",(0.02,0.035,0.075),scale=40)
KEV=fabric("kev",(0.85,0.55,0.07),scale=80,strength=0.6)
UHM=pm("uhm",(0.90,0.90,0.87),0.45,sss=0.2,sss_rad=(1,1,1),bumps=(('wave',30,0.15,'X'),('noise',120,0.1,None)))
YARN=pm("kevY",(0.70,0.38,0.035),0.55,sss=0.15,bumps=(('wave',260,0.5,'X'),))
# ---------------- objects ----------------
def bullet(loc,rot=(0,math.pi/2,0),s=1.0,mush=0.0,name="bul"):
    """9 mm round-nose bullet (copper jacket over lead); mush 0..1 flattens it into a mushroom with petals"""
    L=0.155*s; R=0.045*s; prof=[]; N=28
    for i in range(N):
        t=i/(N-1); z=t*L
        r=R if z<L*0.55 else R*math.sqrt(max(0.0,1-((z-L*0.55)/(L*0.45))**2))
        if mush>0:   # blend toward a mushroom: short shank, flared rim, flat front face
            if t<0.5: zt=t/0.5*0.34*L; rt=R*(1+0.08*t)
            elif t<0.78: u=(t-0.5)/0.28; zt=0.34*L+0.10*L*u; rt=R*(1.04+1.5*u**0.6)
            else: u=(t-0.78)/0.22; zt=0.44*L+0.03*L*math.cos(u*math.pi/2); rt=2.54*R*(1-u)
            z=z+(zt-z)*mush; r=r+(rt-r)*mush
        prof.append((z,r))
    o=lathe_m(name,[(0,0.0)]+prof+[(prof[-1][0],0.0)],COPPER,seg=48)
    if mush>0.3:   # torn jacket petals round the rim and the grey lead showing in the middle of the face
        for k in range(7):
            a=k*0.8976+0.3; pt=Vector((math.cos(a),math.sin(a),0))*R*2.35*mush
            p=sph(tuple(pt+Vector((0,0,L*0.43))),(R*0.75,R*0.38,R*0.14),COPPER,12); p.parent=o; p.rotation_euler=(0.5,0,a)
        c=lathe_m(name+"core",[(L*0.462,0.0),(L*0.47,R*1.5*mush),(L*0.455,R*1.9*mush)],LEAD,seg=40); c.parent=o
    o.location=loc; o.rotation_euler=rot; return o
def shock_rings(c,axis_rot,n=3,r0=0.12,phase=0.0):
    for k in range(n):
        f=((phase+k/n)%1.0); bpy.ops.mesh.primitive_torus_add(location=c,major_radius=r0*(1+1.5*f),minor_radius=0.005*(1-f)+0.0015,major_segments=48,minor_segments=8,rotation=axis_rot)
        o=bpy.context.object; put(o,SHOCK); o.location=Vector(c)-Vector((0,0.14*f+0.03,0))
def range_hall():
    """indoor shooting range: concrete floor, grey acoustic wall panels, baffles, lane lights, lane dividers"""
    nodome()
    box("rfloor",(0,0,-0.1),(80,400,0.2),pm("rconc",(0.36,0.36,0.35),0.75,bumps=(('noise',30,0.2,None),('voro',90,0.1,None))),0.0)
    pan=pm("acoustic",(0.30,0.32,0.35),0.9,bumps=(('voro',40,0.5,None),('noise',120,0.2,None)))
    for s_ in (-1,1): box("rwall",(s_*12,0,13),(0.6,400,26),pan,0.0)
    box("rceil",(0,0,26),(30,400,0.6),pm("rceil",(0.18,0.18,0.19),0.8),0.0)
    for yy in range(-150,200,18):
        box("baffle",(0,yy,23),(24,0.8,4),pm("baffle",(0.30,0.30,0.31),0.8,bumps=(('noise',40,0.2,None),)),0.2)
        box("lamp",(0,yy+3,25.4),(6,0.8,0.3),pm("lampM",(0.9,0.9,0.88),0.3),0.05)
        l=light('AREA',(0,yy+3,25.0),2200,(1,0.95,0.88),size=4); l.rotation_euler=(0,0,0)
    for s_ in (-1,1): box("div",(s_*4,-6,3.5),(0.3,8,7),pan,0.05)
    for yy in range(0,160,40): box("mark",(0,yy,0.01),(6,0.3,0.02),YEL_RAIL,0.0)
    W.node_tree.nodes["Background"].inputs[0].default_value=(0.03,0.03,0.035,1)
def target_light(y=60):
    l=light('AREA',(-3,y-9,9),1800,(1,0.94,0.86),size=3); aim(l,(0,y,3.6)); l=light('AREA',(5,y-5,4),500,(0.75,0.85,1.0),size=3); aim(l,(0,y,3.6))
def vest_panel(loc,rot=(0,0,0),name="vest"):
    """front panel of a soft armour vest on a steel target stand: rounded panel, shoulder straps, side straps, stitched edge"""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=rot
    p=box(name+"p",(0,0,0),(4.4,0.45,5.4),NAVY,0.2); p.parent=root
    sub=p.modifiers.new("s","SUBSURF"); sub.levels=2; sub.render_levels=2
    for s_ in (-1,1):
        st=box(name+"sh",(s_*1.4,0.05,3.0),(0.9,0.3,1.2),NAVY,0.12); st.parent=root
        sd=box(name+"sd",(s_*2.35,0.0,0.4),(0.5,0.32,1.6),pm("velcro",(0.07,0.07,0.08),0.95,bumps=(('noise',300,0.6,None),)),0.08); sd.parent=root
    lab=box(name+"pl",(0,-0.25,1.3),(1.6,0.05,0.9),pm("patch",(0.12,0.14,0.18),0.9,bumps=(('noise',200,0.3,None),)),0.05); lab.parent=root
    return root
def target_stand(x,y):
    st=STEELP
    for s_ in (-1,1): cyl((x+s_*2.6,y+0.4,3.4),0.12,6.8,st,seg=16)
    cyl((x,y+0.4,6.8),0.12,5.4,st,rot=(0,math.pi/2,0),seg=16)
    box("sbase",(x,y+0.4,0.15),(6.4,1.6,0.3),st,0.05)
    for s_ in (-1,1): tube("chain",[(x+s_*1.4,y+0.4,6.8),(x+s_*1.4,y+0.2,6.0)],0.03,st)
def weave(cx=0.0,n=30,pitch=0.16,r=0.045,depth=0.0,sig=0.9,wave=0.0,ripple_r=0.0,z0=0.0,name="wv",xmax=None):
    """aramid fabric seen up close: yarns over-under in X and Z (fabric plane XZ at y=0), pushed back (+y) by a gaussian dent
    of size depth/sig plus an expanding ripple ring"""
    def dy(x,z):
        rr2=x*x+(z-z0)**2; d=depth*math.exp(-rr2/(sig*sig))
        if ripple_r>0: d+=wave*math.exp(-((math.sqrt(rr2)-ripple_r)**2)/0.08)
        return d
    L=n*pitch/2; m=YARN
    for k in range(-n//2,n//2+1):
        c=k*pitch; ptsA=[]; ptsB=[]
        for i in range(41):
            t=-L+2*L*i/40; ph=math.pi*(t/pitch)
            ptsA.append((t,0.035*math.sin(ph+k*math.pi)+dy(t,c),c)); ptsB.append((c,-0.035*math.sin(ph+k*math.pi)+dy(c,t),t))
        if xmax is not None:
            ptsA=[q for q in ptsA if q[0]<=xmax]
            if c>xmax: ptsB=[]
        if len(ptsA)>1: tube(name+"a%d"%k,ptsA,r,m)
        if ptsB: tube(name+"b%d"%k,ptsB,r,m)
def _bulge(o,name,y,amt,rad=1.6):
    sb=o.modifiers.new("s","SUBSURF"); sb.levels=5; sb.render_levels=5; sb.subdivision_type='SIMPLE'
    if amt<=0: return
    tx=bpy.data.textures.new(name,'BLEND'); tx.progression='SPHERICAL'
    d=o.modifiers.new("d","DISPLACE"); d.texture=tx; d.direction='Y'; d.strength=amt; d.texture_coords='OBJECT'; d.mid_level=0.0
    e=bpy.data.objects.new(name+"E",None); bpy.context.collection.objects.link(e); e.location=(0,y,0); e.scale=(rad,rad,rad); d.texture_coords_object=e
def stack(depth=0.0,sep=0.15,n=7,plate_bulge=0.0,half=True):
    """the vest's inside cut in half: seven aramid layers and the white dense plastic back plate.
    Layers lie in XZ; the cut face is at x=0, so a camera on -x sees each layer's dent as a curve."""
    w=3.0 if half else 6.0; cx=1.5 if half else 0.0
    for i in range(n):
        y=0.12+i*sep; o=box("lay%d"%i,(cx,y,0),(w,0.05,6),KEV,0.0); _bulge(o,"bl%d"%i,y,depth*(1.0-0.11*i))
    yf=0.12+n*sep+0.05; o=box("uhmP",(cx,yf+0.2,0),(w,0.4,6),UHM,0.0); _bulge(o,"bp",yf,plate_bulge,rad=1.2)
    return yf
# ---------------- scenes ----------------
def ring_fabric(name,col,cz,R=1.1,band=0.22):
    """vest fabric with a shooting-target print on the chest: black and white rings round a red centre, only on the front"""
    m=fabric(name,col,scale=40); nt=m.node_tree; L=nt.links.new; b=nt.nodes["Principled BSDF"]
    base=b.inputs["Base Color"].links[0].from_socket
    tc=[n for n in nt.nodes if n.type=='TEX_COORD'][0]
    sub=nt.nodes.new("ShaderNodeVectorMath"); sub.operation='SUBTRACT'; sub.inputs[1].default_value=(0,0,cz); L(tc.outputs["Object"],sub.inputs[0])
    mul=nt.nodes.new("ShaderNodeVectorMath"); mul.operation='MULTIPLY'; mul.inputs[1].default_value=(1,0,1); L(sub.outputs[0],mul.inputs[0])
    ln=nt.nodes.new("ShaderNodeVectorMath"); ln.operation='LENGTH'; L(mul.outputs[0],ln.inputs[0])
    sp=nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0])
    def math_(op,a,b_=None,v=None):
        n=nt.nodes.new("ShaderNodeMath"); n.operation=op; L(a,n.inputs[0])
        if b_ is not None: L(b_,n.inputs[1])
        if v is not None: n.inputs[1].default_value=v
        return n.outputs[0]
    bandv=math_('GREATER_THAN',math_('FRACT',math_('DIVIDE',ln.outputs["Value"],v=band)),v=0.5)
    inside=math_('MULTIPLY',math_('LESS_THAN',ln.outputs["Value"],v=R),math_('LESS_THAN',sp.outputs["Y"],v=-0.3))
    centre=math_('LESS_THAN',ln.outputs["Value"],v=0.13)
    m1=nt.nodes.new("ShaderNodeMix"); m1.data_type='RGBA'; m1.inputs[6].default_value=(0.03,0.03,0.035,1); m1.inputs[7].default_value=(0.80,0.79,0.74,1); L(bandv,m1.inputs[0])
    m2=nt.nodes.new("ShaderNodeMix"); m2.data_type='RGBA'; L(m1.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(0.75,0.06,0.04,1); L(centre,m2.inputs[0])
    m3=nt.nodes.new("ShaderNodeMix"); m3.data_type='RGBA'; L(base,m3.inputs[6]); L(m2.outputs[2],m3.inputs[7]); L(math_('MULTIPLY',inside,v=0.93),m3.inputs[0])
    L(m3.outputs[2],b.inputs["Base Color"]); return m
DUMMY=pm("dummyM",(0.55,0.44,0.31),0.62,sss=0.08,bumps=(('noise',40,0.25,None),('voro',260,0.12,None),('noise',900,0.15,None)))
def dummy_vest(y,cz=3.6,vest=True,hit=0.0):
    """a range target dummy: rubber torso, shoulders, neck and a blank head on a steel post, wearing a real soft-armour vest
    (wraps round the body, padded shoulder straps, side straps, webbing rows) with target rings printed on the chest;
    hit>0: the squashed bullet sits in the bullseye with a small dent round it"""
    z0=cz-3.3; SQ=0.55
    st=STEELP
    box("dbase",(0,y,0.08),(2.8,2.2,0.16),st,0.05); cyl((0,y,(z0+0.16)/2),0.16,z0,st,seg=20)
    prof=[(0.0,0.0),(0.0,1.15),(0.06,1.42),(0.4,1.58),(1.3,1.42),(2.4,1.66),(3.3,1.80),(4.2,1.94),(4.6,1.90),(4.95,1.55),(5.12,1.0),(5.2,0.55),(5.22,0.0)]
    t=lathe_m("torso",prof,DUMMY,loc=(0,y,z0),seg=72); t.scale=(1,SQ,1); t.modifiers.new("s","SUBSURF").levels=1
    for sx in (-1,1): sph((sx*1.92,y,z0+4.35),(0.55,0.5*1.0,0.62),DUMMY,32)            # shoulder stubs
    cyl((0,y,z0+5.45),0.46,0.75,DUMMY,seg=32)
    sph((0,y,z0+6.35),(0.78,0.86,0.98),DUMMY,48)
    tube("headseam",[(0.79*math.cos(a),y+0.87*math.sin(a),z0+6.35) for a in np.linspace(0,2*math.pi,49)],0.018,pm("seam",(0.36,0.28,0.2),0.7))
    if not vest: return
    VR=ring_fabric("vestR",(0.02,0.035,0.075),cz=3.3)
    vp=[(1.0,1.62),(1.3,1.56),(2.4,1.82),(3.3,1.97),(4.2,2.1),(4.62,2.04),(4.78,1.85)]
    v=lathe_m("vestBody",vp,VR,loc=(0,y,z0),seg=96,close=False); v.scale=(1,SQ,1)
    so=v.modifiers.new("t","SOLIDIFY"); so.thickness=0.14; so.offset=1.0; v.modifiers.new("s","SUBSURF").levels=1
    bnd=pm("binding",(0.012,0.02,0.04),0.85,bumps=(('wave',300,0.4,'Z'),('noise',200,0.2,None)))
    for hh,rr in ((1.0,1.70),(4.78,1.93)):   # bound edges top and bottom
        tube("vb",[(rr*math.cos(a),y+SQ*rr*math.sin(a),z0+hh) for a in np.linspace(0,2*math.pi,97)],0.07,bnd)
    for sx in (-1,1):   # padded shoulder straps over the top
        pts=[(sx*0.98,y-SQ*2.08,z0+4.45),(sx*0.98,y-0.62,z0+4.92),(sx*0.98,y,z0+5.12),(sx*0.98,y+0.62,z0+4.92),(sx*0.98,y+SQ*2.08,z0+4.45)]
        o=tube("strap",pts,0.2,NAVY); o.scale=(1.0,1.0,1.0)
    WEB=pm("webbing",(0.03,0.045,0.08),0.85,bumps=(('wave',220,0.5,'Z'),('noise',300,0.3,None)))
    for hh in (1.35,1.68,2.01):   # rows of sewn webbing low on the front
        r_=1.55+0.27*(hh-1.3)/1.1+0.2
        o=lathe_m("web",[(hh-0.06,r_),(hh+0.06,r_)],WEB,loc=(0,y,z0),seg=40,a0=math.radians(215),a1=math.radians(325),close=False); o.scale=(1,SQ,1)
        o.modifiers.new("t","SOLIDIFY").thickness=0.03
    VEL=pm("velcro",(0.07,0.07,0.08),0.95,bumps=(('noise',300,0.6,None),))
    for a0,a1 in ((325,395),(145,215)):   # wide side straps
        o=lathe_m("side",[(1.25,1.80),(2.25,1.98)],VEL,loc=(0,y,z0),seg=24,a0=math.radians(a0),a1=math.radians(a1),close=False); o.scale=(1,SQ,1)
        o.modifiers.new("t","SOLIDIFY").thickness=0.05
    if hit>0:
        fy=y-SQ*(1.97+0.14)-0.02
        bullet((0.0,fy-0.04,cz),rot=(-math.pi/2,0,0),s=1.6,mush=1.0)
        tube("dent",[(0.16*math.cos(a),fy+0.01,cz+0.16*math.sin(a)) for a in np.linspace(0,2*math.pi,33)],0.035,pm("dentM",(0.01,0.015,0.03),0.9))
if SCN==1:     # hook: the bullet flies down the range in slow motion toward the vest on its stand
    range_hall(); dummy_vest(60); target_light()
    y=2+38*eo(U); b=bullet((0.0,y,3.6),rot=(-math.pi/2,0,0)); shock_rings((0.0,y-0.03,3.6),(math.pi/2,0,0),r0=0.06,phase=U*3)
    if U<0.12:   # muzzle flash: a real light source, the one self-lit thing on screen
        l=light('POINT',(0,0.5,3.6),400*(1-U/0.12),(1,0.7,0.35),size=0.2)
    cp=lerp((0.05,y-0.48,3.76),(0.03,y-0.40,3.74),eo(U)); camera(cp,(0.0,y+3,3.56),lens=40,fstop=2.8,focus=0.5)
elif SCN==2:   # the bullet hangs in the air just before the vest; the camera circles it
    range_hall(); dummy_vest(60); target_light()
    b=bullet((0.0,58.6,3.6),rot=(-math.pi/2,0,0)); shock_rings((0.0,58.57,3.6),(math.pi/2,0,0),r0=0.06,phase=0.3)
    a=math.radians(150+80*eo(U)); cp=(0.62*math.cos(a),58.68+0.62*math.sin(a),3.72); camera(cp,(0.0,58.68,3.6),lens=50,fstop=4.0)
elif SCN==3:   # the navy cover peels off and the layers inside fan out like pages
    range_hall(); dummy_vest(64.5); target_light(64.5)
    k=eo(U/0.6); f=eo((U-0.3)/0.55)
    root=bpy.data.objects.new("v",None); bpy.context.collection.objects.link(root); root.location=(0,60,3.6)
    piv=bpy.data.objects.new("piv",None); bpy.context.collection.objects.link(piv); piv.parent=root; piv.location=(2.25,-0.3,0)
    cov=box("cover",(0,0,0),(4.5,0.14,5.5),NAVY,0.06); cov.parent=piv; cov.location=(-2.25,0,0)
    sb=cov.modifiers.new("s","SUBSURF"); sb.levels=4; sb.render_levels=4; sb.subdivision_type='SIMPLE'
    tx=bpy.data.textures.new("folds",'CLOUDS'); tx.noise_scale=1.1
    dp=cov.modifiers.new("d","DISPLACE"); dp.texture=tx; dp.strength=0.09; dp.direction='Y'
    bnd=pm("binding",(0.012,0.02,0.04),0.85,bumps=(('wave',300,0.4,'Z'),('noise',200,0.2,None)))
    def rect(hx,hz,y,n=12):
        c=[(-hx,hz),(hx,hz),(hx,-hz),(-hx,-hz),(-hx,hz)]; out=[]
        for (x0,z0),(x1,z1) in zip(c[:-1],c[1:]): out+=[(x0+(x1-x0)*i/n,y,z0+(z1-z0)*i/n) for i in range(n)]
        return out+[(c[0][0],y,c[0][1])]
    edge=rect(2.25,2.75,0.0)
    o=tube("bind",[(x-2.25,y,z) for x,y,z in edge],0.09,bnd); o.parent=piv
    thr=pm("thread",(0.50,0.53,0.58),0.6,bumps=(('wave',900,0.6,'X'),))
    for d_ in (0.18,0.32):
        for yy_ in (-0.11,0.11):
            st=rect(2.25-d_,2.75-d_,yy_)
            o=tube("stitch",[(x-2.25,y,z) for x,y,z in st],0.014,thr); o.parent=piv
    for s_ in (-1,1):
        o=box("velc",(s_*1.6-2.25,0.1,-0.6),(0.7,0.05,1.2),pm("velcroI",(0.06,0.06,0.07),0.95,bumps=(('noise',400,0.6,None),)),0.04); o.parent=piv
    piv.rotation_euler=(0,0,math.radians(100*k))
    l=light('AREA',(-4,50,3),700,(1,0.95,0.9),size=3); aim(l,(3,56,3.4))
    for i in range(7):
        o=box("lay%d"%i,(0,-0.18+i*(0.05+0.32*f),0),(4.3,0.04,5.3),KEV,0.02); o.parent=root; o.rotation_euler=(math.radians(-4*i*f),0,math.radians(3*i*f))
    pl=box("uhmP",(0,0.25+7*0.32*f,0),(4.3,0.3,5.3),UHM,0.04); pl.parent=root
    back=box("backc",(0,0.45+7*0.32*f,0),(4.5,0.06,5.5),NAVY,0.05); back.parent=root
    cp=lerp((-7.5,49.5,6.6),(-8.2,51.5,4.8),eo(U)); camera(cp,(1.2,59.6,3.4),lens=28,fstop=6.0)
elif SCN==4:   # the aramid weave close up; the bullet comes in and touches it
    nodome(); studio_world()
    weave()
    box("wvback",(0,0.6,0),(8,0.05,8),KEV,0.0)
    l=light('AREA',(-3,-4,3),900,(1,0.92,0.8),size=3); aim(l,(0,0,0)); l=light('AREA',(3,-2,-1),300,(0.7,0.85,1.0),size=3); aim(l,(0,0,0))
    l=light('AREA',(0,3,2),300,(1,0.8,0.5),size=3); aim(l,(0,0,0))
    by=-3.2+2.23*eo(U/0.85); bullet((0.0,by,0.0),rot=(-math.pi/2,0,0),s=6.0)
    a=math.radians(-145+20*eo(U)); r=4.4-0.8*eo(U); camera((r*math.cos(a),r*math.sin(a),1.1),(0.0,-0.4,0.0),lens=40,fstop=5.6)
elif SCN==5:   # the yarns stretch back like a trampoline and the push spreads out in a ring
    nodome(); studio_world()
    k=eo(U); weave(depth=0.9*k,sig=0.9+0.6*k,wave=0.12*(1-k),ripple_r=0.3+2.2*k)
    l=light('AREA',(-3,-4,3),900,(1,0.92,0.8),size=3); aim(l,(0,0,0)); l=light('AREA',(3,-2,-1),300,(0.7,0.85,1.0),size=3); aim(l,(0,0,0))
    l=light('AREA',(0,3,2),300,(1,0.8,0.5),size=3); aim(l,(0,0,0))
    bullet((0.0,-0.97+1.09*k,0.0),rot=(-math.pi/2,0,0),s=6.0,mush=0.3*k)
    a=math.radians(-160+40*eo(U)); r=4.6; camera((r*math.cos(a),r*math.sin(a),1.4),(0.0,0.3,0.0),lens=34,fstop=4.0)
elif SCN==6:   # the bullet slows down and squashes into a mushroom; the fabric is cut open so we see it from the side
    nodome(); studio_world()
    weave(depth=0.9,sig=1.5,wave=0.0,xmax=0.0)
    l=light('AREA',(4,-3,3),1100,(1,0.92,0.8),size=3); aim(l,(0,0.2,0)); l=light('AREA',(2,3,-2),400,(0.7,0.85,1.0),size=3); aim(l,(0,0.4,0))
    l=light('AREA',(-1,-4,4),300,(1,0.85,0.6),size=3); aim(l,(0,0,0))
    m=0.3+0.7*eo(U/0.7); bullet((0.0,0.92-0.93*(1-0.55*m),0.0),rot=(-math.pi/2,0,0),s=6.0,mush=m)
    cp=lerp((3.4,-0.6,1.3),(2.8,-0.1,0.8),eo(U)); camera(cp,(0.0,0.45,0.0),lens=42,fstop=5.6)
elif SCN==7:   # side cutaway: the layers bulge back one after another, the white back plate waits behind them
    nodome(); studio_world()
    d=0.5*eo(U/0.8); yf=stack(depth=d)
    bullet((0.0,0.12+d-0.02-0.28,0.0),rot=(-math.pi/2,0,0),s=4.0,mush=1.0)
    l=light('AREA',(-6,-3,4),1600,(1,0.92,0.8),size=4); aim(l,(0,0.6,0)); l=light('AREA',(-4,4,-2),500,(0.7,0.85,1.0),size=4); aim(l,(0,0.6,0))
    l=light('AREA',(-2,6,3),400,(1,0.8,0.55),size=3); aim(l,(0,1.2,0))
    cp=lerp((-6.5,-1.2,2.2),(-5.2,-0.2,1.2),eo(U)); camera(cp,(0,0.8,0.0),lens=34,fstop=6.0)
elif SCN==8:   # from behind: the white back plate only bulges a little; nothing comes through
    nodome(); studio_world()
    yf=stack(depth=0.55,plate_bulge=0.14*eo(U/0.6))
    bullet((0.0,0.12+0.55-0.02-0.28,0.0),rot=(-math.pi/2,0,0),s=4.0,mush=1.0)
    l=light('AREA',(-5,yf+1.5,2),900,(1,0.92,0.8),size=3); aim(l,(0,yf+0.2,0))
    l=light('AREA',(-2,yf+5,4),700,(0.75,0.85,1.0),size=4); aim(l,(0,yf,0)); l=light('AREA',(-6,-2,4),900,(1,0.9,0.75),size=4); aim(l,(0,0.8,0))
    cp=lerp((-4.8,yf-1.8,1.3),(-4.0,yf-1.3,0.7),eo(U)); camera(cp,(0.0,yf-0.25,0.0),lens=40,fstop=6.0)
elif SCN==10:  # "and doesn't let it go on": back on the range -- the squashed bullet sits in the bullseye, the dummy is untouched
    range_hall(); dummy_vest(60,hit=1.0); target_light()
    cp=lerp((3.6,49.0,5.6),(1.8,52.6,4.6),eo(U)); camera(cp,(0.0,59.2,4.1),lens=38,fstop=5.6)
elif SCN==9:   # payoff: "this is not steel armour" (a thick steel plate), "it is cloth" (the plate slides off, a hand folds the fabric in two), "and still the bullet stops in it"
    desk(); lights(0.75); desk_props(0,0,skip=('phone',))
    SW=eo((U-0.30)/0.08)                       # 0 = plate on the table, 1 = cloth on the table
    STEEL=metal(pm("steelP",(0.34,0.36,0.40),0.50,bumps=(('wave',500,0.25,'X'),('noise',260,0.3,None))),1.0)
    plate=box("steelplate",(-0.3-6.0*SW,-0.1,0.16),(3.2,2.3,0.32),STEEL,0.07)
    for bx in (-1.2,1.2):
        for by in (-0.8,0.8): sph((bx-0.3-6.0*SW,by-0.1,0.33),(0.12,0.12,0.05),STEEL,12)
    grp=bpy.data.objects.new("grp",None); bpy.context.collection.objects.link(grp); grp.location=(6.0*(1-SW),0,0)
    th=math.radians(165*eo((U-0.38)/0.32))
    ka=box("ksA",(-0.75,0,0.015),(1.5,2.4,0.03),KEV,0.0); ka.parent=grp
    hinge=bpy.data.objects.new("hinge",None); bpy.context.collection.objects.link(hinge); hinge.parent=grp; hinge.location=(0,0,0.015); hinge.rotation_euler=(0,-th,0)
    sB=box("ksB",(0.75,0,0),(1.5,2.4,0.03),KEV,0.0); sB.parent=hinge; sB.location=(0.75,0,0)
    tip=Vector((1.5*math.cos(th)+6.0*(1-SW),0.9,0.015+1.5*math.sin(th)))
    FISTL={'index':(40,50,30),'middle':(42,52,30),'ring':(44,52,30),'pinky':(46,50,28)}
    root,arm,me=hand("h",'right',(0.6,-0.4,0),rot=FLAT,curl=FISTL,thumb=(40,30,20))
    hz=1.6+9.0*(1-eo((U-0.32)/0.08))
    root.location=tuple(tip+Vector((0,0,hz))); pinch_at(root,arm,tuple(tip+Vector((0,0,0.04)))); arm_sleeve(arm,me,(0.12,0.16,0.26),L=4)
    if U>0.58:   # the mushroomed bullet drops onto the folded cloth and stays
        fz=0.10+1.6*(1-eo((U-0.58)/0.1)); bullet((-0.75,0.25,fz),rot=(0,math.radians(90),0.4),s=4.0,mush=1.0)
    cp=lerp((0.3,6.2,4.6),(-0.1,5.6,4.0),eo(U)); camera(cp,(-0.4,-0.4,0.5),lens=36,fstop=5.0)
finish()
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':
    S.cycles.max_bounces=8; S.cycles.transmission_bounces=8; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
