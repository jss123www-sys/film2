# film timeline for "מזלג במיקרוגל": content rendered at 15 fps (compose holds each frame for 2 output frames at 30 fps
# and adds the slow 2D push). Cuts land on the narration (words.json, voice 59.76 s). Each shot = one scene of scenes.py.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15
SHOTS=[("hook",7.0,1),("cut",2.2,2),("magnetron",4.2,3),("food",3.9,4),("follow",2.9,2),("surface",5.1,5),("spoon",3.3,6),
       ("fork",6.6,7),("grow",3.0,8),("foil",4.3,9),("door",2.3,12),("mesh",6.7,11),("cage",4.4,10),("rule",3.7,12),("loop",0.4,1)]
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)
if __name__=="__main__":
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    ts={"follow":1.0,"loop":0.0,"door":0.2,"rule":0.8}.get(name,u)
    os.environ["SCN"]=str(scn); os.environ["TS"]=f"{ts:.4f}"; os.environ["FR"]=str(F)
    try: runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
    except SystemExit as e:
        if e.code not in (None,0): raise
