# compose: 15 fps render frames -> 30 fps video with a slow 2D push per shot, hook title, word captions,
# mid-video follow card (typewriter + marker arrow to the platform's follow button), quiet SFX, loudness -15 LUFS / TP <= -1.5.
import os, glob, json, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import film
FPS=30; W,H=1080,1920; YEL=(255,217,61)
DUR=float(os.environ.get("DUR","58.6")); PLAT=os.environ.get("PLAT","tt")
fr={int(os.path.basename(f)[1:6]):f for f in glob.glob('fr/f*.jpg')}
NOUT=min(int(DUR*FPS),2*film.TOTAL)
words=json.load(open('words.json'))
KEY={"ברק","אלפי","וולטים,","וולטים.","מקל","לבן","מתכת.","מקופסה","חשמל","חזק","קופץ","באוויר","הניצוץ,","יחד.","סוללה:","פטיש","באבן","מיוחדת,","חשמל.","קליק:","הברק"}
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz,layout_engine=ImageFont.Layout.RAQM)
    except Exception: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",sz)
FC=font(78); FF=font(62); FT=font(104); FT2=font(88)
CAPY=1400                                   # caption strip: above the bottom UI band, below the subject
F0,F1=24.25-1.58,27.15-1.58                           # follow window = the spoken follow line
FL=["כל יום משהו חדש","תעקבו"]
TGT={"ig":(300,1690),"tt":(985,1010)}[PLAT]; DY=0   # card sits mid-frame on every platform now that there is no arrow to aim; SRC=(540,1300) if PLAT=="ig" else (900,1335)
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def ss(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def curve(d,a,b,k,w=10,bend=-0.35):
    ax,ay=a; bx,by=b; mx,my=(ax+bx)/2-(by-ay)*bend,(ay+by)/2+(bx-ax)*bend
    pts=[((1-u)**2*ax+2*(1-u)*u*mx+u*u*bx,(1-u)**2*ay+2*(1-u)*u*my+u*u*by) for u in [i/60*k for i in range(61)]]
    for i in range(0,len(pts)-1,2): d.line([pts[i],pts[i+1]],fill=YEL,width=w)
    if k>0.95:
        p,q=pts[-1],pts[-3]; an=math.atan2(p[1]-q[1],p[0]-q[0])
        for s_ in (0.5,-0.5): d.line([p,(p[0]-40*math.cos(an+s_),p[1]-40*math.sin(an+s_))],fill=YEL,width=w)
FB=font(56)
PRESS=next(w[1] for w in words if w[0].startswith("תאקבו"))-F0      # the button is pressed on the spoken "follow"
def button(ov,t,a):
    """line A's follow button: red pill '+ עקבו' pops in (soft shadow, light sweep), is pressed on the spoken word,
    turns white with 'עוקבים' and a green check that draws itself. No arrow."""
    t0=max(0.25,PRESS-0.9); tb=t-t0
    if tb<0: return ov
    k=min(1.0,tb/0.4); sc=1.12*ease(k/0.6) if k<0.6 else 1.12-0.12*ss((k-0.6)/0.4)
    tp=t-PRESS; sc*=1-0.08*math.sin(math.pi*max(0,min(1,tp/0.16))) if tp>0 else 1
    pr=ss(tp/0.12) if tp>0 else 0.0
    red=(254,44,85); col=tuple(int(c*(1-pr)+255*pr) for c in red)
    w,h=int(380*sc),int(112*sc)
    if h<30: return ov
    cx,cy=540,1385
    from PIL import ImageFilter as _IF
    sh=Image.new("RGBA",ov.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((cx-w//2+4,cy-h//2+16,cx+w//2+4,cy+h//2+16),h//2,fill=(0,0,0,int(120*a)))
    ov=Image.alpha_composite(ov,sh.filter(_IF.GaussianBlur(16)))
    bt=Image.new("RGBA",ov.size,(0,0,0,0)); d=ImageDraw.Draw(bt); box=(cx-w//2,cy-h//2,cx+w//2,cy+h//2)
    d.rounded_rectangle(box,h//2,fill=col+(255,))
    sw=(tb-0.45)/0.5                                                     # light sweep across the red button
    if 0<sw<1 and pr<0.5:
        g=Image.new("RGBA",ov.size,(0,0,0,0)); gd=ImageDraw.Draw(g); x=cx-w//2-80+(w+160)*sw
        gd.polygon([(x,cy-h//2),(x+46,cy-h//2),(x+6,cy+h//2),(x-40,cy+h//2)],fill=(255,255,255,110))
        m=Image.new("L",ov.size,0); ImageDraw.Draw(m).rounded_rectangle(box,h//2,fill=255); g.putalpha(Image.composite(g.split()[3],Image.new("L",ov.size,0),m))
        bt=Image.alpha_composite(bt,g)
    d=ImageDraw.Draw(bt)
    if pr<0.5:
        txt="+ עקבו"; bb=d.textbbox((0,0),txt,font=FB); d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-bb[1]),txt,font=FB,fill=(255,255,255,255))
    else:
        txt="עוקבים"; bb=d.textbbox((0,0),txt,font=FB); tw=bb[2]-bb[0]; tx=cx-(tw+66)/2+66
        d.text((tx,cy-(bb[3]-bb[1])/2-bb[1]),txt,font=FB,fill=(30,30,34,255))
        c2=ss((tp-0.15)/0.3); gx=tx-40
        p0,p1,p2=(gx-18,cy+1),(gx-4,cy+16),(gx+20,cy-14); L1=math.dist(p0,p1); L2=math.dist(p1,p2); u=c2*(L1+L2)
        GR=(34,197,94,255)
        if u>0:
            e=(p0[0]+(p1[0]-p0[0])*min(1,u/L1),p0[1]+(p1[1]-p0[1])*min(1,u/L1)); d.line([p0,e],fill=GR,width=9)
        if u>L1:
            f=(u-L1)/L2; e2=(p1[0]+(p2[0]-p1[0])*f,p1[1]+(p2[1]-p1[1])*f); d.line([p1,e2],fill=GR,width=9)
    bt.putalpha(bt.split()[3].point(lambda v:int(v*a)))
    return Image.alpha_composite(ov,bt)
def follow(im,t):
    ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); full=FL[0]+"\n"+FL[1]; n=int(max(0,t-0.15)/0.045); ls=full[:n].split("\n")
    a=ease(t/0.2)*(1-ease((t-(F1-F0-0.2))/0.2)); d.rectangle((0,0,W,H),fill=(0,0,0,int(70*a))); d.rounded_rectangle((90,1040+DY,990,1290+DY),32,fill=(10,30,22,int(215*a)))
    for i,l in enumerate(ls):
        bb=d.textbbox((0,0),l,font=FF); d.text((540-(bb[2]-bb[0])/2,1072+DY+i*100),l,font=FF,fill=((255,255,255) if i==0 else YEL)+(int(255*min(1,a*1.5)),))
    if n<len(full) and int(t*4)%2==0:
        bb=d.textbbox((0,0),ls[-1],font=FF); x=540-(bb[2]-bb[0])/2-14; y=1078+DY+(len(ls)-1)*100; d.rectangle((x,y,x+6,y+64),fill=(255,255,255,255))
    if a>0.3: ov=button(ov,t,a)
    return Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
def title(im,t):        # hook title 0.2-1.8 s: pops in, holds, fades
    if not (0.2<=t<1.9): return im
    a=ease((t-0.2)/0.25)*(1-ease((t-1.65)/0.25)); sc=0.85+0.15*ease((t-0.2)/0.3)
    ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for txt,f,y,col in (("בכיריים שלכם יש",FT2,250,(255,255,255)),("ברק קטן",FT,370,YEL)):
        bb=d.textbbox((0,0),txt,font=f); d.text((540-(bb[2]-bb[0])/2,y),txt,font=f,fill=col+(int(255*a),),stroke_width=12,stroke_fill=(0,0,0,int(255*a)))
    if sc<1:
        ov=ov.resize((int(W*sc),int(H*sc)),Image.LANCZOS); o2=Image.new("RGBA",im.size,(0,0,0,0)); o2.paste(ov,(int(W*(1-sc)/2),int(H*0.17*(1-sc)))); ov=o2
    return Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
PUSH={"back":(1.0,1.0,(0,0)),"follow":(1.03,1.05,(0,0)),"hook":(1.0,1.07,(0.0,0.0)),"all":(1.0,1.06,(0,0)),"curie":(1.0,1.06,(0.0,-0.01))}
def push(im,name,u):
    z0,z1,(px,py)=PUSH.get(name,(1.0,1.06,(0,0))); z=z0+(z1-z0)*ss(u)
    big=im.resize((int(W*z),int(H*z)),Image.LANCZOS); x=int((W*z-W)/2+px*W*ss(u)); y=int((H*z-H)/2+py*H*ss(u))
    x=max(0,min(big.width-W,x)); y=max(0,min(big.height-H,y)); return big.crop((x,y,x+W,y+H))
G=[];cur=[]
for i,(w,t0,t1) in enumerate(words):
    cur.append(i)
    nxt=words[i+1][0] if i+1<len(words) else ""
    if w=="שתים" and nxt.startswith("עשרה"): continue        # keep a spoken number together
    if w[-1] in ".,:?" or len(cur)>=3 or nxt=="שתים": G.append(cur); cur=[]
if cur: G.append(cur)
# SFX (all quiet, placed in the gaps after the cue word): crackle on the hook sparks, whoosh on the cut, hum under the magnetron,
# zap after "ניצוץ", crackle on the foil, soft thud when the door is named
crk="aevalsrc='0.9*if(lt(random(0),0.006),random(1)*2-1,0)':s=48000:d={d},highpass=f=1500,lowpass=f=9000,afade=t=in:d=0.08,afade=t=out:st={o}:d=0.25"
tick="aevalsrc='0.9*if(lt(random(0),0.05),random(1)*2-1,0)':s=48000:d=0.035,highpass=f=2500,afade=t=out:d=0.03"
poof="anoisesrc=c=pink:d=0.9:a=0.6,bandpass=f=300:w=400,afade=t=in:d=0.12,afade=t=out:st=0.3:d=0.6"
SFX=[(tick,t,0.22) for t in (0.05,0.35,0.65)]                                                            # click click click under the hook
SFX+=[("anoisesrc=c=pink:d=0.7:a=0.5,highpass=f=500,lowpass=f=4000,afade=t=in:d=0.35,afade=t=out:st=0.35:d=0.35",5.75,0.1)]   # top lifts
SFX+=[("sine=f=1800:d=0.04,afade=t=out:d=0.04",19.5,0.15),                                               # knob switch
      ("sine=f=120:d=4.5,volume=0.5,tremolo=f=8:d=0.5,afade=t=in:d=0.6,afade=t=out:st=3.6:d=0.9",19.6,0.05)]   # module buzz
SFX+=[(tick,27.3+0.27*k,0.16) for k in range(13)]+[(poof,31.0,0.14)]                                     # sparks at the stick, the gas catches
SFX+=[(tick,33.7+0.27*k,0.14) for k in range(16)]                                                       # every burner ticks
SFX+=[("anoisesrc=c=brown:d=0.8:a=0.6,lowpass=f=900,afade=t=in:d=0.2,afade=t=out:st=0.4:d=0.4",38.3,0.12)]   # drawer slides
SFX+=[(tick,42.98,0.3),(tick,43.08,0.18)]                                                               # the hammer snaps
SFX+=[(tick,t,0.2) for t in (49.45,49.93,50.73)]+[(poof,50.9,0.14)]                                     # the ending clicks, flame
SFX=[(a,(t-1.58 if t>7.0 else t),v) for a,t,v in SFX]          # narration v4: 1.58 s cut after the hook line
SFX=[s for s in SFX if s[1]<DUR]
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","voice.mp3"]
for s,_,_ in SFX: cmd+=["-f","lavfi","-i",s]
fc=""; lab=[]
for k,(s,t,v) in enumerate(SFX): fc+=f"[{k+2}:a]adelay={int(t*1000)}:all=1,volume={v}[s{k}];"; lab.append(f"[s{k}]")
fc+=f"[1:a]apad,atrim=0:{NOUT/FPS}[v];[v]{''.join(lab)}amix=inputs={1+len(SFX)}:duration=first:normalize=0,aresample=48000[a]"
cmd+=["-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart","-c:a","aac","-b:a","192k","-ar","48000","-t",f"{NOUT/FPS:.3f}","raw.mp4"]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
last=None
for n in range(NOUT):
    rf=min(n//2,film.TOTAL-1); src=fr.get(rf) or last; last=src
    i,(name,D,scn)=film.shot_of(rf)[:2]; u=(n/2-film.START[i])/max(1,film.NFR[i]); tv=n/FPS
    im=push(Image.open(src).convert('RGB'),name,u)
    im=title(im,tv)
    if F0<=tv<F1: im=follow(im,tv-F0)
    else:
        d=ImageDraw.Draw(im)
        for gi,g in enumerate(G):
            t0=words[g[0]][1]; t1=words[G[gi+1][0]][1] if gi+1<len(G) else words[g[-1]][2]+0.4
            if t0<1.9: continue                                      # the hook line is already the big title on top
            if F0-0.05<=t0<F1: continue                          # the follow line lives on its card only
            if not (t0<=tv<t1): continue
            ws=[words[j][0].rstrip(".,:?") if words[j][0][-1] in ".,:" else words[j][0] for j in g]
            sp=d.textlength(" ",font=FC); wd=[d.textlength(x,font=FC) for x in ws]; x=(W+sum(wd)+sp*(len(ws)-1))/2
            for j,w0,l0 in zip(g,ws,wd):
                x-=l0; on=tv>=words[j][1]-0.03; col=YEL if words[j][0] in KEY else (255,255,255)
                d.text((x,CAPY),w0,font=FC,fill=col if on else (205,205,205),stroke_width=11,stroke_fill=(0,0,0)); x-=sp
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print("out frames",NOUT,"missing render frames",sum(1 for k in range(min(film.TOTAL,(NOUT+1)//2)) if k not in fr))
# two-pass loudness: measure, then apply linear gain to hit -15 LUFS with true peak <= -1.5 dBTP (video copied)
import re
m=subprocess.run(["ffmpeg","-hide_banner","-i","raw.mp4","-af","loudnorm=I=-15:TP=-1.8:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(m[m.rindex("{"):m.rindex("}")+1])
af=f"loudnorm=I=-15:TP=-1.8:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.82:level=false,aresample=48000"
subprocess.run(["ffmpeg","-y","-v","error","-i","raw.mp4","-c:v","copy","-af",af,"-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","final.mp4"],check=True)
e=subprocess.run(["ffmpeg","-hide_banner","-i","final.mp4","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
print("LOUD",re.findall(r"I:\s+(-?[\d.]+) LUFS",e)[-1],"TP",re.findall(r"Peak:\s+(-?[\d.]+) dBFS",e)[-1])
