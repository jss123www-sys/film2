# How fish breathe ("איך דג נושם מתחת למים?"), line B, 17.12.2026. Adapted from Professor Of How (69M, hindi).
# Set: the channel desk + a big aquarium on it (wide shots); close-ups happen "underwater" (blue-teal studio, floating specks, bubbles).
# New parts: lofted swimmer bodies (goldfish, dolphin, shark) with fins, eyes, mouth, gill cover that opens on a hinge, gill arches with
# filaments, water-flow dots, glass aquarium with water, sand, stones and plants. Units: 1 = 10 cm, desk top z=0.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler
XD=os.path.dirname(os.path.abspath(__file__)); FD=os.path.join(XD,'..','fivesec')
_f=open(os.path.join(FD,'scenes.py')).read()
_h=_f.split("\n# ---------------- scenes ----------------")[0].replace("FD=os.path.dirname(os.path.abspath(__file__))","FD=%r"%FD)
exec(_h)
GLOSS_OK=GLOSS_OK+("glassT","waterT","fishS","finM","eyeW","eyeP","eyeH","gillR","flowB","bubM","dolS","shkS","jarG","liqB","gillF","sandU","plantU","sprayM","mouthD","cavity")
random.seed(17)
TV=float(os.environ.get("TV","-1"))
def ss2(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def wv(a,b,t): return a+(b-a)*t
# ---------------- materials ----------------
def ramp_mat(name,cols,rough=0.35,coat=0.6,sss=0.15,scales=0.0,axis="Z",lo=-0.5,hi=0.5,spots=0.0):
    """colour by height (Object coords): cols = [(pos,(r,g,b)),...]; optional fish-scale bump (voronoi edges) and dark spots"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; L=nt.links.new
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=0.08
    b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(1.0,0.6,0.35)
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=lo; mr.inputs[2].default_value=hi; L(sp.outputs[axis],mr.inputs[0])
    cr=nt.nodes.new("ShaderNodeValToRGB"); el=cr.color_ramp.elements
    el[0].position=cols[0][0]; el[0].color=(*cols[0][1],1); el[1].position=cols[-1][0]; el[1].color=(*cols[-1][1],1)
    for p,c in cols[1:-1]: e=el.new(p); e.color=(*c,1)
    L(mr.outputs[0],cr.inputs[0]); col=cr.outputs[0]
    if spots>0:
        nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=6.0; L(tc.outputs["Object"],nz.inputs[0])
        r2=nt.nodes.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position=0.55; r2.color_ramp.elements[1].position=0.62; L(nz.outputs["Fac"],r2.inputs[0])
        mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; L(r2.outputs[0],mx.inputs["Factor"]); L(col,mx.inputs[6]); mx.inputs[7].default_value=(1-spots,1-spots,1-spots,1); col=mx.outputs[2]
    L(col,b.inputs["Base Color"])
    if scales>0:   # overlapping scales: voronoi distance-to-edge, stretched along the body
        mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.0,1.6,1.6); L(tc.outputs["Object"],mp.inputs[0])
        vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature='DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value=scales; L(mp.outputs[0],vo.inputs["Vector"])
        bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.25; bp.inputs["Distance"].default_value=0.004; L(vo.outputs["Distance"],bp.inputs["Height"])
        nz2=nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value=180; L(tc.outputs["Object"],nz2.inputs[0])
        bp2=nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value=0.06; L(nz2.outputs["Fac"],bp2.inputs["Height"]); L(bp.outputs[0],bp2.inputs["Normal"])
        L(bp2.outputs[0],b.inputs["Normal"])
    return m
def fin_mat(name,col,edge=(1.0,0.85,0.6)):
    """thin translucent fin with darker rays (wave bands along the fin)"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; L=nt.links.new
    b.inputs["Roughness"].default_value=0.3; b.inputs["Subsurface Weight"].default_value=0.4; b.inputs["Subsurface Radius"].default_value=(1,0.6,0.3)
    b.inputs["Transmission Weight"].default_value=0.35; b.inputs["Coat Weight"].default_value=0.4
    tc=nt.nodes.new("ShaderNodeTexCoord"); wvn=nt.nodes.new("ShaderNodeTexWave"); wvn.wave_type='RINGS'; wvn.inputs["Scale"].default_value=6.0; wvn.inputs["Distortion"].default_value=1.5
    L(tc.outputs["Object"],wvn.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(*[c*0.75 for c in col],1); cr.color_ramp.elements[1].color=(*col,1); L(wvn.outputs["Fac"],cr.inputs[0])
    L(cr.outputs[0],b.inputs["Base Color"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.2; L(wvn.outputs["Fac"],bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"])
    return m
EYEW=pm("eyeW",(0.95,0.95,0.93),0.08,coat=1.0); EYEP=pm("eyeP",(0.01,0.01,0.012),0.05,coat=1.0); EYEI=pm("eyeI",(0.75,0.55,0.12),0.2,coat=1.0)
MOUTH=pm("mouthD",(0.18,0.03,0.04),0.4,sss=0.3)
GILLR=pm("gillR",(0.62,0.04,0.06),0.3,sss=0.6,sss_rad=(1,0.25,0.2),coat=0.5)
CAV=pm("cavity",(0.28,0.05,0.07),0.5,sss=0.3)
FLESH=pm("fleshP",(0.92,0.55,0.48),0.45,sss=0.4,sss_rad=(1,0.4,0.3))
FLOWB=pm("flowB",(0.30,0.62,1.0),0.15,coat=0.8,sss=0.3,sss_rad=(0.4,0.7,1.0))
O2B=pm("o2B",(0.15,0.45,1.0),0.15,coat=0.8)
CO2=pm("co2G",(0.42,0.42,0.45),0.4,coat=0.3)
BUB=pm("bubM",(0.97,0.99,1.0),0.0,trans=1.0,ior=1.33)
GOLD=ramp_mat("fishS",[(0.0,(1.0,0.72,0.40)),(0.30,(0.95,0.34,0.02)),(0.7,(0.85,0.20,0.0)),(1.0,(0.60,0.08,0.0))],rough=0.35,coat=0.35,sss=0.06,scales=26,lo=-0.19,hi=0.19)
GFIN=fin_mat("finM",(1.0,0.45,0.10))
DOLS=ramp_mat("dolS",[(0.0,(0.82,0.82,0.82)),(0.40,(0.55,0.58,0.62)),(0.52,(0.20,0.23,0.28)),(1.0,(0.10,0.12,0.15))],rough=0.3,coat=0.35,sss=0.05,lo=-0.16,hi=0.16)
SHKS=ramp_mat("shkS",[(0.0,(0.86,0.86,0.84)),(0.42,(0.78,0.78,0.76)),(0.50,(0.26,0.29,0.34)),(1.0,(0.14,0.16,0.20))],rough=0.45,coat=0.2,sss=0.05,lo=-0.15,hi=0.15,spots=0.06)
# ---------------- swimmer bodies ----------------
def interp(tab,t):
    for (a,va),(b,vb) in zip(tab[:-1],tab[1:]):
        if a<=t<=b: return va+(vb-va)*((t-a)/(b-a) if b>a else 0)
    return tab[-1][1]
def loft(name,Lx,hh,hw,zc,m,nx=72,nr=36,bend=0.0):
    """body along +x (tail t=0 at x=-Lx/2, nose t=1 at +Lx/2); ellipse rings half-height hh(t), half-width hw(t), centre z zc(t).
    bend swings the tail sideways (swimming wave)."""
    V=[];F=[]
    ts=[(i/(nx-1))**1.0 for i in range(nx)]
    for i,t in enumerate(ts):
        x=(t-0.5)*Lx; h=max(hh(t),1e-4); w=max(hw(t),1e-4); y0=bend*(1-t)**2*Lx*0.35
        for j in range(nr):
            a=2*math.pi*j/nr; V.append((x,y0+w*math.sin(a),zc(t)+h*math.cos(a)))
    for i in range(nx-1):
        for j in range(nr):
            a=i*nr+j; b=i*nr+(j+1)%nr; F.append((a,b,b+nr,a+nr))
    V.append(((ts[0]-0.5)*Lx-0.002,bend*Lx*0.35,zc(0))); V.append(((ts[-1]-0.5)*Lx+0.002,0,zc(1)))
    t0=len(V)-2; t1=len(V)-1
    for j in range(nr): F.append((t0,(j+1)%nr,j)); F.append((t1,(nx-1)*nr+j,(nx-1)*nr+(j+1)%nr))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    s=o.modifiers.new("s","SUBSURF"); s.levels=1; s.render_levels=2
    return o
def fin(name,pts,m,th=0.012,root=None,loc=(0,0,0),rot=(0,0,0),plane="XZ",curl=0.0):
    """flat fin from a 2D outline (in the given plane), thin solidify, slight curl"""
    bm=bmesh.new()
    vs=[bm.verts.new((p[0],0,p[1]) if plane=="XZ" else (p[0],p[1],0)) for p in pts]
    bm.faces.new(vs); bmesh.ops.triangulate(bm,faces=bm.faces[:])
    for _ in range(2): bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
    if curl:
        for v in bm.verts:
            if plane=="XZ": v.co.y+=curl*(v.co.x**2)
            else: v.co.z+=curl*(v.co.x**2)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    o.modifiers.new("t","SOLIDIFY").thickness=th; sd=o.modifiers.new("s","SUBSURF"); sd.levels=1; sd.render_levels=2
    o.location=loc; o.rotation_euler=rot
    if root: o.parent=root
    return o
def eye(root,p,r,look=(0,0),side=-1,name="e"):
    """white ball + golden iris + black pupil + highlight, set into the head (half buried)"""
    child=lambda o: (setattr(o,"parent",root),o)[1]
    child(sph(p,(r,r,r),EYEW,24))
    n=Vector((look[0]*0.4,side*1.0,look[1]*0.4)).normalized()
    child(sph(tuple(Vector(p)+n*r*0.40),(r*0.86,r*0.86,r*0.86),EYEI,24))
    child(sph(tuple(Vector(p)+n*r*0.58),(r*0.64,r*0.64,r*0.64),EYEP,24))
    h=Vector(p)+n*r*0.98+Vector((0.25*r,0,0.3*r)); child(sph(tuple(h),(r*0.13,)*3,pm("eyeH",(1,1,1),0.05,emit=(1,1,1),es=0.5),10))
GT=[(0,0.08),(0.06,0.06),(0.14,0.085),(0.3,0.2),(0.5,0.30),(0.68,0.30),(0.82,0.25),(0.93,0.16),(0.985,0.08),(1.0,0.0)]
def goldfish(name,loc,rz=0.0,s=1.0,mouth=0.0,gill=0.0,look=(0,0),bend=0.0,cut=0.0,hole=False,fins=1.0,tailw=0.0):
    """chubby goldfish, length 1.0*s, nose +x. mouth 0..1 opens the lips; gill 0..1 swings the gill cover open (hinge at its front);
    hole=True cuts the gill opening so the red gills show; cut=1 removes the near (-y) half of the head to show the water path."""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,0,rz); root.scale=(s,s,s)
    hh=lambda t: interp(GT,t)*0.62; hw=lambda t: interp(GT,t)*0.36; zc=lambda t: 0.02*math.sin(math.pi*t)
    b=loft(name+"B",1.0,hh,hw,zc,GOLD,bend=bend); b.parent=root
    tw=math.sin(tailw)*0.25
    # caudal fin: two soft lobes; dorsal, pectoral, pelvic, anal fins
    fin(name+"tail",[(0,0),(-0.18,0.24),(-0.36,0.30),(-0.34,0.12),(-0.22,0.0),(-0.34,-0.12),(-0.36,-0.28),(-0.18,-0.22)],GFIN,th=0.004,root=root,loc=(-0.47,bend*0.35,0.0),rot=(0,0,tw),curl=0.15)
    if fins>0:
        fin(name+"dor",[(0,0),(0.06,0.14),(-0.06,0.19),(-0.22,0.12),(-0.26,0.0)],GFIN,th=0.004,root=root,loc=(0.10,0,0.16),curl=0.4)
        for sd in (-1,1):
            fin(name+"pec%d"%sd,[(0,0),(-0.05,-0.12),(-0.16,-0.12),(-0.12,-0.03)],GFIN,th=0.008,root=root,loc=(0.18,sd*0.09,-0.07),rot=(sd*0.5,0,sd*0.5+0.25*math.sin(tailw*2)))
            fin(name+"pel%d"%sd,[(0,0),(-0.04,-0.10),(-0.12,-0.09),(-0.08,0.0)],GFIN,th=0.008,root=root,loc=(-0.02,sd*0.05,-0.14),rot=(sd*0.3,0,0))
        fin(name+"anal",[(0,0),(-0.05,-0.09),(-0.13,-0.07),(-0.14,0.0)],GFIN,th=0.008,root=root,loc=(-0.20,0,-0.10))
    # eyes
    for sd in (-1,1):
        if not (cut>0 and sd<0): eye(root,(0.33,sd*0.058,0.055),0.04,look=look,side=sd)
    # mouth: lip ring at the nose that opens into a dark hole
    mo=0.012+0.035*mouth
    lip=lathe_m(name+"lip",[(0.0,mo),(0.01,mo+0.018),(0.03,mo+0.02),(0.04,mo+0.008)],GOLD,ax='X',seg=32); lip.parent=root; lip.location=(0.49,0,0.0); lip.scale=(1,1.0,0.8)
    hol=sph((0.495,0,0.0),(0.02,mo*0.9,mo*0.75),MOUTH,16); hol.parent=root
    # gill cover: a shell copied from the body surface behind the eye, near (-y) side, hinged at its front edge
    def gill_cover(sd):
        nx_,nr_=14,12; V=[];Fc=[]
        for i in range(nx_):
            t=0.62+0.10*i/(nx_-1)
            for j in range(nr_):
                a=math.radians(-48+96*j/(nr_-1)); x=(t-0.5)-0.03*(1-math.cos(math.radians(-48+96*j/(nr_-1))*1.6))
                fr=1.0-i/(nx_-1); V.append((x,sd*(hw(t)*math.cos(a)+0.001+0.006*fr),zc(t)+hh(t)*math.sin(a)*0.88))
        for i in range(nx_-1):
            for j in range(nr_-1):
                a=i*nr_+j; Fc.append((a,a+1,a+nr_+1,a+nr_) if sd<0 else (a,a+nr_,a+nr_+1,a+1))
        me=bpy.data.meshes.new(name+"op%d"%sd); me.from_pydata(V,[],Fc); me.update()
        for p in me.polygons: p.use_smooth=True
        o=bpy.data.objects.new(name+"op%d"%sd,me); bpy.context.collection.objects.link(o); me.materials.append(GOLD)
        o.modifiers.new("t","SOLIDIFY").thickness=0.006; ss=o.modifiers.new("s","SUBSURF"); ss.levels=1; ss.render_levels=2
        hx=0.72-0.5; hy=sd*hw(0.72)
        h=bpy.data.objects.new(name+"hinge%d"%sd,None); bpy.context.collection.objects.link(h); h.parent=root; h.location=(hx,hy,0)
        o.parent=h; o.location=(-hx,-hy,0); h.rotation_euler=(0,0,-sd*math.radians(38)*gill)
        # rim: a darker edge line where the cover ends
        return o
    for sd in (-1,1): gill_cover(sd)
    if hole or cut>0:
        bpy.context.view_layer.update()
    if hole:   # opening under the near cover: dark chamber + red gill arches with filaments
        ctr=bpy.data.objects.new(name+"gc",None); bpy.context.collection.objects.link(ctr); ctr.parent=root
        cutter=sph((0.17,-0.13,0.0),(0.085,0.08,0.13),CAV,24); cutter.parent=root; cutter.hide_render=True; cutter.display_type='WIRE'
        bo=b.modifiers.new("hole","BOOLEAN"); bo.operation='DIFFERENCE'; bo.object=cutter; bo.solver='EXACT'
        b.modifiers.move(len(b.modifiers)-1,0)
        cv=sph((0.17,-0.06,0.0),(0.075,0.05,0.12),CAV,20); cv.parent=root
        gills(root,(0.17,-0.085,0.0),k=0.12)
    if cut>0:   # remove the near half of the head so the water path inside shows
        c=box(name+"cutB",(0.22,-0.25,0.0),(0.6,0.5,0.8),FLESH,0.0); c.parent=root; c.hide_render=True; c.display_type='WIRE'
        for ob in [b]+[o for o in root.children_recursive if o.name.startswith(name+"op-1") or o.name.startswith(name+"lip")]:
            bo=ob.modifiers.new("cut","BOOLEAN"); bo.operation='DIFFERENCE'; bo.object=c; bo.solver='EXACT'; ob.modifiers.move(len(ob.modifiers)-1,0)
        # inside: mouth channel (dark) running back to the gill chamber, flesh around it
        tube(name+"chan",[(0.46,0.045,0.0),(0.36,0.045,0.0),(0.24,0.045,-0.01),(0.17,0.045,0.0)],0.042,CAV,parent=root)
        gills(root,(0.17,-0.02,0.0),k=0.12)
    return root
def gills(root,c,k=0.12,n=4,fil=16):
    """n red gill arches (curved bars) each with a comb of filaments, inside the chamber"""
    for i in range(n):
        x=c[0]+(i-(n-1)/2)*k*0.22
        pts=[(x+0.01*math.sin(a),c[1],c[2]+k*0.9*math.cos(a)) for a in [math.radians(v) for v in (-150,-120,-90,-60,-30,0,30)]]
        pts=[(x,c[1],c[2]+k*math.sin(math.radians(v))) for v in (-70,-45,-20,0,20,45,70)]
        tube(root.name+"arch%d"%i,pts,k*0.06,pm("archP",(0.92,0.72,0.70),0.4,sss=0.3),parent=root)
        for j in range(fil):
            v=math.radians(-65+130*j/(fil-1)); z=c[2]+k*math.sin(v)
            f=box(root.name+"fil%d_%d"%(i,j),(x-0.025*k/0.12,c[1]-0.004,z),(0.05*k/0.12,0.012,0.010*k/0.12),GILLR,0.003,rot=(0,v*0.3,0)); f.parent=root
# ---------------- bigger swimmers ----------------
DT=[(0,0.05),(0.08,0.05),(0.2,0.12),(0.45,0.21),(0.62,0.22),(0.8,0.17),(0.9,0.12),(0.94,0.07),(0.985,0.045),(1.0,0.0)]
def dolphin(name,loc,rot=(0,0,0),s=1.0,bend=0.0):
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=rot; root.scale=(s,s,s)
    hh=lambda t: interp(DT,t)*0.78; hw=lambda t: interp(DT,t)*0.62
    zc=lambda t: 0.03*math.sin(math.pi*t) - (0.035 if t>0.93 else 0.0)*((t-0.93)/0.07)
    b=loft(name+"B",2.0,hh,hw,zc,DOLS,bend=bend); b.parent=root
    FM=DOLS
    fin(name+"dor",[(0,0),(-0.05,0.20),(-0.14,0.30),(-0.12,0.18),(-0.30,0.0)],FM,th=0.02,root=root,loc=(0.05,0,0.15))
    for sd in (-1,1): fin(name+"flp%d"%sd,[(0,0),(-0.08,-0.10),(-0.24,-0.20),(-0.16,-0.06)],FM,th=0.02,root=root,loc=(0.45,sd*0.12,-0.08),rot=(sd*0.9,0,0))
    fin(name+"fl",[(0,0),(-0.12,0.22),(-0.22,0.26),(-0.16,0.05),(-0.16,-0.05),(-0.22,-0.26),(-0.12,-0.22)],FM,th=0.02,root=root,loc=(-0.98,bend*0.7,0.0),plane="XY")
    for sd in (-1,1): eye(root,(0.72,sd*0.105,0.02),0.022,side=sd)
    # blowhole on top of the head
    sph((0.55,0,0.17),(0.03,0.02,0.012),pm("bh",(0.08,0.08,0.09),0.5),12).parent=root
    return root
ST=[(0,0.03),(0.06,0.04),(0.2,0.09),(0.42,0.17),(0.6,0.19),(0.78,0.16),(0.9,0.10),(0.97,0.05),(1.0,0.0)]
def shark(name,loc,rot=(0,0,0),s=1.0,bend=0.0,tailw=0.0):
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=rot; root.scale=(s,s,s)
    hh=lambda t: interp(ST,t)*0.85; hw=lambda t: interp(ST,t)*0.7; zc=lambda t: 0.02*math.sin(math.pi*t)+(0.03*(t-0.85)/0.15 if t>0.85 else 0)
    b=loft(name+"B",2.6,hh,hw,zc,SHKS,bend=bend); b.parent=root
    fin(name+"dor",[(0,0),(-0.10,0.34),(-0.22,0.36),(-0.20,0.22),(-0.36,0.0)],SHKS,th=0.025,root=root,loc=(0.2,0,0.18))
    fin(name+"tail",[(0,0),(-0.22,0.46),(-0.30,0.48),(-0.18,0.10),(-0.22,-0.24),(-0.14,-0.22),(0,-0.02)],SHKS,th=0.02,root=root,loc=(-1.28,bend*0.9,0.0),rot=(0,0,math.sin(tailw)*0.3))
    for sd in (-1,1):
        fin(name+"pec%d"%sd,[(0,0),(-0.10,-0.06),(-0.40,-0.24),(-0.26,-0.02)],SHKS,th=0.02,root=root,loc=(0.45,sd*0.16,-0.10),rot=(sd*0.5,0,0))
        eye(root,(0.98,sd*0.10,0.06),0.022,side=sd)
        for k in range(5):   # five gill slits on each side
            x=0.68-0.07*k; sl=box(name+"sl%d%d"%(sd,k),(x,sd*(hw(0.5+x/2.6)+0.002),-0.01),(0.012,0.006,0.17-0.012*k),pm("slit",(0.15,0.13,0.14),0.5),0.005,rot=(0,0.12,0)); sl.parent=root
    # a soft smile line under the snout
    tube(name+"m",[(1.08,-0.06,-0.08),(1.12,0,-0.095),(1.08,0.06,-0.08)],0.008,pm("smile",(0.25,0.18,0.18),0.5),parent=root)
    return root
# ---------------- sets ----------------
def aquarium(c=(0,0,0),w=6.0,d=3.0,h=3.6,lvl=0.9):
    """glass tank on the desk: thin glass walls with a dark rim, water to lvl*h, sand bed, stones and two plants"""
    G=pm("glassT",(0.95,0.98,1.0),0.02,trans=1.0,ior=1.5); RIM=pm("rimK",(0.05,0.05,0.06),0.35)
    cx,cy,cz=c; th=0.03
    for (px,py,sx,sy) in ((0,-d/2,w,th),(0,d/2,w,th),(-w/2,0,th,d),(w/2,0,th,d)):
        box("gw%.1f%.1f"%(px,py),(cx+px,cy+py,cz+h/2),(sx,sy,h),G,0.005)
    box("gb",(cx,cy,cz+0.03),(w,d,0.06),G,0.005)
    for z in (0.02,h):
        for (px,py,sx,sy) in ((0,-d/2,w+0.06,0.07),(0,d/2,w+0.06,0.07),(-w/2,0,0.07,d),(w/2,0,0.07,d)):
            box("rim%.2f%.1f%.1f"%(z,px,py),(cx+px,cy+py,cz+z),(sx,sy,0.08),RIM,0.01)
    WAT=bpy.data.materials.new("waterT"); WAT.use_nodes=True; nt=WAT.node_tree; bb=nt.nodes["Principled BSDF"]
    bb.inputs["Base Color"].default_value=(0.86,0.96,1.0,1); bb.inputs["Transmission Weight"].default_value=1.0; bb.inputs["IOR"].default_value=1.33; bb.inputs["Roughness"].default_value=0.0
    vol=nt.nodes.new("ShaderNodeVolumeAbsorption"); vol.inputs["Color"].default_value=(0.55,0.86,0.92,1); vol.inputs["Density"].default_value=0.006
    nt.links.new(vol.outputs[0],nt.nodes["Material Output"].inputs["Volume"])
    l=light('AREA',(cx,cy,cz+h-0.15),900,(1.0,0.97,0.9),size=min(w,d)*0.8); aim(l,(cx,cy,cz))   # the tank lamp under the lid
    wl=box("water",(cx,cy,cz+0.06+(lvl*h-0.06)/2),(w-0.08,d-0.08,lvl*h-0.06),WAT,0.0)
    SAND=ramp_mat("sandM",[(0,(0.86,0.74,0.52)),(1,(0.95,0.86,0.66))],rough=0.9,coat=0.0,sss=0.0,scales=0)
    sbm=bmesh.new(); bmesh.ops.create_grid(sbm,x_segments=60,y_segments=30,size=1.0)
    for v in sbm.verts: v.co.x*=(w-0.1)/2; v.co.y*=(d-0.1)/2; v.co.z=0.12+0.06*math.sin(v.co.x*2.1)*math.cos(v.co.y*3.0)+0.03*random.random()
    me=bpy.data.meshes.new("sand"); sbm.to_mesh(me); sbm.free(); so=bpy.data.objects.new("sand",me); bpy.context.collection.objects.link(so); so.location=(cx,cy,cz); me.materials.append(SAND)
    so.modifiers.new("t","SOLIDIFY").thickness=0.1
    rr=random.Random(5); ST_=pm("stoneM",(0.42,0.40,0.38),0.7,bumps=(('noise',40,0.3,None),))
    for k in range(14):
        sx=rr.uniform(0.1,0.28); sph((cx+rr.uniform(-w/2+0.3,w/2-0.3),cy+rr.uniform(-d/2+0.3,d/2-0.3),cz+0.14),(sx,sx*0.8,sx*0.55),ST_,16)
    PL=pm("plantG",(0.16,0.48,0.18),0.45,sss=0.3,sss_rad=(0.3,1,0.3))
    for k,(px,py) in enumerate(((-w/2+0.7,d/2-0.6),(w/2-0.8,d/2-0.5),(-w/2+1.4,d/2-0.4))):
        for j in range(7):
            a=j*0.9; hgt=1.4+0.6*rr.random(); pts=[(cx+px+0.08*math.cos(a)+0.12*math.sin(q*1.7+a)*q,cy+py+0.08*math.sin(a),cz+0.15+hgt*q) for q in (0,0.25,0.5,0.75,1.0)]
            tube("leaf%d%d"%(k,j),pts,0.045,PL,taper=[1,0.9,0.75,0.5,0.15])
    return wl
def underwater(k=1.0,deep=False,floor=True):
    """close-ups happen inside the aquarium: sand floor, plants and stones behind (out of focus), blue-green water light"""
    d=bpy.data.objects.get('dome')
    if d: d.hide_render=True
    W_=S.world; nt=W_.node_tree; nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputWorld"); bg=nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value=((0.010,0.055,0.075,1) if deep else (0.03,0.17,0.19,1)); bg.inputs[1].default_value=1.0; nt.links.new(bg.outputs[0],out.inputs[0])
    l=light('AREA',(-2.0,-1.5,4.5),340*k,(1.0,0.96,0.86),size=2.5); aim(l,(0,0,0))      # sun from above through the water
    l=light('AREA',(2.6,-2.4,0.6),150*k,(0.6,0.85,1.0),size=2.0); aim(l,(0,0,0))        # cool fill
    l=light('AREA',(0.5,3.0,1.6),320*k,(0.75,0.95,1.0),size=1.5); aim(l,(0,0,0))        # rim
    if not floor: return
    SAND=pm("sandU",(0.50,0.40,0.26),0.9,bumps=(('noise',60,0.4,None),))
    sbm=bmesh.new(); bmesh.ops.create_grid(sbm,x_segments=80,y_segments=60,size=1.0)
    for v in sbm.verts: v.co.x*=7; v.co.y=v.co.y*5+2.5; v.co.z=-1.0+0.05*math.sin(v.co.x*1.7)*math.cos(v.co.y*2.2)+0.02*random.random()
    me=bpy.data.meshes.new("sandU"); sbm.to_mesh(me); sbm.free(); so=bpy.data.objects.new("sandU",me); bpy.context.collection.objects.link(so); me.materials.append(SAND)
    for p in me.polygons: p.use_smooth=True
    rr=random.Random(5); ST_=pm("stoneU",(0.42,0.40,0.38),0.7,bumps=(('noise',40,0.3,None),)); PL=pm("plantU",(0.14,0.46,0.16),0.45,sss=0.3,sss_rad=(0.3,1,0.3))
    for kk in range(12):
        sx=rr.uniform(0.1,0.3); sph((rr.uniform(-4,4),rr.uniform(0.6,4.5),-0.98),(sx,sx*0.8,sx*0.55),ST_,16)
    for kk,(px,py) in enumerate(((-2.2,2.6),(1.8,3.2),(-0.4,4.2),(3.0,1.8),(-3.4,1.5))):
        for j in range(8):
            a=j*0.8; hgt=1.8+0.8*rr.random(); pts=[(px+0.1*math.cos(a)+0.15*math.sin(q*1.7+a)*q,py+0.1*math.sin(a),-1.0+hgt*q) for q in (0,0.25,0.5,0.75,1.0)]
            tube("lfu%d%d"%(kk,j),pts,0.05,PL,taper=[1,0.9,0.75,0.5,0.15])
    SP_=pm("speck",(0.85,0.92,0.95),0.5)
    for i in range(50):
        p=(rr.uniform(-3,3),rr.uniform(0.5,4),rr.uniform(-0.8,2.5)); s_=0.005+0.008*rr.random(); sph(p,(s_,s_,s_),SP_,6)
def bubbles(c,n,u,spread=0.2,h=1.5,s=0.03,seed=1):
    rr=random.Random(seed)
    for i in range(n):
        f=(u*0.9+i/n)%1.0; p=(c[0]+rr.uniform(-spread,spread)+0.04*math.sin(f*12+i),c[1]+rr.uniform(-spread,spread),c[2]+h*f); r=s*(0.6+0.8*rr.random())*(0.7+0.5*f)
        sph(p,(r,r,r),BUB,12)
def flow_dots(path,u,n=14,r=0.025,m=FLOWB,speed=1.0,phase=0.0):
    pts=[Vector(p) for p in path]
    seg=[(a,b,(b-a).length) for a,b in zip(pts[:-1],pts[1:])]; Ltot=sum(s[2] for s in seg)
    for i in range(n):
        f=(u*speed+i/n+phase)%1.0; T_=f*Ltot
        for a,b,l in seg:
            if T_<=l: p=a+(b-a)*(T_/l); break
            T_-=l
        sph(tuple(p),(r,r*0.85,r*0.85),m,12)
def arrow3(p0,p1,m=FLOWB,r=0.02):
    p0=Vector(p0); p1=Vector(p1); d=(p1-p0); L_=d.length; dn=d.normalized()
    tube("ar",[tuple(p0),tuple(p0+dn*L_*0.7)],r,m)
    cone=lathe_m("arh",[(0,r*2.6),(L_*0.3,0.0)],m,seg=24); cone.location=tuple(p0+dn*L_*0.7)
    cone.rotation_euler=Vector((0,0,1)).rotation_difference(dn).to_euler()
def jar(name,loc,fill,col=(0.25,0.55,1.0),h=1.4,r=0.42):
    G=bpy.data.materials.get("jarG") or pm("jarG",(0.96,0.99,1.0),0.02,trans=1.0,ior=1.45)
    jg=lathe_m(name+"g",[(0,0.0),(0,r),(h,r),(h,r-0.025),(0.035,r-0.025),(0.035,0.0)],G,loc=loc,seg=64)   # one closed glass solid: wall + base
    jg.modifiers.new("e","EDGE_SPLIT").split_angle=math.radians(30)
    if fill>0.01:
        L=pm("liqB",col,0.25)
        jl=lathe_m(name+"l",[(0.04,0.0),(0.04,r-0.03),(0.04+(h-0.1)*fill,r-0.03),(0.04+(h-0.1)*fill,0.0)],L,loc=loc,seg=48)
        jl.modifiers.new("e","EDGE_SPLIT").split_angle=math.radians(30)
def toy_person(loc,s=1.0,mouth=0.4):
    """small cute toy figure (wooden peg doll style): body, head, face, breathing out a little air puff"""
    SK=pm("toySk",(0.92,0.70,0.55),0.4,sss=0.3); SH=pm("toyB",(0.20,0.45,0.85),0.45,coat=0.3)
    x,y,z=loc
    lathe_m("tpb",[(0,0.0),(0,0.22*s),(0.5*s,0.20*s),(0.62*s,0.12*s),(0.66*s,0.0)],SH,loc=(x,y,z),seg=40)
    sph((x,y,z+0.86*s),(0.21*s,0.2*s,0.22*s),SK,28)
    for sd in (-1,1):
        sph((x+sd*0.07*s,y-0.18*s,z+0.9*s),(0.025*s,0.012*s,0.03*s),EYEP,10)
    sph((x,y-0.195*s,z+0.79*s),(0.03*s,0.01*s,0.012*s+0.02*s*mouth),MOUTH,10)
# ---------------- scenes ----------------
SPF=0.7      # goldfish size on the close-up sets
if SCN==1:      # wide: the aquarium on the desk, the goldfish swims to the glass and looks at us: "a fish can drown"
    desk(w=40,dd=26); lights(1.1); desk_props(cx=-5.5,cy=1.5,skip=('book',))
    aquarium((0,0.6,0)); x=wv(-1.6,0.6,eo(U))
    goldfish("gf",(x,-0.6,1.7),rz=math.radians(wv(0,-25,eo(U))),s=1.5,mouth=0.5+0.5*math.sin(U*14),bend=0.18*math.sin(U*16),tailw=U*16,look=(0.4,0.1))
    bubbles((x+0.45,0.0,1.8),10,U*2,spread=0.05,h=1.4,s=0.025)
    bubbles((1.8,1.2,0.2),14,U*1.5,spread=0.15,h=3.0,s=0.04,seed=4)
    cp=lerp((1.0,-7.4,2.4),(0.6,-5.2,2.0),eo(U)); camera(cp,(0.3,0.0,1.7),lens=32,fstop=6)
elif SCN==2:    # close: the fish faces us and breathes, "how does it breathe there?"
    underwater(); gf=goldfish("gf",(0,0,0),rz=math.radians(-62),s=1.0,mouth=0.5+0.5*math.sin(U*22),gill=0.25+0.25*math.sin(U*22+1.6),bend=0.05*math.sin(U*14),tailw=U*14,look=(0.6,0.0))
    bubbles((0.3,-0.5,0.08),6,U*2.2,spread=0.03,h=1.5,s=0.02)
    cp=lerp((0.9,-1.9,0.35),(0.7,-1.55,0.25),eo(U)); camera(cp,(0.12,-0.1,0.02),lens=45,fstop=3.2)
elif SCN==3:    # side macro behind the eye: the small covers on both sides of the head (a second fish shows the far side)
    underwater(); goldfish("gf",(0,0,0),rz=0.0,s=1.0,mouth=0.4+0.4*math.sin(U*20),gill=0.15+0.15*math.sin(U*20+1.6),bend=0.04*math.sin(U*12),tailw=U*12,look=(0.3,0))
    goldfish("gf2",(-0.7,1.4,0.25),rz=math.radians(180),s=0.9,mouth=0.4,gill=0.2,bend=0.08*math.sin(U*10+1),tailw=U*10+1)
    cp=lerp((0.55,-1.25,0.32),(0.20,-0.95,0.12),eo(U)); camera(cp,(0.12,0,0.0),lens=50,fstop=3.0)
elif SCN==4:    # "and under them? the gills": the cover swings open, red gills show
    underwater(); op=ss2((U-0.1)/0.45)
    goldfish("gf",(0,0,0),rz=0.0,s=1.0,mouth=0.3,gill=op,hole=True,bend=0.02*math.sin(U*8),tailw=U*8)
    cp=lerp((0.32,-0.80,0.18),(0.22,-0.60,0.06),eo(U)); camera(cp,(0.18,-0.05,0.0),lens=55,fstop=2.8)
elif SCN==5:    # the pump, from the front: mouth opens, water goes in
    underwater(); ph=U*4.0; mo=0.5+0.5*math.sin(ph*2*math.pi); gl=0.5-0.5*math.sin(ph*2*math.pi)
    goldfish("gf",(0,0,0),rz=math.radians(-30),s=1.0,mouth=mo,gill=gl,bend=0.03*math.sin(U*10),tailw=U*10,look=(0.5,0.1))
    bpy.context.view_layer.update(); R_=bpy.data.objects["gf"].matrix_world
    nose=R_@Vector((0.62,0,0)); inn=R_@Vector((0.40,0,0))
    flow_dots([tuple(nose+Vector((0.45,-0.25,0.05))),tuple(nose),tuple(inn)],U*2.5,n=10,r=0.022)
    cp=lerp((1.25,-1.15,0.35),(0.95,-0.95,0.22),eo(U)); camera(cp,(0.3,-0.1,0.0),lens=42,fstop=3.0)
elif SCN==6:    # the pump, cut open: water in at the mouth, through the gills, out under the cover. like a pump, all the time
    underwater(); ph=U*3.0; mo=0.5+0.5*math.sin(ph*2*math.pi); gl=0.5-0.5*math.sin(ph*2*math.pi)
    goldfish("gf",(0,0,0),rz=0.0,s=1.0,mouth=mo,gill=gl,cut=1.0,bend=0.0,tailw=U*6,fins=1.0)
    path=[(0.85,-0.02,0.02),(0.5,-0.02,0.0),(0.30,-0.02,-0.01),(0.18,-0.03,0.0),(0.12,-0.16,0.0),(-0.05,-0.30,0.02)]
    flow_dots(path,U*3.0,n=22,r=0.02)
    cp=lerp((0.35,-1.35,0.45),(0.25,-1.05,0.28),eo(U)); camera(cp,(0.22,0,0.0),lens=42,fstop=4.0)
elif SCN in (7,8):    # macro on one gill arch: a comb of red filaments full of thin blood tubes, like a sieve; oxygen caught, waste out
    underwater(0.9,deep=True,floor=False)
    root=bpy.data.objects.new("gr",None); bpy.context.collection.objects.link(root)
    k=1.0; ARCH=pm("archP",(0.92,0.72,0.70),0.4,sss=0.3)
    pts=[(0.0,0,0.9*math.sin(math.radians(v))) for v in (-70,-45,-20,0,20,45,70)]
    tube("arch",pts,0.07,ARCH)
    VES=pm("vesR2",(0.75,0.02,0.04),0.25,sss=0.5,coat=0.5); VESB=pm("vesB2",(0.22,0.10,0.50),0.3,sss=0.4)
    tube("ves_a",[(0.03,-0.05,z) for z in (-0.85,-0.4,0,0.4,0.85)],0.025,VES); tube("ves_v",[(-0.03,-0.05,z) for z in (-0.85,-0.4,0,0.4,0.85)],0.022,VESB)
    GF=bpy.data.materials.new("gillF"); GF.use_nodes=True; nt=GF.node_tree; bb=nt.nodes["Principled BSDF"]; Lk=nt.links.new
    bb.inputs["Base Color"].default_value=(0.78,0.05,0.07,1); bb.inputs["Roughness"].default_value=0.3; bb.inputs["Subsurface Weight"].default_value=0.6
    bb.inputs["Subsurface Radius"].default_value=(1,0.2,0.15); bb.inputs["Coat Weight"].default_value=0.6
    tc=nt.nodes.new("ShaderNodeTexCoord"); wv_=nt.nodes.new("ShaderNodeTexWave"); wv_.inputs["Scale"].default_value=60; wv_.bands_direction='X'
    Lk(tc.outputs["Object"],wv_.inputs["Vector"]); bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.6; Lk(wv_.outputs["Fac"],bp.inputs["Height"]); Lk(bp.outputs[0],bb.inputs["Normal"])
    for row,yy in ((0,-0.02),(1,0.04)):
        for j in range(26):
            v=math.radians(-64+128*j/25+row*2.5); z=0.9*math.sin(v); ln=0.8+0.12*math.sin(j*1.3)
            dz=0.05*math.sin(v)
            pts=[(-0.04,yy,z),(-0.04-0.33*ln,yy-0.03*row,z+dz*0.5),(-0.04-0.66*ln,yy-0.05*row,z+dz),(-0.04-ln,yy-0.06*row,z+dz*1.6)]
            tube("fil%d_%d"%(row,j),pts,0.034,GF,taper=[1.0,0.9,0.7,0.25])
    o2_in=(SCN==8) or U>0.45
    rr=random.Random(3)
    for i in range(26):   # water drifting in from the left with blue oxygen dots; at the comb they turn red and vanish into it
        f=((U*1.3 if SCN==8 else U*0.8)+i/26)%1.0; z=rr.uniform(-0.8,0.8); x=wv(-1.4,-0.2,f); col=O2B if f<0.75 else VES
        if o2_in: sph((x,-0.12,z),(0.03*(1.0-0.6*max(0,f-0.75)/0.25),)*3,col,12)
        else: sph((x,-0.12,z),(0.028,)*3,FLOWB,12)
    if SCN==8:
        for i in range(14):   # grey waste leaving to the right with the water
            f=(U*1.1+i/14)%1.0; z=rr.uniform(-0.8,0.8); sph((wv(0.1,1.2,f),-0.12,z),(0.026,)*3,CO2,12)
    cp=lerp((-1.0,-3.4,0.6),(-0.6,-2.8,0.35),eo(U)) if SCN==7 else lerp((-0.2,-2.3,-0.2),(-0.4,-2.0,0.0),eo(U))
    camera(cp,(-0.45,0,0.0),lens=40,fstop=5.0)
elif SCN==9:    # fish takes out over 80% of the oxygen, we only about a quarter: two jars filling on the desk
    desk(); lights(); desk_props(skip=('mug','book'))
    a=ss2(U/0.45); b=ss2((U-0.5)/0.35)
    jar("jf",(-0.75,0,0),0.80*a); jar("jp",(0.75,0,0),0.25*b)
    goldfish("gfm",(-0.75,-0.75,0.2),rz=math.radians(-20),s=0.45,mouth=0.5+0.5*math.sin(U*20),bend=0.1*math.sin(U*14),tailw=U*14)
    box("stand",(-0.75,-0.75,0.05),(0.3,0.2,0.1),pm("standW",(0.55,0.35,0.2),0.5),0.02)
    toy_person((0.75,-0.75,0),s=0.55,mouth=b)
    if a>0.9: digits("80",(-0.75,-0.2,1.75),0.32,rot=(math.radians(80),0,0),es=1.2)
    if b>0.9: digits("25",(0.75,-0.2,1.75),0.32,rot=(math.radians(80),0,0),es=1.2)
    cp=lerp((-0.4,-4.6,1.8),(0.3,-4.1,1.6),eo(U)); camera(cp,(0,0,0.95),lens=34,fstop=6)
elif SCN==10:   # dolphins and whales live in the sea and come up to breathe: the dolphin breaks the surface in the tank, spray from its blowhole
    desk(w=40,dd=26); lights(1.1)
    aquarium((0,0.6,0),w=7.0,d=3.0,h=3.6,lvl=0.8)
    up=ss2(U/0.55); z=wv(1.0,2.75,up)
    dolphin("dl",(wv(-1.3,0.2,U),0.0,z),rot=(0,math.radians(wv(-28,-6,up)),0),s=1.3,bend=0.06*math.sin(U*12))
    if U>0.5:
        bpy.context.view_layer.update(); bh=bpy.data.objects["dl"].matrix_world@Vector((0.55,0,0.19))
        rr=random.Random(4); SPR=pm("sprayM",(0.95,0.98,1.0),0.05,trans=0.8,ior=1.33)
        for i in range(40):
            f=((U-0.5)*2.2+i/40)%1.0; sph((bh.x+rr.uniform(-0.05,0.05)+0.25*f*rr.uniform(-1,1),bh.y+rr.uniform(-0.05,0.05)+0.2*f*rr.uniform(-1,1),bh.z+1.1*f-0.5*f*f),(0.02+0.02*rr.random(),)*3,SPR,8)
    cp=lerp((0.8,-7.2,2.9),(0.4,-5.6,3.0),eo(U)); camera(cp,(0.1,0.3,2.5),lens=30,fstop=6)
elif SCN in (11,12):   # sharks: water only flows through the gills while they swim. stop -> no water -> they drown, in the water
    underwater(1.0,deep=(SCN==12))
    if SCN==11:
        x=wv(-0.8,0.6,U); shark("sk",(x,0.6,0.0),rot=(0,0,math.radians(-8)),s=0.8,bend=0.12*math.sin(U*14),tailw=U*14)
        bpy.context.view_layer.update(); R_=bpy.data.objects["sk"].matrix_world
        flow_dots([tuple(R_@Vector((1.25,0,-0.05))+Vector((0.4,0,0))),tuple(R_@Vector((1.05,-0.05,-0.05))),tuple(R_@Vector((0.6,-0.22,0.0))),tuple(R_@Vector((0.2,-0.45,0.0)))],U*2.4,n=14,r=0.03)
        cp=lerp((1.6,-3.6,0.6),(1.4,-3.0,0.4),eo(U)); camera(cp,(x+0.5,0.6,0.0),lens=36,fstop=4.0)
    else:
        sink=ss2((U-0.25)/0.75); stop=1-ss2(U/0.3)
        shark("sk",(0.4,0.6,-1.4*sink),rot=(math.radians(8*sink),math.radians(10*sink),math.radians(-8)),s=0.8,bend=0.12*stop*math.sin(U*10),tailw=U*10*stop)
        bubbles((1.3,0.4,-1.4*sink+0.1),6,U*1.5,spread=0.05,h=1.2,s=0.025,seed=7)
        cp=lerp((1.3,-3.3,0.5),(1.2,-3.6,-0.2),eo(U)); camera(cp,(0.9,0.6,-0.6*sink),lens=36,fstop=4.0)
def clear_shadows():
    for m in bpy.data.materials:
        if not m.use_nodes or not any(m.name.startswith(n) for n in ("glassT","waterT","jarG","liqB","bubM","sprayM")): continue
        nt=m.node_tree; out=nt.nodes.get("Material Output"); src=out.inputs["Surface"].links[0].from_socket
        lp=nt.nodes.new("ShaderNodeLightPath"); tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"],mx.inputs[0]); nt.links.new(src,mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs["Surface"])
finish(); clear_shadows()
_d=bpy.data.objects.get('dome')
if _d: _d.visible_transmission=True   # glass and water see the backdrop behind them, not the black world
if os.environ.get("DBGCAM"):
    v=[float(t) for t in os.environ["DBGCAM"].split(",")]; camera(Vector(v[0:3]),Vector(v[3:6]),lens=v[6] if len(v)>6 else 35,fstop=8)
S.camera.data.clip_start=0.01
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=float(os.environ.get('AT','0.08'))
if os.environ.get('LITE','1')!='0':
    S.cycles.max_bounces=8; S.cycles.transmission_bounces=8; S.cycles.glossy_bounces=3; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
if OUT.lower().endswith((".jpg",".jpeg")): S.render.image_settings.file_format="JPEG"; S.render.image_settings.quality=95; S.render.filepath=OUT
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
