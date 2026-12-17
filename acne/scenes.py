# Acne ("כל פצעון והפתרון שלו"), line B, 15.12.2026. Adaptation of the dermiyo.skin talking-pimples video.
# Cute pimple characters with faces sit on one cheek surface; each product is a little character with its own name label (labels in mux).
# Library: goose head (tapwater/fivesec/caffeine/knuckles stack + skin section, follicle). Units: a pimple is ~0.5 high.
# Rules kept: light from the side and above (Levi 15.12), nothing self-lit, every body flares into the skin (no floating parts), no squeezing.
import bpy, bmesh, math, os, random, json
import numpy as np
from mathutils import Vector, Matrix, Euler
AD=os.path.dirname(os.path.abspath(__file__)); GDIR=os.path.join(AD,'..','goose')
_g=open(os.path.join(GDIR,'scenes.py')).read()
_gh=_g.rsplit("\n# ---------------- scenes ----------------",1)[0].replace("GD=os.path.dirname(os.path.abspath(__file__))","GD=%r"%GDIR)
exec(_gh)
GLOSS_OK=GLOSS_OK+("hormM","inflamP","dnaA","dnaB","rg0","rg1","rg2","rg3","dnaBase","oilM","soapM","foamM","dropW","pillowC","phoneB","phoneS","inflam","defC","defN","pusM","germD","glassS","lipM","eyeW","pup","mouthM","tongue","patchM","amber","liqS","dropS","tubeW","capB","serum","pumpW","creamM","glassR","chromeD","blush")
random.seed(5)
TV=float(os.environ.get("TV","-1"))           # time in the voice track (s), -1 during the follow card
_P=os.environ.get('PART',''); CAST=json.load(open(os.path.join(AD,f"cast{'_p'+_P if _P else ''}.json")))
def talk(sp,tv=None):
    tv=TV if tv is None else tv
    if tv<0: return 0.0
    for c in CAST:
        if c["sp"]!=sp or not (c["t0"]-0.05<=tv<=c["t1"]+0.05): continue
        for w,a,b in c["words"]:
            if a-0.03<=tv<=b: return 0.35+0.65*abs(math.sin(math.pi*(tv-a)*5.5))
    return 0.0
