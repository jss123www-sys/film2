import json,subprocess,re
from PIL import Image, ImageDraw, ImageFont
from PIL import Image as _I
W,H=_I.open("fr/f0000.jpg").size; DURV=49.1; K=W/540
words=json.load(open("wordsfull.json"))
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",int(44*K))
chunks=[];cur=[]
for w in words:
    cur.append(w)
    if len(cur)>=3 or sum(len(x[2]) for x in cur)>=13 or re.search(r"[.,?!]$",w[2]): chunks.append(cur);cur=[]
if cur: chunks.append(cur)
CAPS=[]
for i,c in enumerate(chunks):
    a=c[0][0]; b=min(chunks[i+1][0][0] if i+1<len(chunks) else c[-1][1]+0.4, c[-1][1]+0.8)
    CAPS.append((a,b," ".join(x[2] for x in c),max((x[2] for x in c),key=lambda s:len(s.strip(".,?!")))))
inp=["-framerate","15","-i","fr/f%04d.jpg"]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if w==k else (255,255,255,255)
        d.text((x,int(770*K)),w,font=F,fill=col,stroke_width=int(6*K),stroke_fill=(0,0,0,255)); x-=sp
    im.save(f"cap{i}.png"); inp+=["-i",f"cap{i}.png"]
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b,t,k) in enumerate(CAPS):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a:.2f},{b:.2f})'[v{i}];"; prev=f"v{i}"
n=len(CAPS)
PLIP="aevalsrc=0.8*sin(2*PI*(900+400*t)*t)*exp(-t*35)+0.3*sin(2*PI*220*t)*exp(-t*18):d=0.4:s=44100"
WHO="anoisesrc=d=0.9:c=pink:a=0.6:r=44100,bandpass=f=1800:w=1.2,afade=t=in:d=0.35,afade=t=out:st=0.45:d=0.45"
POUR="anoisesrc=d=2.4:c=pink:a=0.5:r=44100,bandpass=f=2500:w=1.5,afade=t=in:d=0.3,afade=t=out:st=1.9:d=0.5"
THUD="aevalsrc=0.9*sin(2*PI*70*t)*exp(-t*9)+0.4*random(0)*exp(-t*14):d=0.7:s=44100"
SIFT="anoisesrc=d=1.2:c=white:a=0.35:r=44100,highpass=f=2500,afade=t=in:d=0.4,afade=t=out:st=0.6:d=0.6"
STR="aevalsrc=0.5*sin(2*PI*(300+500*t)*t)*exp(-t*3):d=0.9:s=44100"
WIND="anoisesrc=d=4.2:c=pink:a=0.25:r=44100,lowpass=f=900,afade=t=in:d=1.2,afade=t=out:st=2.8:d=1.4"
PING="aevalsrc=0.5*sin(2*PI*1320*t)*exp(-t*6):d=0.9:s=44100"
TAP="aevalsrc=0.9*sin(2*PI*140*t)*exp(-t*28)+0.5*random(0)*exp(-t*40):d=0.3:s=44100"
sfx=[(SIFT,0.8,0.5),(THUD,1.7,0.6),(TAP,2.35,0.7),(TAP,2.75,0.7),(WHO,3.0,0.35),(PLIP,4.0,0.9),(POUR,5.5,0.5),(THUD,7.0,0.5),(WHO,11.0,0.5),(PLIP,13.0,0.7),(STR,14.5,0.5),(STR,19.0,0.4),(WHO,23.3,0.35),(PING,29.2,0.4),(POUR,32.4,0.45),(SIFT,38.5,0.5),(WIND,40.7,0.5),(PING,44.8,0.35)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]atrim=0:{DURV},apad[va];"
labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
open("fc.txt","w").write(fc)
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex_script","fc.txt","-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","24","-maxrate","14M","-bufsize","28M","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
