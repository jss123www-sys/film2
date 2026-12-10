# sample compose: frames + narration + word captions (same caption look as the bread film)
import os, glob, json, subprocess
from PIL import Image, ImageDraw, ImageFont
FPS=30; W,H=1080,1920
fr=sorted(glob.glob('fr/f*.jpg')); N=len(fr)
words=json.load(open('words.json')); KEY={"מלוכלך","אסלה.","חיידקים","עשרה","האסלה.","חם,","מנקה","ענן","מטר","וחצי,","תעקוב:","בלחי,","מכסה","אלכוהול","שלך?"}
try: FC=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",76,layout_engine=ImageFont.Layout.RAQM)
except Exception: FC=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",76)
G=[];cur=[]
for i,(w,t) in enumerate(words):
    cur.append(i)
    if w[-1] in ".,:?" or len(cur)==3: G.append(cur); cur=[]
if cur: G.append(cur)
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voice.mp3",
  "-filter_complex",f"[1:a]atrim=0:{N/FPS},loudnorm=I=-15:TP=-1.5[a]","-map","0:v","-map","[a]","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","final.mp4"],stdin=subprocess.PIPE)
for n,f in enumerate(fr):
    im=Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS); tv=n/FPS; d=ImageDraw.Draw(im)
    for gi,g in enumerate(G):
        t0=words[g[0]][1]; t1=words[G[gi+1][0]][1] if gi+1<len(G) else t0+1.2
        if not (t0<=tv<t1): continue
        ws=[words[j][0] for j in g]; sp=d.textlength(" ",font=FC); wd=[d.textlength(x,font=FC) for x in ws]; x=(W+sum(wd)+sp*(len(ws)-1))/2
        for j,w0,l0 in zip(g,ws,wd):
            x-=l0; on=tv>=words[j][1]; col=(255,207,51) if w0 in KEY else (255,255,255)
            d.text((x,1508),w0,font=FC,fill=col if on else (200,200,200),stroke_width=10,stroke_fill=(0,0,0)); x-=sp
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("frames",N)
