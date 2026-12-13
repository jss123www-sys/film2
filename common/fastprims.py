# Fast primitives: the same box / cyl / sph as rice/lib.py and maglev/scenes_t.py, built with bmesh instead of bpy.ops.
# bpy.ops primitives cost ~60 ms each and get slower as the scene grows (a 1000-box city took ~65 s to build);
# these build the same mesh, UVs, smoothing, bevel and material in ~1 ms. The new object is made active, as bpy.ops did.
import bpy, bmesh
from mathutils import Matrix
def _mk(name,bm,loc,rot,smooth):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=rot
    bpy.context.view_layer.objects.active=o
    return o
def box(name,loc,size,m,bw=0.0,rot=(0,0,0)):
    bm=bmesh.new(); bm.loops.layers.uv.new()
    bmesh.ops.create_cube(bm,size=1.0,matrix=Matrix.Diagonal((size[0],size[1],size[2],1.0)),calc_uvs=True)
    o=_mk(name,bm,loc,rot,False)
    if bw: bevel(o,bw)
    return put(o,m)
def cyl(loc,r,h,m,rot=(0,0,0),seg=48):
    bm=bmesh.new(); bm.loops.layers.uv.new()
    bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=seg,radius1=r,radius2=r,depth=h,calc_uvs=True)
    return put(_mk("Cylinder",bm,loc,rot,True),m)
def sph(loc,sc,m,seg=24):
    bm=bmesh.new(); bm.loops.layers.uv.new()
    bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1.0,calc_uvs=True)
    o=_mk("Sphere",bm,loc,(0,0,0),True); o.scale=sc
    return put(o,m)
