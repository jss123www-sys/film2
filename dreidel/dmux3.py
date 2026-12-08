import json,subprocess,re
from PIL import Image, ImageDraw, ImageFont
from PIL import Image as _I
W,H=_I.open("fr/f0000.jpg").size; DURV=35.6; K=W/540
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",int(44*K))
words=json.load(open("wordsd.json"))
chunks=[];cur=[]
for w in words:
    cur.append(w)
    if len(cur)>=3 or sum(len(x[2]) for x in cur)>=13 or re.search(r"[.,?!:]$",w[2]): chunks.append(cur);cur=[]
if cur: chunks.append(cur)
CAPS=[]
for i,c in enumerate(chunks):
    a_=c[0][0]; b_=min(chunks[i+1][0][0] if i+1<len(chunks) else c[-1][1]+0.4, c[-1][1]+0.5)
    CAPS.append((a_,b_," ".join(x[2] for x in c),max((x[2] for x in c),key=lambda s:len(s.strip(".,?!:")))))
inp=["-framerate","15","-i","fr/f%04d.jpg"]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if w==k else (255,255,255,255)
        d.text((x,int(1540*K/2)),w,font=F,fill=col,stroke_width=int(6*K),stroke_fill=(0,0,0,255)); x-=sp
    im.save(f"cap{i}.png"); inp+=["-i",f"cap{i}.png"]
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b,t,k) in enumerate(CAPS):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a:.2f},{b:.2f})'[v{i}];"; prev=f"v{i}"
n=len(CAPS)
PING="aevalsrc=0.5*sin(2*PI*1320*t)*exp(-t*6):d=0.9:s=44100"
WHS="anoisesrc=d=0.6:c=pink:a=0.5:r=44100,bandpass=f=1600:w=1.2,afade=t=in:d=0.2,afade=t=out:st=0.3:d=0.3"
SHIM="aevalsrc=0.4*sin(2*PI*(500+900*t)*t)*exp(-t*1.2):d=1.6:s=44100"
TAP="aevalsrc=0.9*sin(2*PI*140*t)*exp(-t*28)+0.5*random(0)*exp(-t*40):d=0.3:s=44100"
THUD="aevalsrc=0.9*sin(2*PI*70*t)*exp(-t*9)+0.4*random(0)*exp(-t*14):d=0.7:s=44100"
HUM1="aevalsrc=0.5*sin(2*PI*190*t+3*sin(2*PI*5*t)):d=9.4:s=44100,afade=t=in:d=0.4"
HUM2="aevalsrc=0.5*sin(2*PI*(190*t+30*t*t)):d=3.6:s=44100"
HUM3="aevalsrc=0.5*sin(2*PI*(300*t-14*t*t)):d=10.0:s=44100,afade=t=out:st=8.5:d=1.5"
SCR="anoisesrc=d=3.3:c=white:a=0.3:r=44100,highpass=f=3500,afade=t=in:d=0.3,afade=t=out:st=2.3:d=1.0"
RUM="anoisesrc=d=2.0:c=brown:a=0.5:r=44100,lowpass=f=300,afade=t=in:d=0.2,afade=t=out:st=1.2:d=0.8"
sfx=[(HUM1,0.1,0.048),(HUM2,9.4,0.048),(HUM3,13.0,0.048),(WHS,3.55,0.090),(PING,6.56,0.120),(SHIM,8.0,0.090),(WHS,9.4,0.090),(TAP,11.95,0.240),(WHS,13.0,0.090),(SCR,13.1,0.105),(WHS,16.4,0.090),(SHIM,19.4,0.090),(WHS,21.0,0.090),(THUD,22.95,0.210),(TAP,23.3,0.180),(TAP,23.65,0.150),(TAP,24.1,0.120),(RUM,23.4,0.120),(WHS,23.6,0.090),(WHS,25.7,0.090),(WHS,29.0,0.090),(PING,29.1,0.105)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]atrim=0:{DURV},apad[va];"
labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
open("fc.txt","w").write(fc)
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex_script","fc.txt","-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","24","-maxrate","14M","-bufsize","28M","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
