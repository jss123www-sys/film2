# Clean copy of exitsign/mux.py for the English version: same picture timing, push and SFX, no Hebrew text
# (title, labels, follow pop-up, captions) and no Hebrew voice. Writes raw.mp4 + en_meta.json, stops before loudness.
# usage: python3 clean_patch_exit.py mux.py > mux_clean.py   (used only by en-clean-src.yml)
import sys
s=open(sys.argv[1]).read()
hook="p=subprocess.Popen(cmd,stdin=subprocess.PIPE)"
assert s.count(hook)==1
dump='''
_lab=[]
for _l in LAB:
    _a,_b=shot_t(_l[0]); _lab.append([_a+(_b-_a)*_l[1],_a+(_b-_a)*_l[2],_l[3]])
json.dump({"words":words,"F0":F0,"F1":F1,"labels":_lab,"shots":[[x[0],list(shot_t(x[0]))] for x in film.SHOTS]},open("en_meta.json","w"),ensure_ascii=False,indent=0)
title=lambda im,*a,**k: im
label=lambda im,*a,**k: im
class _NoFP:
    def apply(self,im,t): return im
FP=_NoFP()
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
