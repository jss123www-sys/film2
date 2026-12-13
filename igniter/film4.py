# film timeline for the igniter v4 (narration v4: "let us lift the hob" cut, the hob lifts while the narrator goes on): 15 fps render, compose doubles to 30 fps. Cuts on words_v3.json.
import os, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15
SHOTS=[("hook",5.7,1),("lift",1.6,2),("rod",3.22,3),("box",5.6,4),("knob",1.8,5),("inside",4.7,6),("follow",3.0,7),
       ("spark",6.4,8),("all",4.7,9),("drawer",3.5,10),("hammer",5.2,11),("back",8.4,12)]
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); return i,SHOTS[i],(F-START[i])/max(1,NFR[i]-1)
if __name__=="__main__":
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    os.environ["SCN"]=str(scn); os.environ["TS"]=f"{u:.4f}"; os.environ["FR"]=str(F)
    try: runpy.run_path(os.path.join(HERE,"scenes2.py"),run_name="__main__")
    except SystemExit as e:
        if e.code not in (None,0): raise
