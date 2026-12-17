# follow pop-up (Levi 17.12, replaces the old follow card in ALL the.dan.studio videos).
# Overlay on the running video: no pause/freeze/blur, narration keeps playing. 1.5 s, once per video (~55-65% in, at a sentence gap).
# 1080x1920, centre (540,1080), pill 400x112, red #FE2C55 "תעקבו" + plus -> from 0.62 s grey #3A3A3E "עוקב" + tick.
# Use: fp=FollowPop(); im=fp.apply(im, t) for 0<=t<DUR;  SFX: pop (vol .55) at 0.00, click (vol .70) at 0.62 -> ffmpeg adelay+amix normalize=0.
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DUR=1.5; CX,CY=540,1080; PW,PH=400,112; SS=3; MARG=40
RED=(254,44,85); GREY=(58,58,62); WHITE=(255,255,255)
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts","Rubik.ttf")
POP="aevalsrc='0.7*exp(-t*30)*sin(2*PI*t*(300+2200*t))':s=48000:d=0.25"
CLICK="aevalsrc='0.6*exp(-t*60)*sin(2*PI*t*1400)':s=48000:d=0.1"
SFX=[(POP,0.00,0.55),(CLICK,0.62,0.70)]          # (lavfi source, offset s, volume)
def _font(px):
    f=ImageFont.truetype(FONT,px*SS,layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name("Bold"); return f
def _ss(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def _back(x,c=1.70158): x=max(0.0,min(1.0,x)); return 1+(c+1)*(x-1)**3+c*(x-1)**2
def _button(color,text,icon):
    """pill + soft shadow at 3x, RGBA, size (PW+2*MARG)x(PH+2*MARG) *3"""
    w,h=(PW+2*MARG)*SS,(PH+2*MARG)*SS; im=Image.new("RGBA",(w,h),(0,0,0,0))
    box=(MARG*SS,MARG*SS,(MARG+PW)*SS,(MARG+PH)*SS)
    sh=Image.new("RGBA",(w,h),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((box[0],box[1]+8*SS,box[2],box[3]+8*SS),PH*SS//2,fill=(0,0,0,100))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(10*SS)))
    d=ImageDraw.Draw(im); d.rounded_rectangle(box,PH*SS//2,fill=color+(255,))
    f=_font(58); bb=d.textbbox((0,0),text,font=f,anchor="ls"); tw=bb[2]-bb[0]
    IC=34*SS; gap=22*SS; gw=IC+gap+tw; x0=(w-gw)/2; cy=h/2
    ix=x0+IC/2; sw=9*SS; r=IC/2
    if icon=="plus":
        d.line([(ix-r,cy),(ix+r,cy)],fill=WHITE,width=sw); d.line([(ix,cy-r),(ix,cy+r)],fill=WHITE,width=sw)
        for dx in (-r,r): d.ellipse((ix+dx-sw/2,cy-sw/2,ix+dx+sw/2,cy+sw/2),fill=WHITE)
        for dy in (-r,r): d.ellipse((ix-sw/2,cy+dy-sw/2,ix+sw/2,cy+dy+sw/2),fill=WHITE)
    else:
        p=[(ix-r*0.95,cy+r*0.05),(ix-r*0.30,cy+r*0.70),(ix+r*0.95,cy-r*0.65)]
        d.line(p,fill=WHITE,width=sw,joint="curve")
        for q in (p[0],p[2]): d.ellipse((q[0]-sw/2,q[1]-sw/2,q[0]+sw/2,q[1]+sw/2),fill=WHITE)
    # text vertically centred on the cap/x-height box of the Hebrew letters
    m=d.textbbox((0,0),text,font=f,anchor="ls"); ty=cy-(m[1]+m[3])/2
    d.text((x0+IC+gap-m[0],ty),text,font=f,fill=WHITE,anchor="ls")
    return im
class FollowPop:
    def __init__(self):
        self.a=_button(RED,"תעקבו","plus"); self.b=_button(GREY,"עוקב","tick")
    def state(self,t):
        """(scale, alpha, grey?) at time t in [0,1.5]"""
        s=_back(t/0.30)
        if 0.56<=t<=0.82: s*=1-0.10*math.sin((t-0.56)/0.26*math.pi)
        a=1.0
        if t>DUR-0.28: k=_ss((t-(DUR-0.28))/0.28); a=1-k; s*=1-0.35*k
        return s,a,t>=0.62
    def apply(self,im,t):
        if not (0<=t<DUR): return im
        s,a,grey=self.state(t)
        if s<=0.01 or a<=0: return im
        src=self.b if grey else self.a; w,h=src.size; nw,nh=max(2,round(w/SS*s)),max(2,round(h/SS*s))
        btn=src.resize((nw,nh),Image.LANCZOS)
        if a<1: btn.putalpha(btn.split()[3].point(lambda v:int(v*a)))
        out=im.convert("RGBA"); out.alpha_composite(btn,(round(CX-nw/2),round(CY-nh/2))); return out.convert("RGB")
if __name__=="__main__":     # contact sheet on a grey test frame
    import sys; fp=FollowPop(); ts=[0.0,0.1,0.2,0.3,0.45,0.58,0.62,0.7,0.9,1.2,1.35,1.48]
    sheet=Image.new("RGB",(4*400,3*400))
    for i,t in enumerate(ts):
        bg=Image.new("RGB",(1080,1920),(70,90,110)); im=fp.apply(bg,t).crop((140,880,940,1280)).resize((400,200)); sheet.paste(im,((i%4)*400,(i//4)*400)); ImageDraw.Draw(sheet).text(((i%4)*400+6,(i//4)*400+6),f"t={t}",fill=(255,255,0))
    sheet.crop((0,0,1600,1200)).save(sys.argv[1] if len(sys.argv)>1 else "follow_sheet.jpg",quality=90)
