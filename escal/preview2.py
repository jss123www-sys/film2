# preview v2: bigger, real-proportion mall escalator between two mall floors, simple black tag on the side cladding
import os, math
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'..','solar','scenes.py')).read().split("# ---------------- the roof ----------------")[0])
exec(open(os.path.join(HERE,'model.py')).read())
S.view_settings.exposure=-0.75
escalator(os.path.join(HERE,"tag.png")); mall_wall()
# mall touches: planters, a bench, a shopping bag riding a step
def planter(x,y,z):
    lathe("pot",[(0,0),(1.0,0),(1.15,1.6),(1.25,1.7),(0,1.65)],mat("potw",(0.2,0.2,0.21),0.4,coat=0.3),(x,y,z),seg=40)
    rr=random.Random(int(x*7+y))
    for k in range(60): sph((x+rr.uniform(-1.0,1.0),y+rr.uniform(-1.0,1.0),z+rr.uniform(1.8,4.6)),(rr.uniform(0.22,0.4),rr.uniform(0.22,0.4),rr.uniform(0.1,0.18)),mat("lf%d"%(k%5),(0.03+0.01*(k%3),0.16+0.04*(k%5),0.04),0.5,coat=0.3),10)
planter(XN0-2.5,-6.5,Z0); planter(XN1+2.0,6.0,Z0+RISE)
xb=XA+5*0.82; obox("bag",(xb,1.1,zpath(xb)+0.85),(1.1,0.6,1.5),mat("bagM",(0.75,0.08,0.12),0.6),0.05)
tubePoly(catmull([(xb-0.3,1.1,zpath(xb)+1.55),(xb,1.1,zpath(xb)+2.2),(xb+0.3,1.1,zpath(xb)+1.55)],6),0.05,dark)
k=light('AREA',(-30,-34,34),3200,(1.0,0.88,0.72),size=16); aim(k,(0,0,6)); k['keepgloss']=1
f=light('AREA',(30,-20,18),700,(0.7,0.8,1.0),size=14); aim(f,(0,0,6))
sb=light('AREA',(0,-6,44),900,(1,0.97,0.92),size=34); sb['keepgloss']=1
CX=float(os.environ.get("CX","-26")); CY=float(os.environ.get("CY","-30")); CZ=float(os.environ.get("CZ","7"))
camera(Vector((CX,CY,CZ)),Vector((float(os.environ.get("TX","1")),0,float(os.environ.get("TZ","6.5")))),lens=float(os.environ.get("LENS","24")),fstop=8.0)
for _o in bpy.data.objects:
    if _o.type=='LIGHT': _o.visible_camera=False
S.cycles.samples=SMP
for _o in list(bpy.data.objects):
    if os.environ.get("HIDE") and _o.name.split(".")[0] in os.environ["HIDE"].split(","): bpy.data.objects.remove(_o,do_unlink=True)
if os.environ.get("NORENDER"): print("BUILD OK")
else: bpy.ops.render.render(write_still=True)
