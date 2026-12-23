# kit for the Israeli street (round 4). Exec'd by scenes4.py after the helpers. Units: metres, street runs along x, camera side is -y.
FONT=os.path.join(MD,"fonts","DejaVuSans-Bold.ttf")
def ironW(name="ironW",base=(0.045,0.04,0.037),rust=0.35):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    ao=nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=0.03; ao.samples=8
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=18; nz.inputs["Detail"].default_value=8
    nz2=nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value=220; nz2.inputs["Detail"].default_value=6
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.52; cr.color_ramp.elements[1].position=0.68
    cr.color_ramp.elements[0].color=(*base,1); cr.color_ramp.elements[1].color=(0.30,0.11,0.04,1)          # iron -> rust
    tc=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"],nz.inputs["Vector"]); nt.links.new(tc.outputs["Object"],nz2.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"],cr.inputs[0])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
    cr2=nt.nodes.new("ShaderNodeValToRGB"); cr2.color_ramp.elements[0].position=0.15; cr2.color_ramp.elements[1].position=0.9
    cr2.color_ramp.elements[0].color=(0.15,0.12,0.09,1); cr2.color_ramp.elements[1].color=(1,1,1,1)         # dirt in the grooves
    nt.links.new(ao.outputs["AO"],cr2.inputs[0]); nt.links.new(cr.outputs["Color"],mx.inputs[6]); nt.links.new(cr2.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.35; bp.inputs["Distance"].default_value=0.01; nt.links.new(nz2.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    b.inputs["Metallic"].default_value=0.45; b.inputs["Roughness"].default_value=0.7; return m
def etext(s,loc,size,depth,m,rot=(0,0,0),bold=True):
    c=bpy.data.curves.new("t","FONT"); c.body=s[::-1]; c.font=bpy.data.fonts.load(FONT); c.size=size; c.extrude=depth; c.align_x='CENTER'; c.align_y='CENTER'
    o=bpy.data.objects.new("t",c); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(m); return o
def studs(r,n_rings,th,M,r0=0.35,r1=0.86,stud=0.012,skip=None):
    for i in range(n_rings):
        rr=r*(r0+(r1-r0)*i/(n_rings-1)); n=max(6,int(2*math.pi*rr/(stud*4.2)))
        for k in range(n):
            a=2*math.pi*k/n+(i%2)*math.pi/n; x,y=rr*math.cos(a),rr*math.sin(a)
            if skip and skip(x,y): continue
            cyl((x,y,th/2+th*0.10),stud*r/0.3,th*0.22,M,seg=8)
def cover_w(r=0.3,txt="ביוב",city="תל אביב"):
    th=r*0.17; M=ironW()
    cyl((0,0,0),r,th,M,seg=96)
    tor((0,0,th/2),r*0.93,th*0.13,M,seg=96,rs=8)
    tor((0,0,th/2),r*0.30,th*0.10,M,seg=64,rs=8); tor((0,0,th/2),r*0.88,th*0.08,M,seg=96,rs=8)
    for sx in (-1,1): box("pick",(sx*r*0.62,0,th*0.3),(r*0.16,r*0.045,th*0.25),pm("pickH",(0.004,0.004,0.004),0.9),0.0)
    studs(r,5,th,M,0.46,0.82,0.0075,skip=lambda x,y: abs(y)<r*0.30 and abs(x)<r*0.62)
    etext(txt,(0,r*0.11,th/2+0.001),r*0.46,th*0.14,M); etext(city,(0,-r*0.20,th/2+0.001),r*0.17,th*0.12,M)
def cover_sqw(a=0.3,txt="ביוב",city="תל אביב"):
    th=a*0.17; M=ironW()
    box("sqc",(0,0,0),(a*2,a*2,th),M,th*0.15)
    box("sqr",(0,0,th/2),(a*1.86,a*1.86,th*0.12),M,th*0.05)
    for k in range(-5,6):
        for sx in (1,-1): box("sr",(0,k*a*0.16,th*0.6),(a*1.75,a*0.028,th*0.16),M,0.0,rot=(0,0,0)) if sx==1 else box("sr2",(k*a*0.16,0,th*0.6),(a*0.028,a*1.75,th*0.16),M,0.0)
    box("plq",(0,0,th*0.58),(a*1.2,a*0.6,th*0.18),M,0.0); etext(txt,(0,a*0.07,th*0.68),a*0.30,th*0.1,M); etext(city,(0,-a*0.17,th*0.68),a*0.13,th*0.1,M)
# ---------------- street
def tilemat(name="tilesW",c1=(0.52,0.50,0.46),c2=(0.45,0.43,0.40),scale=1.0,bw=0.4):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    br=nt.nodes.new("ShaderNodeTexBrick"); tc=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"],br.inputs["Vector"])
    br.inputs["Color1"].default_value=(*c1,1); br.inputs["Color2"].default_value=(*c2,1); br.inputs["Mortar"].default_value=(0.2,0.19,0.18,1)
    br.inputs["Scale"].default_value=1.0/bw; br.inputs["Mortar Size"].default_value=0.012; br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=1.0; br.inputs["Bias"].default_value=0.0
    br.offset=0.0
    nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=40; nt.links.new(tc.outputs["Object"],nz.inputs["Vector"])
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=0.5
    nt.links.new(br.outputs["Color"],mx.inputs[6]); nt.links.new(nz.outputs["Color"],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.9
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=0.4; bp.inputs["Distance"].default_value=0.01; nt.links.new(br.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
def road(xw=60,y0=-6.0,y1=3.0):
    A=pm("asphN",(0.13,0.125,0.12),0.9,bumps=(('noise',260,0.5,None),('noise',1500,0.5,None),('voro',900,0.15,None)))
    box("road",((0),(y0+y1)/2,-0.05),(xw,y1-y0,0.1),A,0.0)
    rr=random.Random(4)
    for i in range(14):                       # patched asphalt
        w=rr.uniform(0.5,1.8); d=rr.uniform(0.3,0.9); tone=rr.uniform(0.10,0.15)
        box("patch",(rr.uniform(-8,8),rr.uniform(y0+0.4,y1-0.4),0.002),(w,d,0.004),pm("patchM",(tone,tone*0.97,tone*0.93),0.85,bumps=(('noise',500,0.4,None),)),0.0,rot=(0,0,rr.uniform(-0.1,0.1)))
    for i in range(30): box('crk',(rr.uniform(-8,8),rr.uniform(y0+0.3,y1-0.3),0.004),(rr.uniform(0.4,2.2),0.012,0.004),pm('crkM',(0.015,0.015,0.015),0.6),0.0,rot=(0,0,rr.uniform(-0.6,0.6)))
def sidewalk(y_curb,w=4.0,xw=60):
    box("curb",(0,y_curb,0.07),(xw,0.22,0.16),pm("curbM",(0.62,0.60,0.56),0.85,bumps=(('noise',200,0.3,None),)),0.01)
    box("curbP",(0,y_curb-0.12,0.09),(xw,0.03,0.12),pm("curbRed",(0.55,0.08,0.06),0.8),0.0) if False else None
    box("walk",(0,y_curb+0.11+w/2,0.05),(xw,w,0.1),tilemat(),0.0)
WIN=lambda: pm("winG",(0.02,0.035,0.05),0.12,spec=0.9)
def facade(x,y,w,floors,fh=3.0,col=(0.82,0.76,0.64),bay=3.3,seed=1,shops=True):
    """front of an Israeli apartment block facing -y; x,y = centre of the front face on the ground"""
    rr=random.Random(seed); H=floors*fh; d=8.0
    PL=pm("plast%d"%seed,col,0.9,bumps=(('noise',60,0.25,None),('noise',500,0.35,None),('voro',900,0.1,None)))
    box("blk",(x,y+d/2,H/2),(w,d,H),PL,0.0)
    FR=pm("frameW",(0.85,0.85,0.83),0.6); SH=pm("shutT",(0.62,0.50,0.30),0.7,bumps=(('noise',900,0.3,None),)); CONC=pm("balc",(0.70,0.68,0.64),0.9)
    n=int(w//bay)
    for f in range(floors):
        z=f*fh
        for i in range(n):
            cx=x-w/2+bay*(i+0.5)
            if f==0 and shops:
                if i%2==0: box("shopw",(cx,y-0.01,1.4),(bay*0.8,0.04,2.0),WIN(),0.0); box("shutB",(cx,y-0.04,2.9),(bay*0.8,0.08,0.24),SH,0.0)
                else: box("door",(cx,y-0.01,1.1),(1.1,0.06,2.2),pm("doorM",(0.3,0.32,0.34),0.5),0.0)
                continue
            box("win",(cx,y-0.01,z+1.65),(1.5,0.05,1.3),WIN(),0.0); box("wfr",(cx,y-0.03,z+1.65),(1.62,0.03,1.42),FR,0.0) if False else None
            box("wsill",(cx,y-0.08,z+0.95),(1.7,0.16,0.07),FR,0.0)
            sh=rr.random()
            if sh<0.5: box("shut",(cx,y-0.05,z+1.65+rr.uniform(0.15,0.65)),(1.5,0.06,rr.uniform(0.2,0.7)),SH,0.0)         # tris half raised
            if i%2==0:
                box("balc",(cx+bay*0.0,y-0.55,z+0.06),(bay*0.9,1.1,0.12),CONC,0.0); box("rail",(cx,y-1.08,z+0.62),(bay*0.9,0.04,1.0),pm("railM",(0.25,0.25,0.27),0.5),0.0)
                if rr.random()<0.5: box("laundry",(cx+0.2,y-0.9,z+1.0),(0.7,0.02,0.5),pm("clothM",(0.8,0.3,0.25),0.9),0.0)
            if rr.random()<0.25: box("ac",(cx+0.9,y-0.3,z+0.5),(0.8,0.35,0.5),pm("acM",(0.85,0.85,0.84),0.6),0.02)
    box("roofB",(x,y+d/2,H+0.15),(w+0.1,d+0.1,0.3),CONC,0.0)
    for k in range(2):                         # solar boiler: tank + panel
        bx=x-w/2+3+k*4.0
        cyl((bx,y+3,H+0.7),0.28,1.2,pm("tankSW",(0.85,0.86,0.88),0.4),rot=(0,math.radians(90),0),seg=24); box("panel",(bx,y+3.9,H+0.5),(1.2,1.4,0.06),pm("panelB",(0.05,0.09,0.18),0.2),0.0,rot=(math.radians(-25),0,0))
def pcar(x,y,rz=0.0,col=(0.55,0.6,0.65),s=1.0):
    P=pm("carP%d"%int(col[0]*100),col,0.25,spec=0.9); G=pm("carG",(0.02,0.03,0.04),0.1,spec=1.0)
    def at(dx,dy,dz): c,sn=math.cos(rz),math.sin(rz); return (x+(dx*c-dy*sn)*s,y+(dx*sn+dy*c)*s,dz*s)
    box("cb",at(0,0,0.58),(4.2*s,1.75*s,0.62*s),P,0.1*s,rot=(0,0,rz)); box("ct",at(-0.2,0,1.12),(2.2*s,1.58*s,0.5*s),P,0.2*s,rot=(0,0,rz)); box("bmp",at(2.05,0,0.42),(0.18*s,1.7*s,0.22*s),pm("bump",(0.02,0.02,0.02),0.6),0.05*s,rot=(0,0,rz)); box("hl",at(2.1,0.6,0.7),(0.06*s,0.3*s,0.1*s),emat("hlE",(1,0.95,0.8),6.0),0.0,rot=(0,0,rz)); box("hl",at(2.1,-0.6,0.7),(0.06*s,0.3*s,0.1*s),emat("hlE",(1,0.95,0.8),6.0),0.0,rot=(0,0,rz))
    box("cg",at(-0.2,0,1.14),(2.0*s,1.64*s,0.34*s),G,0.12*s,rot=(0,0,rz)); box("cg2",at(-0.2,0,1.14),(2.24*s,1.5*s,0.34*s),G,0.12*s,rot=(0,0,rz))
    for dx in (-1.35,1.35):
        for dy in (-0.82,0.82):
            p=at(dx,dy,0.33); tor(p,0.27*s,0.1*s,pm("tireC",(0.012,0.012,0.013),0.85),rot=(math.radians(90),0,rz),seg=32,rs=10); o=cyl(p,0.2*s,0.14*s,pm("rimC",(0.16,0.16,0.17),0.45),rot=(math.radians(90),0,rz),seg=20)
            for q in o.data.polygons: q.use_smooth=False
    return
def pole_sign(x,y,col=(0.1,0.25,0.65)):
    cyl((x,y,1.6),0.035,3.2,pm("poleM",(0.45,0.45,0.47),0.5),seg=12)
    cyl((x,y-0.06,2.9),0.28,0.02,pm("signB",col,0.4),rot=(math.radians(90),0,0),seg=40); cyl((x,y-0.07,2.9),0.22,0.02,pm("signW",(0.9,0.9,0.9),0.4),rot=(math.radians(90),0,0),seg=40)
    cyl((x,y-0.08,2.9),0.17,0.02,pm("signB",col,0.4),rot=(math.radians(90),0,0),seg=40)
def tree_f(x,y,h=5.0,seed=1):
    rr=random.Random(seed); cyl((x,y,h*0.3),0.15,h*0.6,pm("barkT",(0.18,0.13,0.09),0.95),seg=10)
    G=pm("leafF",(0.06,0.17,0.05),0.85,bumps=(('noise',50,0.6,None),))
    for i in range(9): sph((x+rr.uniform(-1.3,1.3),y+rr.uniform(-1.0,1.0),h*0.78+rr.uniform(-0.6,0.9)),(rr.uniform(0.9,1.5),rr.uniform(0.9,1.5),rr.uniform(0.8,1.2)),G,12)
def lite4():
    S2=light('SUN',(0,0,10),4.5,(1.0,0.70,0.42)); S2.rotation_euler=(math.radians(72),0,math.radians(-48))
def worldW(): wenv((0.32,0.52,0.92),(1.0,0.80,0.58),(0.25,0.22,0.2),1.15)
def street_bg(xs=0.0,sw_y=2.6,with_cars=True):
    """road + curb + sidewalk + buildings + trees + cars + signs. camera usually at -y looking +y."""
    road(80,-9.0,sw_y-0.1); sidewalk(sw_y,4.0,80)
    facade(xs-6,sw_y+5.2,22,5,seed=3); facade(xs+14,sw_y+5.2,18,5,col=(0.88,0.84,0.76),seed=5); facade(xs-26,sw_y+5.2,20,4,col=(0.78,0.7,0.58),seed=7)
    tree_f(xs-2.5,sw_y+1.2,5.5,2); tree_f(xs+7,sw_y+1.2,5.0,3); pole_sign(xs+3.2,sw_y+0.6)
    if with_cars: pcar(xs-5.5,sw_y-1.35,0.0,(0.72,0.72,0.74)); pcar(xs+1.0,sw_y-1.35,0.0,(0.12,0.2,0.4)); pcar(xs+8.5,sw_y-1.35,0.0,(0.6,0.12,0.1))
