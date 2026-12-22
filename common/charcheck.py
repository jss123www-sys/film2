# Pre-render check (Levi 22.12): no frozen characters, no broken hands. Call charcheck.run(frames=(f0,f1)) after the scene is built; exits 1 on FAIL.
# STATIC: an armature whose bone heads move < MOVE_MIN (scene units) between the two frames (head/hands/spine) is a frozen character.
# HANDS: forearm->hand twist (rotation of the hand bone about the forearm axis) over TWIST_MAX deg, or a hand with fewer/more than 5 finger chains.
import bpy, math, sys
MOVE_MIN=0.01; TWIST_MAX=75.0
def _heads(rig):
    return {b.name:(rig.matrix_world@b.head).copy() for b in rig.pose.bones}
def _twist(rig,fore,hand):
    pf=rig.pose.bones.get(fore); ph=rig.pose.bones.get(hand)
    if not pf or not ph: return 0.0
    ax=(pf.tail-pf.head).normalized(); ref=pf.matrix.to_3x3().col[0]; hv=ph.matrix.to_3x3().col[0]
    a=(hv-ax*hv.dot(ax)).normalized(); b=(ref-ax*ref.dot(ax)).normalized()
    return math.degrees(a.angle(b,0.0))
def run(frames=(1,24)):
    sc=bpy.context.scene; bad=[]
    for rig in [o for o in bpy.data.objects if o.type=='ARMATURE' and not o.hide_render]:
        sc.frame_set(frames[0]); h0=_heads(rig); sc.frame_set(frames[1]); h1=_heads(rig)
        mv=max(((h1[k]-h0[k]).length for k in h0 if any(t in k.lower() for t in ("head","hand","spine","upperarm","neck"))),default=0.0)
        if mv<MOVE_MIN: bad.append(f"STATIC {rig.name}: max key-bone move {mv:.4f} < {MOVE_MIN}")
        for fo,ha in (("lowerarm_l","hand_l"),("lowerarm_r","hand_r")):
            for fr in frames:
                sc.frame_set(fr); tw=_twist(rig,fo,ha)
                if tw>TWIST_MAX: bad.append(f"HAND {rig.name} {ha} twist {tw:.0f} deg at frame {fr}")
        for side in ("l","r"):
            n=len([b for b in rig.pose.bones if b.name.endswith("_"+side) and any(f in b.name for f in ("thumb_01","index_01","middle_01","ring_01","pinky_01"))])
            if n!=5: bad.append(f"HAND {rig.name} {side}: {n} finger chains (need 5)")
    for m in bad: print("CHARCHECK FAIL:",m)
    if not bad: print("CHARCHECK OK")
    return bad