def wv(a,b,t): return a+(b-a)*t
def ss2(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
# ---------------- materials ----------------
CHEEK=(0.74,0.45,0.34)
def grad_mat(name,c0,c1,z0,z1,rough=0.5,sss=0.25,spot=None,bump=True):
    """Object-Z colour ramp: c0 at the base (same as the cheek, so the body melts into the skin) to c1 at the top."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; L=nt.links.new
    b.inputs["Roughness"].default_value=rough; b.inputs["Subsurface Weight"].default_value=sss
    b.inputs["Subsurface Radius"].default_value=(1.0,0.45,0.3); b.inputs["Subsurface Scale"].default_value=0.04
    tc=nt.nodes.new("ShaderNodeTexCoord"); sp_=nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp_.inputs[0])
    mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=z0; mr.inputs["From Max"].default_value=z1; L(sp_.outputs["Z"],mr.inputs["Value"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation='EASE'
    cr.color_ramp.elements[0].color=(*c0,1); cr.color_ramp.elements[1].color=(*c1,1)
    if spot: e=cr.color_ramp.elements.new(spot[0]); e.color=(*spot[1],1)
    L(mr.outputs["Result"],cr.inputs[0])
    n1=nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=14; n1.inputs["Detail"].default_value=6; L(tc.outputs["Object"],n1.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs["Factor"].default_value=0.12
    L(cr.outputs["Color"],mx.inputs["A"]); L(n1.outputs["Color"],mx.inputs["B"]); L(mx.outputs[2],b.inputs["Base Color"])
    if bump:
        v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=34; L(tc.outputs["Object"],v.inputs["Vector"])
        n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=160; L(tc.outputs["Object"],n2.inputs["Vector"])
        b1=nt.nodes.new("ShaderNodeBump"); b1.inputs["Strength"].default_value=0.18; b1.inputs["Distance"].default_value=0.02; L(v.outputs["Distance"],b1.inputs["Height"])
        b2=nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value=0.12; b2.inputs["Distance"].default_value=0.01; L(n2.outputs["Fac"],b2.inputs["Height"]); L(b1.outputs["Normal"],b2.inputs["Normal"])
        L(b2.outputs["Normal"],b.inputs["Normal"])
    return m
CHEEKM=grad_mat("cheekM",CHEEK,CHEEK,0,1,rough=0.55,sss=0.28)
EYEW=pm("eyeW",(0.92,0.92,0.90),0.12,coat=0.6)
PUP=pm("pup",(0.015,0.012,0.012),0.08,coat=0.8)
MOUTH=pm("mouthM",(0.07,0.012,0.015),0.3)
LIP=pm("lipM",(0.55,0.20,0.20),0.4,sss=0.3)
TONG=pm("tongue",(0.85,0.30,0.32),0.3,sss=0.3)
BROW=pm("browM",(0.22,0.11,0.07),0.6)
BLUSH=pm("blush",(0.92,0.42,0.40),0.5,sss=0.3)
# ---------------- skin surface ----------------
def cheek(w=24.0,n=220,dent=()):
    xs=np.linspace(-w/2,w/2,n); X,Y=np.meshgrid(xs,np.linspace(-w/2,w/2,n),indexing='ij')
    Rr=np.sqrt(X**2+(Y-2.0)**2); Z=-0.012*np.clip(Rr-4.0,0,None)**2                     # the cheek curves away in the distance
    Z+=0.006*np.sin(X*3.1+Y*1.7)*np.cos(Y*2.3)
    for (dx,dy,dr,dh) in dent: Z+=dh*np.exp(-((X-dx)**2+(Y-dy)**2)/(dr*dr))
    P=np.stack([X,Y,Z],-1).reshape(-1,3); idx=np.arange(n*n).reshape(n,n)
    q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new("cheek"); me.from_pydata(P.tolist(),[],q.tolist()); me.update()
    for pg in me.polygons: pg.use_smooth=True
    o=bpy.data.objects.new("cheek",me); bpy.context.collection.objects.link(o); me.materials.append(CHEEKM); return o
def set_lights(c=(0,0,0.3),k=1.0,d=6.0):
    nodome(); studio_world(cam=(0.025,0.07,0.085),refl=(0.30,0.27,0.25)); c=Vector(c)
    l=light('AREA',c+Vector((-0.75*d,-0.35*d,0.85*d)),1400*k*(d/6)**2,(1,0.93,0.84),size=0.6*d); aim(l,c)     # key: side and above
    l=light('AREA',c+Vector((0.1*d,0.1*d,1.3*d)),700*k*(d/6)**2,(0.96,0.97,1.0),size=0.9*d); aim(l,c)       # soft top
    l=light('AREA',c+Vector((0.9*d,-0.8*d,0.25*d)),180*k*(d/6)**2,(0.75,0.85,1.0),size=0.6*d); aim(l,c)     # weak cool fill
    l=light('AREA',c+Vector((0.4*d,1.0*d,0.5*d)),650*k*(d/6)**2,(1,0.82,0.65),size=0.4*d); aim(l,c)         # warm rim
# ---------------- characters ----------------
def dome_prof(Hh,Rr,F=0.35,n=26):
    """height, radius, base flare: z->r. The flare meets the skin with zero slope, so the body grows out of the skin."""
    def r(z): return Rr*math.sqrt(max(0.0,1-(z/Hh)**2))+F*Rr*math.exp(-z/(0.10*Hh))
    zs=[Hh*(1-math.cos(math.pi/2*i/n)) for i in range(n+1)]
    return [(-0.06,r(0)+0.02)]+[(z,r(z)) for z in zs[:-1]]+[(Hh,0.0)],r
def face_on(root,rf,Hh,scale_xy,z,ang=0.0):
    """point + outward normal on a lathe body (local frame of root) at height z, angle ang from the front (-y)"""
    d=Vector((math.sin(ang),-math.cos(ang),0)); r=rf(z); e=1e-3*Hh; dr=(rf(z+e)-rf(z-e))/(2*e)
    p=Vector((d.x*r*scale_xy,d.y*r*scale_xy,z)); n=Vector((d.x,d.y,-dr*scale_xy)).normalized(); return p,n
def child(o,root): o.parent=root; return o
def eyes(root,rf,Hh,sxy,z,sep,er,look=(0,0),mood="", blink=0.0,pref="e"):
    for s in (-1,1):
        a=s*sep; p,n=face_on(root,rf,Hh,sxy,z,a)
        c=p+n*er*0.35; e=child(sph(c,(er,er,er*max(0.08,1-blink)),EYEW,24),root)
        pc=c+n*er*0.62+Vector((look[0],0,look[1]))*er*0.25; child(sph(pc,(er*0.52,er*0.52,er*0.52*max(0.1,1-blink)),PUP,20),root)
        child(sph(pc+n*er*0.40+Vector((-0.18*er,0,0.2*er)),(er*0.14,)*3,EYEW,10),root)          # catch-light dot (white, not emissive)
        if mood:
            # brows: angry = inner end low, sad/sleepy = inner end high, happy = a soft arch
            t={"angry":-0.55,"sad":0.45,"sleepy":0.2,"happy":0.0,"smug":-0.25}[mood]
            q=c+Vector((0,0,er*1.5))+n*er*0.25
            inner=q+Vector((-s*er*0.85,0,t*er)); outer=q+Vector((s*er*0.85,0,-t*er*0.6)); mid=q+Vector((0,0,er*(0.25 if mood=="happy" else 0.08)))+n*er*0.12
            child(tube(pref+"br%d"%s,[tuple(inner),tuple(mid),tuple(outer)],er*0.16,BROW,taper=[0.6,1.0,0.5]),root)
def mouth(root,rf,Hh,sxy,z,w,op,smile=0.6,pref="m"):
    p,n=face_on(root,rf,Hh,sxy,z,0.0)
    if op>0.12:
        hh=w*(0.10+0.42*op); child(sph(p-n*w*0.18,(w*0.55,w*0.30,hh),MOUTH,24),root)
        child(sph(p-n*w*0.20,(w*0.62,w*0.26,hh*1.12),LIP,24),root)
        if op>0.35: child(sph(p+n*0.02*w+Vector((0,0,-w*(0.12+0.25*op))),(w*0.30,w*0.2,w*0.12),TONG,16),root)
    else:
        pts=[]
        for k in range(7):
            u=k/6*2-1; ang=u*w*0.9/max(0.05,rf(z)); q,nn=face_on(root,rf,Hh,sxy,z+smile*w*0.22*(u*u-0.4),ang)
            pts.append(tuple(q+nn*0.006))
        child(tube(pref+"sm",pts,w*0.055,MOUTH,taper=[0.4,0.8,1,1,1,0.8,0.4]),root)
def cheeks_blush(root,rf,Hh,sxy,z,sep,r):
    for s in (-1,1):
        p,n=face_on(root,rf,Hh,sxy,z,s*sep); o=child(sph(p+n*(-r*0.15),(r,r*0.35,r*0.6),BLUSH,16),root); o.rotation_euler=(0,0,s*sep)
KIND={ # height, radius, base colour -> top colour, ramp z range (fraction of height), face height, eye size, mood
 "white":dict(H=0.62,R=0.55,c1=(0.98,0.94,0.82),zr=(0.55,0.97),spot=(0.55,(0.90,0.55,0.48)),fz=0.36,er=0.085,sep=0.42),
 "black":dict(H=0.50,R=0.50,c1=(0.05,0.035,0.03),zr=(0.80,0.95),spot=(0.4,(0.70,0.44,0.34)),fz=0.20,er=0.075,sep=0.46),
 "red":  dict(H=0.70,R=0.62,c1=(0.80,0.16,0.13),zr=(0.08,0.40),spot=None,fz=0.36,er=0.09,sep=0.44),
 "deep": dict(H=0.46,R=0.95,c1=(0.52,0.16,0.24),zr=(0.03,0.45),spot=None,fz=0.22,er=0.085,sep=0.30),
 "tiny": dict(H=0.17,R=0.20,c1=(0.90,0.66,0.55),zr=(0.3,1.0),spot=None,fz=0.09,er=0.035,sep=0.55),
}
def pimple(name,kind,loc,k=1.0,op=0.0,mood="",look=(0,0),squash=1.0,rz=0.0,tint=None,blink=0.0,face=True,extra=None,shades=0.0):
    """one pimple character on the cheek. k = overall size (shrinks as it is treated), op = mouth open 0..1"""
    P=KIND[kind]; Hh=P["H"]*k*squash*(1+0.05*op); Rr=P["R"]*k
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,0,rz)
    prof,rf=dome_prof(Hh,Rr,F=0.38)
    c1=tint or P["c1"]; m=grad_mat(name+"M",CHEEK,c1,P["zr"][0]*Hh,P["zr"][1]*Hh,rough=0.42 if kind!="black" else 0.5,sss=0.3,spot=P["spot"])
    b=lathe_m(name+"B",prof,m,seg=64); b.parent=root
    if kind=="black":    # the dark plug sits in the opening at the top
        child(sph((0,0,Hh-0.03*k),(0.16*k,0.16*k,0.06*k),pm(name+"plug",(0.03,0.025,0.02),0.35),20),root)
    if face:
        fz=P["fz"]*k*squash; er=P["er"]*k
        eyes(root,rf,Hh,1.0,fz+er*1.1,P["sep"],er,look,mood,blink,pref=name)
        mouth(root,rf,Hh,1.0,fz-er*0.9,er*1.25,op,smile=(-0.6 if mood in ("angry","sad","sleepy") else 0.7),pref=name)
        if kind in ("white","tiny"): cheeks_blush(root,rf,Hh,1.0,fz-er*0.2,P["sep"]+0.28,er*0.55)
        if shades>0:      # sunglasses slide down onto the eyes
            GL=pm("glassS",(0.02,0.02,0.03),0.05,coat=1.0); zz=fz+er*1.1+er*2.5*(1-shades); ps=[]
            for s_ in (-1,1):
                p,n=face_on(root,rf,Hh,1.0,min(Hh*0.9,zz),s_*P["sep"]); q=p+n*er*0.95; ps.append(q)
                child(sph(q,(er*1.35,er*0.35,er*1.0),GL,24),root)
            child(tube(name+"brg",[tuple(ps[0]),tuple((ps[0]+ps[1])/2+Vector((0,-0.02,0.02))),tuple(ps[1])],er*0.12,GL),root)
    return root
def tiny_cluster(name,c,k=1.0,ops=(0,0,0),rise=0.0,mood="sad"):
    pos=[(-0.32,0.05),(0.0,-0.12),(0.34,0.06)]; out=[]
    for i,(dx,dy) in enumerate(pos):
        out.append(pimple(name+"%d"%i,"tiny",(c[0]+dx*k,c[1]+dy*k,c[2]),k=k*(0.9+0.15*(i==1))*(0.55+0.45*rise+0.0),op=ops[i],mood=mood,look=(-dx,0)))
    return out
def fingertip(name,tip,dirx,lift=0.0):
    """a big fingertip coming in from the side (+x or -x): skin capsule with a nail on top; never touches the pimple"""
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=tip; e.rotation_euler=(0,math.radians(-8-lift),math.pi if dirx<0 else 0.0)
    prof=[(0.0,0.0),(0.03,0.22),(0.12,0.36),(0.3,0.44),(0.6,0.47),(3.5,0.5),(6,0.52)]
    f=lathe_m(name+"f",prof,ARMSK,ax='X',seg=48); f.parent=e; f.scale=(1,1,0.86)
    n=sph((0.42,0,0.33),(0.38,0.27,0.06),pm(name+"nail",(0.93,0.70,0.66),0.25,coat=0.5),24); n.parent=e
    return e
def patch(name,on_kind,loc,land=1.0,op=0.0,absorb=0.0,k=1.0):
    """hydrocolloid patch: a thin clear-beige cap shaped to cover the pimple; tilted to the camera while it flies in, flat when landed"""
    P=KIND[on_kind]; Hh=P["H"]*k; Rr=P["R"]*k; _,rf=dome_prof(Hh,Rr,F=0.38)
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root)
    pr=[]
    for i in range(22):
        rr=0.82*i/21
        # z over the dome at radius rr (invert rf numerically), + thickness
        z=0.0
        for _ in range(30):
            if rf(z)>rr: z+=Hh/30
        pr.append((z+0.025,rr))
    pr=[(zz,rr) for zz,rr in reversed(pr)]
    m=bpy.data.materials.new("patchM"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    c=tuple(a+(bb-a)*absorb for a,bb in zip((0.95,0.82,0.68),(0.99,0.96,0.90)))
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=0.35; b.inputs["Transmission Weight"].default_value=0.25-0.15*absorb
    b.inputs["Subsurface Weight"].default_value=0.5; b.inputs["Subsurface Radius"].default_value=(1.0,0.7,0.5); b.inputs["Coat Weight"].default_value=0.5
    cap=lathe_m(name+"c",pr,m,seg=64); cap.parent=root; cap.modifiers.new("t","SOLIDIFY").thickness=0.02
    # the patch's own little face sits on its front, above the pimple's face
    ezp=Hh*0.88; re=rf(ezp)+0.03
    def fy(x,z): rr=rf(z)+0.03; return -math.sqrt(max(0.0,rr*rr-x*x))
    for s_ in (-1,1):
        child(sph((s_*0.10*k,fy(0.10*k,ezp)-0.01,ezp),(0.045*k,0.03*k,0.045*k),EYEW,16),root); child(sph((s_*0.10*k,fy(0.10*k,ezp)-0.035,ezp),(0.025*k,0.012*k,0.025*k),PUP,12),root)
    zm=ezp-0.08*k
    child(sph((0,fy(0,zm)-0.01,zm),(0.055*k,0.02,0.012+(0.04*op if op>0.12 else 0)),MOUTH,16),root)
    a=(1-land); root.location=(loc[0]+0.6*a,loc[1]-1.2*a,loc[2]+2.2*a*a+0.4*a); root.rotation_euler=(math.radians(75*a),math.radians(-20*a),0)
    return root
AMBER=pm("amber",(0.62,0.30,0.05),0.05,trans=0.85,ior=1.5)
LABEL=pm("labelW",(0.93,0.92,0.88),0.6)
def face_flat(root,x,y,z,er,op,mood="",pref="f"):
    """face on a flat label facing -y"""
    for s in (-1,1):
        child(sph((x+s*er*1.6,y-er*0.2,z+er*0.6),(er,er*0.5,er),EYEW,20),root)
        child(sph((x+s*er*1.6,y-er*0.62,z+er*0.55),(er*0.55,er*0.3,er*0.55),PUP,14),root)
        if mood:
            t={"happy":0.0,"smug":-0.25,"angry":-0.5,"sad":0.4}[mood]*s
            child(tube(pref+"b%d"%s,[(x+s*er*0.8,y-er*0.3,z+er*(1.9+t)),(x+s*er*1.6,y-er*0.3,z+er*2.05),(x+s*er*2.4,y-er*0.3,z+er*(1.9-t))],er*0.17,BROW),root)
    if op>0.12: child(sph((x,y-er*0.3,z-er*0.9),(er*0.8,er*0.3,er*(0.15+0.6*op)),MOUTH,16),root)
    else: child(tube(pref+"sm",[(x-er*0.9,y-er*0.3,z-er*0.6),(x,y-er*0.3,z-er*1.0),(x+er*0.9,y-er*0.3,z-er*0.6)],er*0.09,MOUTH),root)
def dropper(name,loc,tilt=0.0,op=0.0,mood="happy",squeeze=0.0,rz=0.0,sc=1.0):
    """amber dropper bottle (salicylic acid). Pivots on the front-right edge of its base when it tilts to pour."""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,math.radians(tilt),rz); root.scale=(sc,sc,sc)
    off=Vector((-0.34,0,0))                         # body offset so the pivot is the base edge
    body=lathe_m(name+"g",[(0,0.0),(0,0.31),(0.02,0.34),(0.85,0.34),(0.95,0.30),(1.05,0.16),(1.12,0.15)],AMBER,loc=tuple(off),seg=48); body.parent=root
    liq=lathe_m(name+"l",[(0.03,0.0),(0.03,0.30),(0.62,0.30),(0.62,0.0)],pm("liqS",(0.95,0.78,0.40),0.05,trans=0.7,ior=1.33),loc=tuple(off),seg=40); liq.parent=root
    lab=lathe_m(name+"lab",[(0.22,0.348),(0.70,0.348)],LABEL,loc=tuple(off),seg=48,close=False); lab.parent=root
    child(cyl(tuple(off+Vector((0,0,1.20))),0.17,0.18,pm("capB",(0.03,0.03,0.035),0.35),seg=40),root)
    bh=0.30*(1-0.35*squeeze); child(sph(tuple(off+Vector((0,0,1.29+bh*0.9))),(0.15*(1+0.25*squeeze),0.15*(1+0.25*squeeze),bh),pm("capB2",(0.04,0.04,0.045),0.3),24),root)
    face_flat(root,off.x,-0.36,0.46,0.055,op,mood,pref=name)
    return root,off
def drop(name,p,s=0.05,m=None):
    o=sph(p,(s,s,s*1.25),m or pm("dropS",(0.95,0.85,0.55),0.03,trans=0.8,ior=1.33),16); o.name=name; return o
def cream_tube(name,loc,tilt=0.0,op=0.0,mood="smug",rz=0.0):
    """benzoyl peroxide tube: white body, blue band, stands on its blue cap; crimped end at the top"""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,math.radians(tilt),rz)
    W_=pm("tubeW",(0.93,0.94,0.96),0.35,coat=0.2); BL=pm("tubeB",(0.10,0.32,0.75),0.4)
    child(cyl((0,0,0.12),0.20,0.24,pm("capB3",(0.08,0.30,0.72),0.3),seg=40),root)
    bd=lathe_m(name+"b",[(0.24,0.0),(0.24,0.12),(0.30,0.30),(1.30,0.33),(1.55,0.30),(1.62,0.0)],W_,seg=48); bd.parent=root; bd.scale=(1,0.62,1)
    bn=lathe_m(name+"band",[(0.95,0.334),(1.18,0.334)],BL,seg=48,close=False); bn.parent=root; bn.scale=(1,0.63,1)
    child(box(name+"cr",(0,0,1.66),(0.66,0.06,0.12),W_,0.02),root)
    face_flat(root,0,-0.22,0.70,0.06,op,mood,pref=name)
    return root
def serum(name,loc,op=0.0,mood="happy",press=0.0,rz=0.0,tilt=0.0):
    """retinol serum: frosted violet bottle with a white pump"""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,math.radians(tilt),rz)
    g=lathe_m(name+"g",[(0,0.0),(0,0.30),(0.03,0.33),(0.95,0.33),(1.05,0.24),(1.10,0.13)],pm("serum",(0.62,0.48,0.82),0.25,trans=0.6,ior=1.5),seg=48); g.parent=root
    child(lathe_m(name+"l",[(0.03,0.0),(0.03,0.29),(0.75,0.29),(0.75,0.0)],pm("liqR2",(0.98,0.80,0.35),0.1,trans=0.6,ior=1.33),seg=40),root)
    child(cyl((0,0,1.18),0.15,0.18,pm("pumpW",(0.95,0.95,0.95),0.3),seg=40),root)
    pz=1.36-0.06*press; child(cyl((0,0,pz),0.06,0.18,pm("pumpW2",(0.95,0.95,0.95),0.3),seg=24),root)
    child(box(name+"noz",(-0.12,0,pz+0.1),(0.28,0.07,0.07),pm("pumpW3",(0.95,0.95,0.95),0.3),0.02),root)
    child(lathe_m(name+"lab",[(0.30,0.335),(0.66,0.335)],LABEL,seg=48,close=False),root)
    face_flat(root,0,-0.35,0.50,0.055,op,mood,pref=name)
    return root
def doctor(name,loc,op=0.0,wave=0.0,rz=0.0):
    """small dermatologist: white coat body, head, stethoscope, head mirror"""
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler=(0,0,rz)
    COAT=pm("coat",(0.94,0.95,0.96),0.6)
    child(lathe_m(name+"b",[(0,0.0),(0,0.42),(0.6,0.40),(1.0,0.33),(1.16,0.18),(1.2,0.0)],COAT,seg=48),root)
    child(box(name+"lap",(0,-0.36,0.85),(0.05,0.08,0.3),pm("coat2",(0.85,0.86,0.88),0.6),0.02),root)
    hd=child(sph((0,0,1.52),(0.34,0.32,0.36),skin("dskin",(0.70,0.45,0.33)),32),root)
    child(sph((0,0,1.80),(0.33,0.30,0.16),pm("hairD",(0.12,0.07,0.04),0.6),24),root)
    face_flat(root,0,-0.28,1.50,0.05,op,"happy",pref=name)
    child(tube(name+"st",[(-0.25,-0.18,1.12),(-0.28,-0.32,0.85),(0,-0.40,0.70),(0.22,-0.34,0.80),(0.24,-0.2,1.12)],0.022,pm("chromeD",(0.2,0.2,0.22),0.3)),root)
    child(cyl((0,-0.41,0.66),0.07,0.03,metal(pm("chromeD2",(0.8,0.8,0.82),0.15)),seg=24,rot=(math.radians(90),0,0)),root)
    child(cyl((0.0,-0.31,1.72),0.08,0.02,metal(pm("chromeD3",(0.85,0.85,0.88),0.1)),seg=24,rot=(math.radians(90),0,0)),root)
    arm=child(tube(name+"arm",[(0.36,0,1.0),(0.55,-0.05,1.1+0.2*wave),(0.62,-0.05,1.3+0.3*wave)],0.07,COAT),root)
    child(sph((0.62,-0.05,1.36+0.3*wave),(0.09,0.09,0.09),skin("dskin2",(0.70,0.45,0.33)),16),root)
    return root
def germs(c,n,k,rad=0.95,ph=0.0,seed=3):
    """bacteria (green, bumpy) sitting on the skin round the red pimple; k=1 alive, 0 gone"""
    rng=random.Random(seed); G=pm("germ",(0.25,0.62,0.22),0.4,sss=0.3,sss_rad=(0.5,1,0.4))
    for i in range(n):
        a=2*math.pi*i/n+ph+0.3*math.sin(ph*3+i); r=rad*(1+0.12*rng.random()); s=0.075*k*(0.8+0.4*rng.random())
        if s<0.004: continue
        p=(c[0]+r*math.cos(a),c[1]+r*math.sin(a)*0.8,c[2]+s*0.8)
        sph(p,(s*1.4,s,s),G,16).rotation_euler=(0,0,a)
        for j in range(6): sph((p[0]+s*1.2*math.cos(j),p[1]+s*0.9*math.sin(j),p[2]+s*0.5),(s*0.28,)*3,G,8)
# ---------------- scenes ----------------
X5=[-3.2,-1.6,0.0,1.6,3.4]          # lineup positions: white, black, red, tiny, deep
def lineup(ops,moods,look=(0,0),treat=None,scale=1.0,shades=0.0):
    treat=treat or {}
    pimple("pw","white",(X5[0],0,0),k=treat.get("white",1.0),op=ops[0],mood=moods[0],look=look,shades=shades)
    pimple("pb","black",(X5[1],0.2,0),k=treat.get("black",1.0),op=ops[1],mood=moods[1],look=look)
    pimple("pr","red",(X5[2],0,0),k=treat.get("red",1.0),op=ops[2],mood=moods[2],look=look,tint=treat.get("redtint"))
    tiny_cluster("pt",(X5[3],0.1,0),k=1.4,ops=(ops[3],)*3,rise=1.0,mood=moods[3])
    pimple("pd","deep",(X5[4],0.3,0),op=ops[4],mood=moods[4],look=look)
NAMES=["white","black","red","tiny","deep"]
def ops_now(): return [talk(n) for n in NAMES]
def dna(base,h=2.5,rot=0.0,R=0.42):
    """a DNA double helix standing on the skin: two twisted backbones joined by coloured rungs"""
    n=max(4,int(h/0.06)); pts1=[];pts2=[]
    for i in range(n+1):
        z=base[2]+h*i/n; a=rot+z*2.4
        pts1.append((base[0]+R*math.cos(a),base[1]+R*math.sin(a),z)); pts2.append((base[0]-R*math.cos(a),base[1]-R*math.sin(a),z))
    B1=pm("dnaA",(0.20,0.42,0.85),0.3,coat=0.4,bumps=(('noise',90,0.3,None),)); B2=pm("dnaB",(0.95,0.55,0.18),0.3,coat=0.4,bumps=(('noise',90,0.3,None),))
    tube("dna1",pts1,0.07,B1); tube("dna2",pts2,0.07,B2)
    RC=[pm("rg%d"%j,c,0.35,coat=0.3) for j,c in enumerate(((0.35,0.75,0.35),(0.92,0.30,0.35),(0.95,0.85,0.30),(0.60,0.40,0.85)))]
    for i in range(0,n+1,max(1,int(0.16/(h/n)))):
        if i==0: continue
        p1=Vector(pts1[i]); p2=Vector(pts2[i]); m=(p1+p2)/2
        tube("rgA%d"%i,[tuple(p1),tuple(m)],0.032,RC[i%4]); tube("rgB%d"%i,[tuple(m),tuple(p2)],0.032,RC[(i+2)%4])
    sph((base[0],base[1],0.0),(0.62,0.62,0.06),pm("dnaBase",(0.86,0.55,0.45),0.5,sss=0.3),32)   # where it grows out of the skin
def pore_section(k,cap_,gl=1.0,horm=0.0,push=0.0):
    section_lights(c=(0,0,-0.5)); studio_world(cam=(0.025,0.07,0.085),refl=(0.30,0.27,0.25))   # same teal backdrop as the cheek shots
    section_block(bump_x=(0.0,),bump=0.55*cap_,w=7.0)          # the skin itself rises over the plug (one surface, no separate ball)
    e=follicle("pore",(0.0,0.0,0.02),90,L=1.5,r=0.12,hair_out=0.55,hair_r=0.014)
    OIL=pm("oilM",(0.93,0.74,0.20),0.12,sss=0.5,sss_rad=(1,0.8,0.3),coat=0.6)
    GLAND=pm("glandM",(0.93,0.70,0.30),0.3,sss=0.5,sss_rad=(1,0.7,0.3),coat=0.3)
    # the oil gland: soft lobes hugging the follicle wall on both sides, where the oil comes from
    for sx in (-1,1):
        for j,(dz,rr) in enumerate(((-0.62,0.13),(-0.78,0.15),(-0.94,0.12))):
            sph((sx*(0.15+0.42*rr*gl),0.03,dz),(0.82*rr*gl,0.07,0.9*rr*gl),GLAND,20)
        sph((sx*0.11,0.025,-0.70),(0.05,0.04,0.12),GLAND,14)            # short duct into the follicle
    # the oil fills the pore from the bottom up as ONE glossy plug that hugs the walls
    top=-1.25+1.22*k
    prof=[(-1.25,0.0),(-1.25,0.06),(-1.18,0.088)]
    zz=-1.1
    while zz<top-0.04: prof.append((zz,0.092+0.006*math.sin(zz*31.0))); zz+=0.06
    prof+= [(top-0.02,0.08),(top+0.015,0.04),(top+0.025,0.0)]
    pl=lathe_m("plug",prof,OIL,seg=40,a0=0.0,a1=math.pi,close=False); pl.location=(0,0.012,-0.32*push)
    pl.modifiers.new("t","SOLIDIFY").thickness=0.02
    FL_M=pm("flake",(0.92,0.89,0.80),0.6,sss=0.25)
    rng=random.Random(4)
    for j in range(int(2+7*k)):   # dead-skin flakes: thin curled sheets stuck INSIDE the plug, never wider than the pore
        z=-0.08-0.55*rng.random()*k
        if z>top-0.03: continue
        box("fl%d"%j,(rng.uniform(-0.03,0.03),0.005,z-0.32*push),(0.12,0.05,0.014),FL_M,0.006,rot=(0,rng.uniform(-0.35,0.35),0))
    if cap_>0:   # the white head: the plug's top bulging into the raised skin, half inside the pore opening
        sph((0,0.01,0.03+0.05*cap_),(0.13*cap_+0.01,0.10*cap_+0.01,0.075*cap_+0.005),pm("capW",(0.97,0.94,0.84),0.3,sss=0.45,coat=0.3),28)
    if horm>0:   # hormones: small pink-purple messengers leave the vessel and swim up to the oil glands, which then swell
        HM=pm("hormM",(0.95,0.30,0.70),0.3,sss=0.4,sss_rad=(1,0.5,0.9),coat=0.3)
        for i in range(16):
            ph=(horm*1.6+i/16.0)%1.0; sx=1 if i%2 else -1
            x=wv(-1.6+0.2*i,sx*0.32,ph); z=wv(-1.22,-0.80+0.05*math.sin(i),ss2(ph))
            sph((x,-0.03,z),(0.05,0.035,0.05),HM,14)
    if push>0:   # squeezing pushes the plug and the bacteria down: the deep part swells and turns red
        RD=pm("inflamP",(0.78,0.16,0.12),0.3,sss=0.5,sss_rad=(1,0.3,0.2),coat=0.3)
        sph((0,0.02,-1.25-0.1*push),(0.12+0.22*push,0.05,0.10+0.16*push),RD,28)
        G=pm("germ",(0.25,0.62,0.22),0.4,sss=0.3,sss_rad=(0.5,1,0.4)); rg=random.Random(9)
        for i in range(10): sph((rg.uniform(-0.07,0.07),-0.035,-0.5-0.75*push*rg.random()),(0.03,0.022,0.022),G,10)

if SCN==1:     # the line-up: each pimple says its name as the camera slides past
    cheek(); set_lights(c=(0,0,0.3),d=7.0)
    o=ops_now(); lineup(o,["happy","smug","angry","sad","sleepy"],look=(0,0.3))
    kt=[0.75,1.9,2.75,3.8]; tv=max(0.0,TV); x=X5[0]
    for i in range(4):
        if tv>kt[i]: x=X5[i]+(X5[i+1]-X5[i])*ss2((tv-kt[i])/0.55)
    camera((x*0.95,-3.4,1.1),(x,0.1,0.32),lens=32,fstop=3.4)
elif SCN==2:   # the white one, close: "and you treat us all the same? cute."
    cheek(); set_lights(c=(-3.2,0,0.3),d=5.0)
    o=ops_now(); lineup(o,["smug","smug","angry","sad","sleepy"])
    cp=lerp((-2.55,-2.2,0.75),(-2.85,-1.7,0.62),eo(U)); camera(cp,(-3.2,0.0,0.34),lens=45,fstop=2.4)
elif SCN==3:   # how every pimple starts: a pore clogs with oil and dead skin
    pore_section(ss2(U/0.85),ss2((U-0.6)/0.3))
    cp=lerp((-0.6,-3.6,0.9),(0.15,-2.5,0.35),eo(U)); camera(cp,(0.0,0.4,-0.5),lens=40,fstop=6.0)
elif SCN in (13,14):  # bacteria live on everyone's skin, also in the pores; the plug locks them in, they multiply;
                      # the body sends soldiers, it all swells, and the white pus is dead bacteria and soldiers
    section_lights(c=(0,0,-0.5)); studio_world(cam=(0.025,0.07,0.085),refl=(0.30,0.27,0.25))
    if SCN==13: close=ss2((U-0.52)/0.2); grow=ss2((U-0.72)/0.28); fight=0.0; swell=0.0; pus=0.0
    else: close=1.0; grow=1.0; fight=ss2(U/0.35); swell=ss2((U-0.3)/0.35); pus=ss2((U-0.62)/0.33)
    section_block(bump_x=(0.0,),bump=0.15+0.4*close+0.9*swell,w=7.0)
    if swell>0.02:   # soft redness in the skin round the pore: a glow that fades out, painted just in front of the cut face
        RD=bpy.data.materials.new("inflam"); RD.use_nodes=True; nt=RD.node_tree; bb=nt.nodes["Principled BSDF"]; Lk=nt.links.new
        bb.inputs["Base Color"].default_value=(0.85,0.10,0.10,1); bb.inputs["Roughness"].default_value=0.5
        tc=nt.nodes.new("ShaderNodeTexCoord"); vm=nt.nodes.new("ShaderNodeVectorMath"); vm.operation='MULTIPLY'; vm.inputs[1].default_value=(1,0,1); Lk(tc.outputs["Object"],vm.inputs[0])
        vl=nt.nodes.new("ShaderNodeVectorMath"); vl.operation='LENGTH'; Lk(vm.outputs[0],vl.inputs[0])
        mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=0.15; mr.inputs[2].default_value=1.0; mr.inputs[3].default_value=0.55*swell; mr.inputs[4].default_value=0.0
        Lk(vl.outputs["Value"],mr.inputs[0]); Lk(mr.outputs[0],bb.inputs["Alpha"])
        sph((0,-0.003,-0.42),(0.7,0.004,0.42),RD,48)
    e=follicle("pore",(0.0,0.0,0.02),90,L=1.5,r=0.12,hair_out=0.55,hair_r=0.014)
    OIL=pm("oilM",(0.93,0.74,0.20),0.12,sss=0.5,sss_rad=(1,0.8,0.3),coat=0.6)
    GLAND=pm("glandM",(0.93,0.70,0.30),0.3,sss=0.5,sss_rad=(1,0.7,0.3),coat=0.3)
    for sx in (-1,1):
        for j,(dz,rr) in enumerate(((-0.62,0.13),(-0.78,0.15),(-0.94,0.12))):
            sph((sx*(0.15+0.42*rr),0.03,dz),(0.82*rr,0.07,0.9*rr),GLAND,20)
    top=-0.55+0.5*close
    prof=[(-1.25,0.0),(-1.25,0.06),(-1.18,0.088)]
    zz=-1.1
    while zz<top-0.04: prof.append((zz,0.092+0.006*math.sin(zz*31.0))); zz+=0.06
    prof+=[(top-0.02,0.08),(top+0.015,0.04),(top+0.025,0.0)]
    pl=lathe_m("plug",prof,OIL,seg=40,a0=0.0,a1=math.pi,close=False); pl.location=(0,0.012,0); pl.modifiers.new("t","SOLIDIFY").thickness=0.02
    if close>0.02:   # the lid: the plug seals the pore; later it fills white with pus
        PUS=pm("capW",(0.97,0.94,0.84),0.3,sss=0.45,coat=0.3)
        sph((0,0.01,0.05+0.03*close),(0.13*close+0.01,0.10*close+0.01,0.06*close+0.03*swell+0.04*pus),PUS,28)
        if pus>0: sph((0,-0.02,-0.18),(0.075,0.04,0.2*pus+0.01),pm("pusM",(0.96,0.93,0.80),0.35,sss=0.4),20)   # pus filling the top of the pore
    rng=random.Random(8); G=pm("germ",(0.25,0.62,0.22),0.4,sss=0.3,sss_rad=(0.5,1,0.4)); GD=pm("germD",(0.55,0.58,0.50),0.6)
    def germ(p,s_,m,rot=0.0):
        o=sph(p,(s_*1.5,s_,s_),m,14); o.rotation_euler=(0,rot,0)
        for j in range(4): sph((p[0]+s_*1.2*math.cos(j*1.6),p[1]-s_*0.6,p[2]+s_*0.8*math.sin(j*1.6)),(s_*0.3,)*3,m,8)
    if SCN==13:   # calm bacteria living on the skin surface, wobbling (they are normal)
        for i in range(10):
            x=-2.2+0.48*i+0.05*math.sin(U*6+i)
            if abs(x)<0.2: continue
            germ((x,-0.06,0.05+0.035),0.03,G,0.3*math.sin(i))
    n=int(3+30*grow)
    for i in range(n):   # inside the pore: few, then many
        z=-0.15-1.0*rng.random(); x=rng.uniform(-0.06,0.06); w=0.01*math.sin(U*40+i)
        deadi=pus>0.2 and i%2==0
        if pus>0.6 and i%3==0: continue
        germ((x+w,-0.035,z),0.026*(0.8+0.4*rng.random())*(0.8 if deadi else 1.0),GD if deadi else G,rng.uniform(-0.6,0.6))
    if fight>0:   # the body's soldiers: pale purple cells leave the vessel and climb toward the bacteria
        DF=pm("defC",(0.82,0.70,0.92),0.35,sss=0.5,sss_rad=(0.8,0.6,1.0))
        for i in range(8):
            f=min(1.0,fight*1.3-0.08*i)
            if f<=0: continue
            x=wv(-0.6+0.17*i,0.09*(1 if i%2 else -1),f); z=wv(-1.2,-0.25-0.12*i,f)
            col=DF if pus<0.5 or i%2 else GD
            sph((x,-0.04,z),(0.05,0.035,0.045),col,18); sph((x+0.012,-0.06,z+0.01),(0.018,0.012,0.016),pm("defN",(0.48,0.30,0.62),0.4),10)
    if SCN==13: cp=lerp((-0.2,-4.4,0.6),(0.05,-2.6,-0.1),eo(U)); camera(cp,lerp((0,0.4,-0.2),(0,0.4,-0.5),eo(U)),lens=40,fstop=6.0)
    else: cp=lerp((0.15,-2.5,0.0),(0.05,-2.0,-0.05),eo(U)); camera(cp,(0.0,0.4,-0.45),lens=40,fstop=6.0)
elif SCN==15:  # why it happens (teen hormones -> more oil; genes), then what helps: gentle wash, hands off, no squeezing, pillowcase, phone
    nb=next(c for c in CAST if c["id"]=="N8b"); tz=(TV-nb["t0"]) if TV>=0 else U*25.0
    CH=lambda: (cheek(), set_lights(c=(0,0,0.3),d=6.0))
    if tz<1.3:      # "and why does it happen?" -- the gang looks puzzled
        CH(); f=tz/1.3
        lineup([0]*5,["sad","sad","angry","sad","sleepy"],look=(0,0.3))
        x=-1.4+0.9*f; camera((x*0.9,-4.6,1.6),(x,0.2,0.4),lens=30,fstop=4.0)
    elif tz<5.5:    # teen years: hormones travel from the blood to the oil glands, the glands swell and pour more oil into the pore
        f=ss2((tz-1.3)/4.2)
        pore_section(0.3+0.65*ss2((tz-3.4)/1.9),0.0,gl=1.0+0.45*ss2((tz-2.4)/1.8),horm=(tz-1.3)/4.2)
        camera(lerp((-0.55,-3.5,0.15),(0.1,-2.7,-0.25),eo(f)),(0.0,0.4,-0.78),lens=40,fstop=6.0)
    elif tz<9.3:    # genes: a DNA ladder twists up out of the skin next to a pimple -- some people are born with it
        CH(); f=ss2((tz-5.5)/3.8)
        pimple("pr","red",(0.95,0.25,0),k=0.9,op=0,mood="sleepy",look=(-0.7,0.4),tint=(0.86,0.45,0.38))
        dna((-0.75,0.45,0.02),h=0.05+2.5*ss2((tz-5.5)/1.4),rot=tz*0.8)
        camera(lerp((0.5,-4.3,1.4),(0.1,-3.7,1.6),eo(f)),(-0.2,0.3,1.05),lens=32,fstop=4.0)
    elif tz<11.4:   # "but habits help" -- the gang cheers up
        CH(); f=ss2((tz-9.3)/2.1); happy=ss2((tz-9.6)/0.5)
        lineup([0]*5,["happy" if happy>0.5 else m for m in ["sad","sad","angry","sad","sleepy"]],look=(0,0.3))
        x=1.4-2.6*f; camera((x*0.9,-4.4,1.5),(x,0.2,0.4),lens=30,fstop=4.0)
    elif tz<15.4:   # wash gently: a soap bar glides over, foam and bubbles cover the cheek, water drops roll
        f=ss2((tz-11.4)/3.6)
        cheek(); set_lights(c=(0,0,0.3),d=6.0)
        pimple("pw","white",(0,0,0),k=1.0-0.15*f,op=0,mood="happy",look=(0.3,0.5))
        SO=pm("soapM",(0.95,0.80,0.88),0.25,sss=0.6,sss_rad=(1,0.8,0.9),coat=0.4)
        sb=box("soap",(wv(1.6,-1.2,f),-0.1,0.18),(0.9,0.55,0.32),SO,0.14,rot=(0,0,0.2)); 
        FO=pm("foamM",(0.98,0.98,1.0),0.35,sss=0.6,sss_rad=(1,1,1))
        rr=random.Random(4)
        for i in range(int(60*f)):
            a_=rr.uniform(0,2*math.pi); r_=rr.uniform(0.3,1.6); sz=rr.uniform(0.04,0.12)
            sph((r_*math.cos(a_),r_*math.sin(a_)*0.8,0.03+sz*0.6),(sz,sz,sz*0.8),FO,12)
        for i in range(10):
            g=((tz*0.8+i/10)%1.0); sph((-0.8+0.18*i,-0.6,0.9-0.85*g),(0.03,0.03,0.045),pm("dropW",(0.9,0.95,1.0),0.02,trans=1.0,ior=1.33),12)
        camera(lerp((0.6,-2.8,1.3),(0.2,-2.3,1.0),eo(f)),(0,0,0.35),lens=38,fstop=3.6)
    elif tz<19.4:   # hands away from the face: a fingertip carrying oil and germs comes close, stops, and pulls back
        CH(); f=ss2((tz-15.4)/1.0); back=ss2((tz-17.6)/0.8)
        pimple("pw","white",(0,0,0),op=0,mood=("happy" if back>0.5 else "sad"),look=(0.5,0.5))
        gap=1.6-0.85*f+1.4*back; fingertip("fr",(gap,0,0.5),1,lift=10)
        G=pm("germ",(0.25,0.62,0.22),0.4,sss=0.3,sss_rad=(0.5,1,0.4)); OL=pm("oilM",(0.93,0.74,0.20),0.12,sss=0.5,sss_rad=(1,0.8,0.3),coat=0.6)
        for i,(dx,dy,dz,m) in enumerate(((0.12,-0.25,0.12,G),(0.30,-0.32,0.20,G),(0.20,-0.18,0.02,OL),(0.45,-0.28,0.05,G),(0.08,-0.10,0.08,OL))):
            sph((gap+dx,dy,0.5+dz-0.32),(0.05,0.04,0.04) if m is G else (0.06,0.03,0.035),m,14)
        camera(lerp((0.3,-2.9,1.0),(0.15,-2.5,0.85),eo(ss2((tz-15.4)/4.0))),(0.3,0,0.38),lens=32,fstop=3.4)
    elif tz<22.4:   # don't squeeze: two fingertips press the skin, and the plug and the germs are pushed DEEPER; the bottom swells red
        p=ss2((tz-19.7)/1.4)
        pore_section(1.0,0.6*(1-p),push=p)
        for sx in (-1,1): fingertip("fq%d"%(sx>0),(sx*(0.72-0.28*p),0.0,0.46-0.24*p),sx,lift=14)
        camera(lerp((0.4,-3.9,0.4),(0.1,-3.3,0.1),eo(ss2((tz-19.4)/3.0))),(0,0.4,-0.45),lens=36,fstop=6.0)
    elif tz<23.7:    # change the pillowcase: a fresh striped pillow lands softly next to them
        f=ss2((tz-22.4)/0.9)
        cheek(); set_lights(c=(0,0,0.3),d=6.0)
        pimple("pw","white",(-0.9,0.3,0),op=0,mood="happy",look=(0.5,0.4)); pimple("pr","red",(0.9,0.5,0),k=0.85,op=0,mood="happy",look=(-0.4,0.4),tint=(0.86,0.45,0.38))
        PC=bpy.data.materials.new("pillowC"); PC.use_nodes=True; nt=PC.node_tree; bb=nt.nodes["Principled BSDF"]
        tc=nt.nodes.new("ShaderNodeTexCoord"); wv_=nt.nodes.new("ShaderNodeTexWave"); wv_.bands_direction='X'; wv_.inputs["Scale"].default_value=3.0; nt.links.new(tc.outputs["Object"],wv_.inputs["Vector"])
        cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation='CONSTANT'; cr.color_ramp.elements[0].color=(0.95,0.95,0.97,1); cr.color_ramp.elements[1].position=0.75; cr.color_ramp.elements[1].color=(0.35,0.55,0.85,1)
        nt.links.new(wv_.outputs["Fac"],cr.inputs[0]); nt.links.new(cr.outputs[0],bb.inputs["Base Color"]); bb.inputs["Roughness"].default_value=0.85; bb.inputs["Sheen Weight"].default_value=0.6
        nzp=nt.nodes.new("ShaderNodeTexNoise"); nzp.inputs["Scale"].default_value=60; nt.links.new(tc.outputs["Object"],nzp.inputs[0]); bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.2; nt.links.new(nzp.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs[0],bb.inputs["Normal"])
        pl=sph((0,1.2,0.35+1.6*(1-f)**2),(1.0,0.6,0.32*(0.85+0.15*f)),PC,40)
        camera(lerp((0.3,-3.0,1.5),(0.1,-2.6,1.3),eo(f)),(0,0.6,0.4),lens=34,fstop=4.0)
    else:             # wipe the phone: a cloth sweeps across a small phone screen, a sparkle where it passed
        f=ss2((tz-23.7)/1.2)
        cheek(); set_lights(c=(0,0,0.3),d=6.0)
        pimple("pt","black",(-1.1,0.4,0),op=0,mood="happy",look=(0.6,0.3))
        PH=pm("phoneB",(0.03,0.03,0.035),0.3,coat=0.6); SC=pm("phoneS",(0.10,0.18,0.28),0.15,coat=0.8)
        box("phone",(0.5,0.3,0.06),(0.9,1.8,0.1),PH,0.12,rot=(0,0,0.25)); box("phoneScr",(0.5,0.3,0.115),(0.8,1.66,0.01),SC,0.08,rot=(0,0,0.25))
        CL=pm("clothM",(0.35,0.75,0.85),0.9,bumps=(('noise',80,0.5,None),))
        box("cloth",(wv(1.4,-0.3,f),wv(0.9,-0.2,f),0.16),(0.7,0.55,0.08),CL,0.05,rot=(0.1,0.05,0.4))
        camera(lerp((0.9,-2.2,2.3),(0.6,-1.8,2.0),eo(f)),(0.4,0.3,0.1),lens=34,fstop=4.0)
elif SCN==4:   # "go on, squeeze me" -- two big fingertips creep in; "no." -- they pull back
    cheek(); set_lights(c=(0,0,0.3),d=5.0)
    no=next(c for c in CAST if c["id"]=="N2"); after=max(0.0,TV-no["t0"]) if TV>=0 else 0.0
    pimple("pw","white",(0,0,0),op=talk("white"),mood="smug",look=(0,0.4))
    gap=0.85-0.28*ss2(U/0.7)+2.0*ss2(after/0.5)
    fingertip("fl",(-gap,0,0.36),-1,lift=4); fingertip("fr",(gap,0,0.36),1,lift=4)
    cp=lerp((0.3,-4.4,1.3),(0.1,-3.8,1.1),eo(U)); camera(cp,(0,0,0.4),lens=30,fstop=3.6)
elif SCN==5:   # the pimple patch flies in and lands: "I suck you dry overnight." "hey, that's my juice!"
    cheek(); set_lights(c=(0,0,0.3),d=5.0)
    land=ss2((U-0.05)/0.45); ab=ss2((U-0.55)/0.4)
    pimple("pw","white",(0,0,0),k=1.0-0.12*ab,op=talk("white"),mood=("sad" if U>0.5 else "smug"),look=(0,0.5))
    patch("pp","white",(0,0,0),land=land,op=talk("patch"),absorb=ab,k=1.0-0.12*ab)
    cp=lerp((0.8,-3.0,1.4),(0.35,-2.3,0.9),eo(U)); camera(cp,(0,0,0.38),lens=40,fstop=3.4)
elif SCN==6:   # "why does the white one go first?" "I'm the famous one." -- the white one in the spotlight
    cheek(); set_lights(c=(-3.2,0,0.3),d=6.0)
    l=light('SPOT',(-3.2,-1.5,3.5),300,(1,0.95,0.85)); aim(l,(-3.2,0,0.3)); l.data.spot_size=math.radians(30); l.data.spot_blend=0.6
    o=ops_now(); lineup(o,["happy","sad","angry","sad","sleepy"],look=(0.2,0.2),shades=ss2((U-0.35)/0.25))
    cp=lerp((-1.6,-4.2,1.3),(-2.6,-2.3,0.75),eo(U)); camera(cp,(-3.0,0.0,0.36),lens=42,fstop=2.8)
elif SCN==7:   # salicylic acid: "you again? dissolved." -- drops fall, the white top melts away
    cheek(); set_lights(c=(0,0,0.4),d=5.5)
    hop=ss2(U/0.25); tilt=-24*ss2((U-0.3)/0.15)*(1-ss2((U-0.8)/0.15)); melt=ss2((U-0.45)/0.35)
    pimple("pw","white",(0,0,0),k=1.0-0.35*melt,squash=1.0-0.45*melt,op=talk("white"),mood="sad",look=(0.6,0.6),tint=tuple(a+(b-a)*melt for a,b in zip(KIND["white"]["c1"],(0.86,0.62,0.52))))
    bx=1.85-0.6*hop; dropper("ds",(bx,0.05,0.18*math.sin(math.pi*hop)),sc=0.72,tilt=tilt,op=talk("sal"),mood="smug",squeeze=ss2((U-0.45)/0.1)*(1-ss2((U-0.62)/0.1)))
    bpy.context.view_layer.update(); ds_=bpy.data.objects["ds"]; neck=ds_.matrix_world@Vector((-0.34-0.05,0,1.16)); top=Vector((0.05,0,0.62*(1-0.2*melt)))
    for j in range(5):          # drops leave the dropper's neck and land on the white top
        t0=0.47+0.06*j; f=(U-t0)/0.12
        if 0<f<1: q=neck.lerp(top,f)+Vector((0,0,0.25*math.sin(math.pi*f))); drop("d%d"%j,tuple(q),s=0.04)
    if melt>0.05:   # the drops spread on the pimple as a wet sheen
        sph((0,0,0.62*(1-0.35*melt)*(1-0.45*melt)*0.92),(0.30,0.30,0.05),pm("dropS2",(0.95,0.85,0.55),0.03,trans=0.8,ior=1.33),20)
    cp=lerp((1.0,-3.9,1.4),(0.75,-3.4,1.15),eo(U)); camera(cp,(0.6,0,0.55),lens=38,fstop=4.0)
elif SCN==8:   # benzoyl peroxide: "I'm red, swollen and full of bacteria." -- one dot, bacteria gone
    cheek(); set_lights(c=(0,0,0.4),d=5.5)
    z_=next(c for c in CAST if c["id"]=="Z"); n5=next(c for c in CAST if c["id"]=="N5")
    tz=(TV-n5["t0"]) if TV>=0 else 0.0
    arrive=ss2(tz/0.9); dab=ss2((tz-2.0)/0.4); gone=ss2((tz-2.6)/1.2); calm=ss2((tz-2.8)/1.6)
    red=tuple(a+(b-a)*0.65*calm for a,b in zip(KIND["red"]["c1"],(0.86,0.50,0.42)))
    pimple("pr","red",(0,0,0),k=1.0-0.15*calm,op=talk("red"),mood=("angry" if calm<0.5 else "sad"),look=(0.4,0.3),tint=red)
    germs((0,0,0),9,1.0-gone,rad=1.05,ph=U*6)
    if dab>0: sph((0,0,0.70*(1-0.15*calm)-0.01),(0.10*dab,0.10*dab,0.05*dab),pm("creamM",(0.97,0.97,0.95),0.35,sss=0.2),20)
    lean=-40*ss2((tz-1.4)/0.5)*(1-ss2((tz-2.5)/0.5))
    cream_tube("bt",(1.9-0.7*arrive,0.0,0.15*math.sin(math.pi*arrive)),tilt=lean,op=talk("benz"),mood="smug")
    cp=lerp((-0.4,-3.4,1.5),(0.3,-2.6,1.1),eo(U)); camera(cp,(0.3,0,0.5),lens=40,fstop=3.6)
elif SCN==9:   # "where are the tiny bumps?" -- stuck under the skin; retinol pushes them out slowly
    t2=next(c for c in CAST if c["id"]=="E"); n6=next(c for c in CAST if c["id"]=="N6")
    rise=0.0 if TV<0 else ss2((TV-n6["t0"])/1.2)*0.6+0.4*ss2((TV-t2["t0"]-1.0)/3.0)
    cheek(dent=[(0,0.1,0.55,0.04)]); set_lights(c=(0,0,0.25),d=5.0)
    tiny_cluster("pt",(0,0.1,0),k=1.8,ops=(talk("tiny"),)*3,rise=rise,mood="sad")
    arrive=0.0 if TV<0 else ss2((TV-t2["t0"]+0.8)/0.8)
    serum("rs",(1.7-0.5*arrive,0.25,0.0),op=talk("ret"),mood="happy",press=ss2((TV-t2["t0"]-0.6)/0.2)*(1-ss2((TV-t2["t0"]-1.0)/0.2)) if TV>=0 else 0.0,rz=math.radians(-25))
    cp=lerp((-0.3,-3.6,1.3),(0.45,-3.1,1.0),eo(U)); camera(cp,(0.5,0.1,0.32),lens=38,fstop=3.6)
elif SCN==10:  # the deep one: "no cream reaches me." -- cream bounces off; the dermatologist steps in
    cheek(); set_lights(c=(0,0,0.3),d=6.0)
    n8=next(c for c in CAST if c["id"]=="N8"); tn=(TV-n8["t0"]) if TV>=0 else 99
    pimple("pd","deep",(0,0.2,0),op=talk("deep"),mood="sleepy",look=(0.5*ss2(tn/0.6),0.1))
    Pd=KIND["deep"]; _,rfd=dome_prof(Pd["H"],Pd["R"],F=0.35)
    def zon(rr):
        z=0.0
        for _ in range(40):
            if rfd(z)>rr: z+=Pd["H"]/40
        return z
    for j in range(3):     # cream dollops land on top and slide down the sides: always touching, never floating
        f=max(0.0,min(1.0,U*1.4-0.25*j))
        if f<=0: continue
        sd=(-1,1,-1)[j]; rr=0.05+(Pd["R"]*1.05)*ss2(f); ang=sd*(0.5+0.3*j)
        x,y=rr*math.cos(ang)*sd,0.2-0.25+rr*math.sin(abs(ang))*-0.6
        sph((x,0.2-0.18*j*ss2(f),zon(rr)+0.03),(0.09,0.08,0.045+0.02*(1-f)),pm("creamM2",(0.97,0.96,0.93),0.35,sss=0.2),18)
    come=ss2(tn/0.8); doctor("doc",(2.9-1.0*come,0.3,0.0),op=talk("nar") if tn>0 else 0.0,wave=ss2((tn-0.8)/0.4),rz=math.radians(-30))
    cp=lerp((-0.2,-3.9,1.4),(0.6,-3.6,1.3),eo(U)); camera(cp,(0.35+0.5*come,0.2,0.45),lens=32,fstop=3.6)
elif SCN==16:  # the split point (Levi 17.12, two parts): the white one has just melted flat and smiles; the camera slides on to the
               # three still left (red, tiny, deep), who look at each other, then at us -- "and what about the rest?" / "three are left"
    cheek(); set_lights(c=(0,0,0.3),d=7.0)
    P2=os.environ.get("PART")=="2"     # part 2: the white melts on "הלבן כבר נמס", then we slide on; part 1: it is already flat (salicylic just did it)
    melt=ss2((U-0.30)/0.28) if P2 else 1.0; kw=0.9-0.55*melt
    gl=ss2((U-0.30)/0.25); gc=ss2((U-0.62)/0.2)
    lk=(0.55*(1-gl)-0.45*gl*(1-gc),0.25+0.1*gc) if U<0.62 else (0.0,0.45)
    lineup([0]*5,["happy","happy","angry","sad","sleepy"],look=lk,treat={"white":kw,"black":0.8})
    m=ss2((U-0.52)/0.36) if P2 else ss2((U-0.08)/0.55); pin=ss2((U-0.80)/0.20)        # slide right and pull back until red, tiny and deep all sit in frame, then a small push-in
    x=X5[0]+(1.7-X5[0])*m
    cp=(x*(0.92-0.12*m),-3.7-3.0*m+0.22*pin,1.2+0.75*m-0.06*pin); camera(cp,(x,0.1,0.32+0.06*m),lens=31,fstop=3.6+2.4*m)
elif SCN==11:  # every pimple has its own fix: all of them with their products
    cheek(); set_lights(c=(0,1.0,0.4),d=8.0)
    lineup([0]*5,["happy","happy","happy","happy","happy"],look=(0,0.3),treat={"white":0.75,"red":0.85,"redtint":(0.86,0.45,0.38)})
    dropper("ds",(X5[0]+0.4,1.3,0),op=0,mood="happy",rz=math.radians(-10)); cream_tube("bt",(X5[2]+0.5,1.4,0),mood="happy",rz=math.radians(-10))
    serum("rs",(X5[3]+0.4,1.4,0),mood="happy"); doctor("doc",(X5[4]+0.6,1.5,0),wave=0.5)
    patch("pp","white",(X5[1]-0.1,1.5,0.02),land=1.0,k=0.5)
    x=-2.6+5.4*ss2(U); camera((x*0.9,-4.8,2.1),(x,0.7,0.7),lens=30,fstop=4.5)
elif SCN==12:  # the whisper: "one little squeeze won't hurt..." -- the fingertips creep back in (loops to the start)
    cheek(); set_lights(c=(0,0,0.3),d=4.5)
    pimple("pw","white",(0,0,0),op=0.6*talk("white"),mood="smug",look=(0,0.4))
    gap=0.95-0.38*ss2(U); fingertip("fl",(-gap,0,0.5),-1,lift=12); fingertip("fr",(gap,0,0.5),1,lift=12)
    cp=lerp((0.0,-2.5,0.75),(0.0,-2.1,0.65),eo(U)); camera(cp,(0,0,0.38),lens=34,fstop=2.6)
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
