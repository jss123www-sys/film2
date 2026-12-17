# film timeline (acne): many voices in one track (build_voice.py), shots cut on the lines. Same EDL scheme as goose
# (pauses > GAPMAX shortened, the follow line from escal/voice_v3 inserted after "נמסת."). Voice sped up by SP in compose.
import os, json, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
RFPS=15; SP=1.12; FOLLOW=(21.15,24.3); GAPMAX=0.34; KEEP=0.13
PART=os.environ.get("PART",""); SUF=f"_p{PART}" if PART else ""
W=json.load(open(os.path.join(HERE,f'words_v1{SUF}.json'))); CAST=json.load(open(os.path.join(HERE,f'cast{SUF}.json'))); C={c["id"]:c for c in CAST}
END=CAST[-1]["t1"]+0.05
# where the follow card goes: full = after "נמסת."; part 2 = after "לרופא עור." (before why it happens); part 1 = no inserted line,
# the card sits on the cliffhanger's own "תעקבו. חלק ב' כבר בפרופיל." at the very end
INS=PART!="1"
FAT=(C["S"]["t1"]+C["R2"]["t0"])/2 if not PART else (C["N8"]["t1"]+C["N8b"]["t0"])/2 if PART=="2" else END
def _voice(a,b):
    ws=[w for w in W if w[1]>=a-1e-6 and w[2]<=b+1e-6]; iv=[]; cur=a
    for i in range(len(ws)-1):
        g0,g1=ws[i][2],ws[i+1][1]
        if g1-g0>GAPMAX: iv.append((cur,g0+KEEP)); cur=g1-KEEP
    iv.append((cur,b)); return iv
EDL=[]; t=0.0
for kind,a,b in ([("voice",0.0,FAT),("follow",*FOLLOW),("voice",FAT,END)] if INS else [("voice",0.0,END)]):
    for (x,y) in (_voice(a,b) if kind=="voice" else [(a,b)]):
        EDL.append((kind,x,y,t)); t+=y-x
TOTAL_RAW=t
def R(tr):
    for k,a,b,o in EDL:
        if k!="voice": continue
        if a-1e-6<=tr<=b+1e-6: return o+(tr-a)
        if tr<a: return o
    return TOTAL_RAW
def V(te):          # edited time -> voice-track time (-1 inside the follow line)
    for k,a,b,o in EDL:
        if o-1e-6<=te<=o+(b-a)+1e-6: return a+(te-o) if k=="voice" else -1.0
    return END
if INS:
    FOLLOW_AT=[e[3] for e in EDL if e[0]=="follow"][0]; FOLLOW_LEN=FOLLOW[1]-FOLLOW[0]; PRESS_RAW=None
else:
    _wf=[w for w in C["X1"]["words"] if w[0].startswith("תעקבו")][0]
    FOLLOW_AT=R(_wf[1])-0.6; FOLLOW_LEN=TOTAL_RAW+0.6*SP-FOLLOW_AT; PRESS_RAW=R(_wf[1])+0.05-FOLLOW_AT
FE=FOLLOW_AT+FOLLOW_LEN
def s(i): return R(C[i]["t0"]-0.12)
if not PART:
    RAW=[("lineup",0,s("W2"),1),("white",s("W2"),s("N1"),2),("pore",s("N1"),s("N1b"),3),("bact",s("N1b"),s("N1c"),13),("fight",s("N1c"),s("W3"),14),("squeeze",s("W3"),s("P"),4),
         ("patch",s("P"),s("N3"),5),("famous",s("N3"),s("N4"),6),("sal",s("N4"),FE+0.15,7),("benz",FE+0.15,s("N6"),8),
         ("ret",s("N6"),s("D2"),9),("deep",s("D2"),s("N8b"),10),("habits",s("N8b"),s("N9"),15),("end",s("N9"),s("W6"),11),("whisper",s("W6"),TOTAL_RAW,12)]
elif PART=="1":
    RAW=[("lineup",0,s("W2"),1),("white",s("W2"),s("N1"),2),("pore",s("N1"),s("N1b"),3),("bact",s("N1b"),s("N1c"),13),("fight",s("N1c"),s("W3"),14),("squeeze",s("W3"),s("P"),4),("patch",s("P"),s("N3"),5),("famous",s("N3"),s("N4"),6),("sal",s("N4"),s("X1")+0.25,7),("rest",s("X1")+0.25,TOTAL_RAW,16)]
elif PART=="2":
    RAW=[("rest",0,s("R2"),16),("benz",s("R2"),s("N6"),8),("ret",s("N6"),s("D2"),9),("deep",s("D2"),FE+0.15,10),("habits",FE+0.15,s("N9"),15),("end",s("N9"),s("W6"),11),("whisper",s("W6"),TOTAL_RAW,12)]
SHOTS=[(n,(b-a)/SP,sc) for n,a,b,sc in RAW]; RA=[a for _,a,_,_ in RAW]
SHOTS[-1]=(SHOTS[-1][0],SHOTS[-1][1]+(0.6 if PART=="1" else 0.3),SHOTS[-1][2])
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
