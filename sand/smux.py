import json,subprocess,re
from PIL import Image, ImageDraw, ImageFont
W,H=540,960; DURV=10.9
words=json.load(open("words10.json"))
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
chunks=[];cur=[]
for w in words:
    cur.append(w)
    if len(cur)>=3 or re.search(r"[.,?!]$",w[2]): chunks.append(cur);cur=[]
if cur: chunks.append(cur)
CAPS=[]
for i,c in enumerate(chunks):
    a=c[0][0]; b=min(chunks[i+1][0][0] if i+1<len(chunks) else c[-1][1]+0.4, c[-1][1]+0.8)
    CAPS.append((a,b," ".join(x[2] for x in c),max((x[2] for x in c),key=lambda s:len(s.strip(".,?!")))))
inp=["-framerate","15","-i","fr/f%04d.png"]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if w==k else (255,255,255,255)
        d.text((x,770),w,font=F,fill=col,stroke_width=6,stroke_fill=(0,0,0,255)); x-=sp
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
sfx=[(SIFT,0.8,0.5),(THUD,1.7,0.6),(WHO,1.9,0.35),(PLIP,3.95,0.9),(WHO,4.7,0.35),(POUR,5.6,0.5),(THUD,7.0,0.5),(WHO,7.6,0.35)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]atrim=0:{DURV},apad[va];"
labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
open("fc.txt","w").write(fc)
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex_script","fc.txt","-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
