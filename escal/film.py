# film timeline for "המדרגות הנעות": content rendered at 15 fps (compose holds each frame for 2 output frames at 30 fps
# and adds the slow 2D push). Narration sped up 1.11x (66.2 s -> 59.6 s); cuts land on its lines. Each shot = one scene.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15
SHOTS=[("hook",4.97,1),("lift",1.44,2),("chain",5.34,3),("motor",4.90,4),("follow",2.74,5),("flat",4.54,6),
       ("wheels",3.89,7),("side",5.41,8),("ends",7.13,9),("comb",6.85,10),("rail",4.18,11),("pier",4.09,12),("back",3.90,13)]
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)
def ts_of(name,u): return u
if __name__=="__main__":
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["TS"]=f"{ts_of(name,u):.4f}"; os.environ["FR"]=str(F)
    try: runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
    except SystemExit as e:
        if e.code not in (None,0): raise
