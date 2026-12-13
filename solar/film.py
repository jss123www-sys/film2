# film timeline for "דוד שמש": content rendered at 15 fps (compose holds each frame for 2 output frames at 30 fps
# and adds the slow 2D push). Cuts land on the narration (words.json, voice 53.44 s). Each shot = one scene of scenes.py.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15
SHOTS=[("hook",4.55,1),("cut",1.25,2),("collector",6.2,3),("molecules",4.3,4),("follow",3.15,6),("loop",6.9,6),
       ("day",2.65,7),("night",5.95,8),("height",2.4,9),("element",5.4,10),("roofs",5.25,11),("city",6.4,12),("back",0.4,1)]
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)
def ts_of(name,u):
    if name=="follow": return 0.45*u          # the loop keeps turning under the follow card, continues in "loop"
    if name=="loop": return 0.45+0.55*u
    if name=="roofs": return 0.35+0.65*u      # houses already rising in the first frame (no empty table)
    if name=="back": return 0.0
    return u
if __name__=="__main__":
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["TS"]=f"{ts_of(name,u):.4f}"; os.environ["FR"]=str(F)
    try: runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
    except SystemExit as e:
        if e.code not in (None,0): raise
