import subprocess,json
from PIL import Image, ImageDraw, ImageFont
W,H=540,960; DURV=14.2
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",46)
ws=json.load(open("words_s.json"))
groups=[[0,1],[2,3],[4,5,6],[7,8],[9,10,11],[12,13,14],[15,16],[17,18],[19,20,21],[22,23],[24,25,26],[27,28],[29,30],[31,32]]
inp=["-framerate","10","-i","fr/f%03d.png"]; caps=[]
def draw(gi,hi):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    idx=groups[gi]; wd=[d.textlength(ws[i][0],font=F) for i in idx]; sp=d.textlength(" ",font=F)
    x=(W+sum(wd)+sp*(len(idx)-1))/2
    for k,(i,l) in enumerate(zip(idx,wd)):
        x-=l; col=(255,255,255,255) if k==hi else (150,150,150,255)
        d.text((x,790),ws[i][0],font=F,fill=col,stroke_width=5,stroke_fill=(0,0,0,255)); x-=sp
    return im
for gi,g in enumerate(groups):
    for k,i in enumerate(g):
        a=ws[i][1]; b=ws[g[k+1]][1] if k+1<len(g) else (min(ws[i][2]+0.3,ws[groups[gi+1][0]][1]-0.01) if gi+1<len(groups) else ws[i][2]+0.3)
        n=len(caps); draw(gi,k).save(f"cap{n}.png"); inp+=["-i",f"cap{n}.png"]; caps.append((a,b))
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b) in enumerate(caps):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a},{b})'[v{i}];"; prev=f"v{i}"
n=len(caps)
sfx=[("anoisesrc=d=0.7:c=pink:a=0.5:r=44100,bandpass=f=1200:w=1.5,afade=t=in:d=0.15,afade=t=out:st=0.25:d=0.45",2.5,0.16),
("aevalsrc=0.5*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*5*t)):d=1.8:s=44100,afade=t=in:d=0.5,afade=t=out:st=1.2:d=0.6",6.6,0.07),
("anoisesrc=d=0.6:c=pink:a=0.5:r=44100,bandpass=f=900:w=1.5,afade=t=in:d=0.2,afade=t=out:st=0.3:d=0.3",10.75,0.14),
("aevalsrc=0.8*sin(2*PI*85*t)*exp(-t*9)+0.3*sin(2*PI*1900*t)*exp(-t*30):d=0.8:s=44100",11.95,0.28),
("aevalsrc=0.8*sin(2*PI*85*t)*exp(-t*9)+0.3*sin(2*PI*1900*t)*exp(-t*30):d=0.8:s=44100",13.82,0.24)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]apad[va];"; labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",fc,"-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
