# Makes a "clean" copy of a line-B mux.py: same picture timing and 2D push, same SFX, but no Hebrew text
# (title, labels, rule card, follow card, captions) and no Hebrew voice. Writes raw.mp4 + en_meta.json and stops
# before loudness. Used only by en-clean.yml for the English versions. usage: python3 clean_patch.py mux.py > mux_clean.py
import sys
s=open(sys.argv[1]).read()
hook="p=subprocess.Popen(cmd,stdin=subprocess.PIPE)"
assert s.count(hook)==1
dump='''
def _st(n):
    try: return list(shot_t(n))
    except Exception: return None
_lab=[]
for _l in LAB:
    _r=_st(_l[0])
    if _r: _lab.append([_r[0]+(_r[1]-_r[0])*_l[1],_r[0]+(_r[1]-_r[0])*_l[2],_l[3],list(_l[4])])
json.dump({"words":words,"F0":F0,"F1":F1,"FL":FL,"labels":_lab,"shots":[[x[0],_st(x[0])] for x in film.SHOTS],"rule":_st("safe") if "rulecard" in globals() else None},open("en_meta.json","w"),ensure_ascii=False,indent=0)
_I=lambda im,*a,**k: im
title=label=_I
rulecard=_I
follow=lambda im,t: im
G=[]
'''
s=s.replace(hook,dump+hook)
a="concat=n={len(parts)}:v=0:a=1,atempo={SP},"
assert s.count(a)==1
s=s.replace(a,a+"volume=0,")
b="\nimport re\nm=subprocess.run"
assert s.count(b)==1
s=s.replace(b,"\nraise SystemExit(0)"+b)
print(s)
