# film timeline (XL cans): shots cut on the narration, same EDL scheme as caffeine/film.py (pauses > GAPMAX shortened,
# the follow line from escal/voice_v3 inserted after "מאה שישים."). Voice sped up by SP in compose.
import os, json, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.15; FOLLOW=(21.15,24.3); FAT=22.8; END=57.5; GAPMAX=0.26; KEEP=0.11
W=json.load(open(os.path.join(HERE,'words_v1.json')))
def _voice(a,b):
    ws=[w for w in W if w[1]>=a-1e-6 and w[2]<=b+1e-6]; iv=[]; cur=a
    for i in range(len(ws)-1):
        g0,g1=ws[i][2],ws[i+1][1]
        if g1-g0>GAPMAX: iv.append((cur,g0+KEEP)); cur=g1-KEEP
    iv.append((cur,b)); return iv
EDL=[]; t=0.0
for kind,a,b in [("voice",0.0,FAT),("follow",*FOLLOW),("voice",FAT,END)]:
    for (x,y) in (_voice(a,b) if kind=="voice" else [(a,b)]):
        EDL.append((kind,x,y,t)); t+=y-x
TOTAL_RAW=t
FOLLOW_AT=[e[3] for e in EDL if e[0]=="follow"][0]
def R(tr):
    for k,a,b,o in EDL:
        if k!="voice": continue
        if a-1e-6<=tr<=b+1e-6: return o+(tr-a)
        if tr<a: return o
    return TOTAL_RAW
def V(te):
    for k,a,b,o in EDL:
        if o-1e-6<=te<=o+(b-a)+1e-6: return a+(te-o) if k=="voice" else -1.0
    return END
FE=FOLLOW_AT+FOLLOW[1]-FOLLOW[0]
RAW=[("hook",0,R(4.75),1),("tower",R(4.75),R(8.85),2),("one",R(8.85),R(12.35),3),("open",R(12.35),R(15.88),4),
     ("cans",R(15.88),FE+0.2,5),("desk",FE+0.2,R(30.25),6),("three",R(30.25),R(32.45),7),("heart",R(32.45),R(34.36),8),
     ("monitor",R(34.36),R(37.6),9),("fast",R(37.6),R(41.45),10),("safe",R(41.45),R(49.18),11),("teen",R(49.18),R(54.6),12),
     ("loop",R(54.6),TOTAL_RAW,13)]
SHOTS=[(n,(b-a)/SP,sc) for n,a,b,sc in RAW]; RA=[a for _,a,_,_ in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.3,SHOTS[-1][2])
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); u=(F-START[i])/max(1,NFR[i]-1); return i,SHOTS[i],u
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,sc) in enumerate(SHOTS): print(i,n,sc,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2),"follow at",round(FOLLOW_AT/SP,2)); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    te=RA[i]+(F-START[i])/RFPS*SP
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"; os.environ["TV"]=f"{V(te):.3f}"
    runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
