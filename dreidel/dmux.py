import json,subprocess,re
from PIL import Image, ImageDraw, ImageFont
from PIL import Image as _I
W,H=_I.open("fr/f0000.jpg").size; DURV=10.0; K=W/540
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",int(44*K))
CAPS=[(0.0,3.55,"למה הוא לא נופל?","נופל?"),(3.65,9.35,"תנע זוויתי","זוויתי"),(9.45,10.0,"מתנגד להטיה","להטיה")]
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
WHO="anoisesrc=d=0.9:c=pink:a=0.6:r=44100,bandpass=f=1800:w=1.2,afade=t=in:d=0.35,afade=t=out:st=0.45:d=0.45"
HUM="aevalsrc=0.5*sin(2*PI*(190+8*sin(2*PI*5*t))*t):d=3.4:s=44100,afade=t=in:d=0.4,afade=t=out:st=2.8:d=0.6"
SHIM="aevalsrc=0.4*sin(2*PI*(500+900*t)*t)*exp(-t*1.2):d=1.6:s=44100"
TICK="aevalsrc=0.9*sin(2*PI*900*t)*exp(-t*60):d=0.2:s=44100"
sfx=[(WHO,0.05,0.4),(HUM,0.2,0.18),(PING,3.7,0.4),(SHIM,7.5,0.3),(TICK,9.9,0.5)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]atrim=0:{DURV},apad[va];"
labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
open("fc.txt","w").write(fc)
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex_script","fc.txt","-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","24","-maxrate","14M","-bufsize","28M","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
