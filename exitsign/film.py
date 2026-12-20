# film timeline (exit sign without power): shots cut on the narration, same EDL scheme as xl/film.py (pauses > GAPMAX shortened,
# NO inserted follow line any more: the follow pop-up is an overlay, narration keeps running). Voice sped up by SP in compose.
import os, json, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.0; END=48.96; GAPMAX=0.26; KEEP=0.11
W=json.load(open(os.path.join(HERE,'words_v1.json')))
def _voice(a,b):
    ws=[w for w in W if w[1]>=a-1e-6 and w[2]<=b+1e-6]; iv=[]; cur=a
    for i in range(len(ws)-1):
        g0,g1=ws[i][2],ws[i+1][1]
        if g1-g0>GAPMAX: iv.append((cur,g0+KEEP)); cur=g1-KEEP
    iv.append((cur,b)); return iv
EDL=[]; t=0.0
for kind,a,b in [("voice",0.0,END)]:
    for (x,y) in (_voice(a,b) if kind=="voice" else [(a,b)]):
        EDL.append((kind,x,y,t)); t+=y-x
TOTAL_RAW=t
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
POP_RAW=28.3        # follow pop-up starts at the sentence gap after line 5 (~57% in); narration keeps running
POP_AT=R(POP_RAW)/SP
RAW=[("pour",0,R(2.36),1),("pour2",R(2.36),R(4.88),11),("lamp",R(4.88),R(7.2),2),("lamp2",R(7.2),R(11.44),12),("gas",R(11.44),R(17.22),3),("atoms",R(17.22),R(23.64),4),
     ("flash",R(23.64),R(28.44),5),("seal",R(28.44),R(32.12),6),("panel",R(32.12),R(36.34),7),("time",R(36.34),R(45.04),8),("sign",R(45.04),TOTAL_RAW,9)]
SHOTS=[(n,(b-a)/SP,sc) for n,a,b,sc in RAW]; RA=[a for _,a,_,_ in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+0.3,SHOTS[-1][2])
NFR=[int(round(d*RFPS)) for _,d,_ in SHOTS]; START=[sum(NFR[:i]) for i in range(len(SHOTS))]; TOTAL=sum(NFR)
def shot_of(F):
    i=max(i for i in range(len(SHOTS)) if START[i]<=F); u=(F-START[i])/max(1,NFR[i]-1); return i,SHOTS[i],u
if __name__=="__main__":
    if os.environ.get("LIST"):
        for i,(n,d,sc) in enumerate(SHOTS): print(i,n,sc,round(d,2),START[i],NFR[i])
        print("TOTAL",TOTAL,round(TOTAL/RFPS,2),"pop at",round(POP_AT,2)); raise SystemExit
    F=int(os.environ.get("F","0")); i,(name,D,scn),u=shot_of(F)
    te=RA[i]+(F-START[i])/RFPS*SP
    os.environ["SCN"]=str(scn); os.environ["CT"]=f"{u:.4f}"; os.environ["TV"]=f"{V(te):.3f}"
    runpy.run_path(os.path.join(HERE,"scenes.py"),run_name="__main__")
