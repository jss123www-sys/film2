# preview: a small mall escalator on the signature table with the channel tag sprayed along its side cladding
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','solar','scenes.py')).read().split("# ---------------- the roof ----------------")[0])
S.view_settings.exposure=-0.8
A=math.radians(30); X0,X1=-10.0,10.0; ZB=2.6; RISE=(X1-X0)*math.tan(A); HC=3.2   # incline 30 deg, cladding height
steelC=brushed("clad",(0.62,0.62,0.64),0.26,'X'); dark=mat("dk",(0.03,0.03,0.035),0.5,metal=0.4)
stepM=brushed("step",(0.35,0.36,0.38),0.35,'Y'); yel=mat("yel",(0.9,0.62,0.05),0.4,coat=0.3)
rail=mat("rail",(0.015,0.015,0.017),0.3,coat=0.6); glassB=glass("bal",(0.85,0.92,0.9),0.02)
def prism(name,pts,y0,y1,m):
    me=bpy.data.meshes.new(name); bm_=bmesh.new()
    f=[bm_.verts.new((x,y0,z)) for x,z in pts]; b=[bm_.verts.new((x,y1,z)) for x,z in pts]; n=len(pts)
    bm_.faces.new(f[::-1]); bm_.faces.new(b)
    for i in range(n): bm_.faces.new((f[i],f[(i+1)%n],b[(i+1)%n],b[i]))
    bm_.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    bv=o.modifiers.new("b","BEVEL"); bv.width=0.06; bv.segments=3; return o
low=[(-17,0),(X0,0),(X1,RISE),(17,RISE),(17,RISE+HC),(X1,RISE+HC),(X0,HC),(-17,HC)]
for y0,y1 in ((-3.4,-3.0),(3.0,3.4)): prism("clad",low,y0,y1,steelC)
prism("under",[(-17,0),(X0,0),(X1,RISE),(17,RISE),(17,RISE-0.01),(X1,RISE-0.01)],-3.0,3.0,dark) if False else None
# steps: grooved treads with a yellow edge line, following the incline, flat at the landings
n=int((X1-X0)/1.0)
for i in range(-6,n+6):
    x=X0+i*1.0+0.5
    if x<X0: z=HC-0.05
    elif x>X1: z=RISE+HC-0.05
    else: z=HC+(math.floor((x-X0)/1.0)+1)*math.tan(A)*1.0-0.05
    obox("tread",(x,0,z-0.12),(0.98,5.8,0.24),stepM,0.03); obox("edge",(x+0.42,0,z+0.005),(0.12,5.8,0.02),yel,0.0)
    if X0<=x<=X1: obox("riser",(x-0.48,0,z-0.32),(0.06,5.8,math.tan(A)),stepM,0.0)
    for g in range(-12,13,3): obox("groove",(x,g*0.2,z+0.002),(0.95,0.04,0.01),dark,0.0)
for xx,zz in ((X0-6.5,HC),(X1+6.5,RISE+HC)): obox("plate",(xx,0,zz-0.02),(1.6,6.6,0.08),brushed("pl",(0.5,0.5,0.52),0.3,'Y'),0.02)
# glass balustrades and black handrails on both sides
for y in (-3.2,3.2):
    prism("glassP",[(-15.5,HC+0.3),(X0,HC+0.3),(X1,RISE+HC+0.3),(15.5,RISE+HC+0.3),(15.5,RISE+HC+3.0),(X1,RISE+HC+3.0),(X0,HC+3.0),(-15.5,HC+3.0)],y-0.06,y+0.06,glassB)
    tubePoly(catmull([(-16.5,y,HC+2.2),(-15.7,y,HC+3.15),(X0,y,HC+3.15),(X1,y,RISE+HC+3.15),(15.7,y,RISE+HC+3.15),(16.5,y,RISE+HC+2.2)],8),0.22,rail)
# the tag: a decal sprayed along the slope of the near cladding
bpy.ops.mesh.primitive_plane_add(size=1,location=(0.6,-3.43,RISE/2+HC*0.48)); d=bpy.context.object
d.scale=(13.0,13.0*900/2400,1); d.rotation_euler=(math.radians(90),-math.radians(22),0)
m,nt,b=nodes_mat("tag"); im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(HERE,"tag.png"))
nt.links.new(im.outputs["Color"],b.inputs["Base Color"]); nt.links.new(im.outputs["Alpha"],b.inputs["Alpha"]); b.inputs["Roughness"].default_value=0.55; b.inputs["Coat Weight"].default_value=0.15
d.data.materials.append(m)
# a few mall touches: potted plant at the bottom landing, a shopping bag on the step
lathe("pot",[(0,0),(1.0,0),(1.2,1.8),(1.3,1.9),(0,1.85)],mat("potw",(0.75,0.73,0.7),0.4,coat=0.3),(-19.5,-5.5,0),seg=40)
rr=random.Random(3)
for k in range(12): sph((-19.5+rr.uniform(-0.8,0.8),-5.5+rr.uniform(-0.8,0.8),rr.uniform(2.4,4.5)),(rr.uniform(0.6,0.9),)*3,mat("lf%d"%k,(0.05,0.22+0.05*(k%3),0.06),0.6),16)
obox("bag",(3.0,0.8,HC+7*math.tan(A)+0.9),(1.2,0.7,1.6),mat("bagM",(0.6,0.08,0.12),0.6),0.05)
k=light('AREA',(-22,-30,30),2400,(1.0,0.88,0.72),size=14); aim(k,(0,0,6)); k['keepgloss']=1
f=light('AREA',(26,-16,16),650,(0.7,0.8,1.0),size=12); aim(f,(0,0,6))
sb=light('AREA',(0,-8,40),700,(1,0.97,0.92),size=30); sb['keepgloss']=1
camera(Vector((-9.0,-27.0,13.0)),Vector((0.5,-1.0,8.2)),lens=27,fstop=7.0)
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False
S.cycles.samples=SMP
bpy.ops.render.render(write_still=True)
