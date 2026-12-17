# Acne: many voices -> one track. Each line is cut from its character's take, levelled, and laid end to end.
# Writes cast.json (segments in track time), words_v1.json (all words in track time); with AUDIO=1 also voice_v1.mp3.
import json, os, subprocess, re
H=os.path.dirname(os.path.abspath(__file__))
PAD=0.05
# (id, speaker, take, a, b, gap before)
SEG=[("W1","white","white",0.16,0.92,0.0),("B1","black","black",0.16,1.12,0.10),("R1","red","red",0.16,0.76,0.10),
     ("T1","tiny","tiny",0.28,1.16,0.10),("D1","deep","deep",0.16,1.00,0.12),("W2","white","white",1.12,4.16,0.22),
     ("N1","nar","nar",0.0,5.707,0.30),
     ("N1b","nar","nar3",0.0,7.68,0.28),("N1c","nar","nar3",8.08,15.52,0.25),
     ("W3","white","white",4.4,7.04,0.30),("N2","nar","nar",6.0,6.32,0.24),
     ("P","patch","patch",0.08,1.92,0.32),("W4","white","white",7.413,8.64,0.18),
     ("N3","nar","nar",6.8,8.16,0.30),("W5","white","white",9.074,10.08,0.18),("N4","nar","nar",8.56,9.6,0.22),("S","sal","sal",0.32,2.8,0.16),
     ("R2","red","red",1.333,4.08,0.30),("N5","nar","nar",9.947,11.04,0.22),("Z","benz","benz",0.16,3.36,0.16),
     ("N6","nar","nar",11.387,12.72,0.30),("T2","tiny","tiny",1.573,3.92,0.18),("N7","nar","nar",13.12,13.6,0.22),("E","ret","ret",0.08,4.48,0.16),
     ("D2","deep","deep",1.76,5.28,0.30),("N8","nar","nar",14.187,16.44,0.20),
     ("N8b","nar","nar5",0.0,25.2,0.30),
     ("N9","nar","nar",18.48,20.88,0.35),
     ("W6","white","white",10.382,12.32,0.40)]
# Levi 17.12: the 89 s cut is split in two. Part 1 = hook .. salicylic, then the narrator's cliffhanger + "follow, part 2 is on the profile".
# Part 2 = a short recap line, then red/tiny/deep, why it happens, habits, the end.
PART=os.environ.get("PART",""); SUF=f"_p{PART}" if PART else ""
if PART=="1":
    i=[x[0] for x in SEG].index("S"); SEG=SEG[:i+1]+[("X1","nar","nar6",0.0,5.68,0.35)]
elif PART=="2":
    i=[x[0] for x in SEG].index("R2"); SEG=[("X2","nar","nar6",6.29,10.88,0.0)]+[SEG[i][:5]+(0.30,)]+SEG[i+1:]
DUR={}
for k in {x[2] for x in SEG}:
    f=os.path.join(H,f"v_{k}.mp3")
    if os.path.exists(f): DUR[k]=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)-0.03
t=0.0; cast=[]; words=[]
for sid,sp,take,a,b,gap in SEG:
    a0=max(0.0,a-PAD); b0=min(b+PAD,DUR.get(take,99)); t+=gap; L=b0-a0
    ws=[[w,round(t+(x-a0),3),round(t+(y-a0),3)] for w,x,y in json.load(open(os.path.join(H,f"words_{take}.json"))) if x>=a-0.02 and y<=b+0.02]
    cast.append({"id":sid,"sp":sp,"take":take,"a":a0,"b":b0,"t0":round(t,3),"t1":round(t+L,3),"words":ws}); words+=ws; t+=L
json.dump(cast,open(os.path.join(H,f"cast{SUF}.json"),"w"),ensure_ascii=False,indent=0)
json.dump(words,open(os.path.join(H,f"words_v1{SUF}.json"),"w"),ensure_ascii=False)
print("total",round(t,2))
for c in cast: print(c["id"],c["t0"],c["t1"]," ".join(w[0] for w in c["words"]))
if os.environ.get("AUDIO"):
    def mean(f):
        e=subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
        return float(re.findall(r"mean_volume: (-?[\d.]+)",e)[-1])
    takes=sorted({c["take"] for c in cast}); gain={k:-20.0-mean(os.path.join(H,f"v_{k}.mp3")) for k in takes}
    print("gain",gain)
    cmd=["ffmpeg","-y","-v","error"]
    for k in takes: cmd+=["-i",os.path.join(H,f"v_{k}.mp3")]
    fc=""; parts=[]; prev=0.0
    for i,c in enumerate(cast):
        sil=c["t0"]-prev
        if sil>0.001: fc+=f"anullsrc=r=44100:cl=mono,atrim=0:{sil:.3f}[z{i}];"; parts.append(f"[z{i}]")
        fc+=f"[{takes.index(c['take'])}:a]atrim={c['a']:.3f}:{c['b']:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,volume={gain[c['take']]:.2f}dB,afade=t=in:d=0.02,afade=t=out:st={c['b']-c['a']-0.03:.3f}:d=0.03[s{i}];"
        parts.append(f"[s{i}]"); prev=c["t1"]
    fc+=f"{''.join(parts)}concat=n={len(parts)}:v=0:a=1[o]"
    subprocess.run(cmd+["-filter_complex",fc,"-map","[o]","-c:a","libmp3lame","-b:a","192k",os.path.join(H,f"voice_v1{SUF}.mp3")],check=True)
    print("voice_v1.mp3 written")
