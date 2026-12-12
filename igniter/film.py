# film timeline for "מצית הכיריים": content rendered at 15 fps (compose holds each frame for 2 output frames at 30 fps
# and adds the slow 2D push). Cuts land on the narration (words.json, voice 58.16 s). Each shot = one scene of scenes.py.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15
SHOTS=[("hook",4.2,1),("lift",1.6,2),("electrode",5.1,3),("box",5.2,4),("knob",5.3,5),("follow",2.9,5),("spark",5.6,7),
       ("all",4.6,8),("drawer",4.7,9),("cut",7.3,10),("crystal",4.6,11),("curie",7.1,12),("back",0.4,1)]
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)
def ts_of(name,u):
    if name=="knob": return 0.65*u            # pulses keep running under the follow card, continues in "follow"
    if name=="follow": return 0.65+0.35*u
    if name=="back": return 0.0
    return u
if __name__=="__main__":
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["TS"]=f"{ts_of(name,u):.4f}"; os.environ["FR"]=str(F)
    try: runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
    except SystemExit as e:
        if e.code not in (None,0): raise
