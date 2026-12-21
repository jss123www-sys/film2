# Follow card v11 (Levi 21.12.2026). Spec: common/follow-card-v11/SPEC.md. Replaces follow_pop.py (v6) in every new video.
# Overlay on the running video (no freeze/blur). fc=FollowCard(); im=fc.apply(im,t) for 0<=t<fc.DUR. Narration for the card = common/follow_line_v11.mp3
# (2.88 s, "תעקבו" starts at T_TAP=2.16 s). Main narration pauses for the line; card is placed at 35-50% of the video at a sentence gap.
# SFX: pop (vol .55) at 0.00, click (vol .70) at T_TAP.  End line: endline(im,t_from_end,n) draws "עוד N סרטונים כאלה בפרופיל" in the last second.
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
_H=os.path.dirname(os.path.abspath(__file__))
W,H=1080,1920; SS=2
LINE_DUR=2.88; T_TAP=2.16; DUR=LINE_DUR+0.3
RED=(254,44,85); GREY=(58,58,62); WHITE=(255,255,255); YEL=(255,214,10)
PX0,PY0,PW,PH=70,1140,940,410
FONT=os.path.join(_H,"fonts","Rubik.ttf"); AVATAR=os.path.join(_H,"follow-card-v11","avatar.png")
POP="aevalsrc='0.7*exp(-t*30)*sin(2*PI*t*(300+2200*t))':s=48000:d=0.25"
CLICK="aevalsrc='0.6*exp(-t*60)*sin(2*PI*t*1400)':s=48000:d=0.1"
SFX=[(POP,0.00,0.55),(CLICK,T_TAP,0.70)]
def _font(px,var="Bold"):
    f=ImageFont.truetype(FONT,int(px*SS),layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_name(var); return f
def _ss(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def _eo(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def _fit(d,text,px,maxw,var="Bold"):
    while px>20:
        f=_font(px,var); bb=d.textbbox((0,0),text,font=f,anchor="ms")
        if bb[2]-bb[0]<=maxw*SS: return f
        px-=2
    return _font(px,var)
class FollowCard:
    DUR=DUR; T_TAP=T_TAP; LINE_DUR=LINE_DUR; SFX=SFX
    def __init__(self):
        self.av=Image.open(AVATAR).convert("RGB")
        self.dim=Image.new("RGBA",(W,H),(0,0,0,55))
        self.a=self._card(False); self.b=self._card(True)
    def _button(self,grey,pressed):
        bw,bh=420,92; m=40; w,h=(bw+2*m)*SS,(bh+2*m)*SS
        im=Image.new("RGBA",(w,h),(0,0,0,0)); lift=2 if pressed else 6
        sh=Image.new("RGBA",(w,h),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle(((m+8)*SS,(m+lift)*SS,(m+bw-8)*SS,(m+bh+lift)*SS),16*SS,fill=(0,0,0,140))
        im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(8*SS)))
        d=ImageDraw.Draw(im); d.rounded_rectangle((m*SS,m*SS,(m+bw)*SS,(m+bh)*SS),16*SS,fill=(GREY if grey else RED)+(255,))
        f=_font(48); d.text((w/2,(m+bh/2)*SS),"עוקב" if grey else "תעקבו",font=f,fill=WHITE,anchor="mm")
        return im.resize((w//SS,h//SS),Image.LANCZOS)
    def _card(self,followed):
        """static panel (no button) 940x410 + shadow margin, RGBA, returns (panel_with_shadow, (ox,oy))"""
        m=60; w,h=PW+2*m,PH+2*m; S=SS
        im=Image.new("RGBA",(w*S,h*S),(0,0,0,0))
        sh=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((m*S,(m+14)*S,(m+PW)*S,(m+PH+14)*S),40*S,fill=(0,0,0,160))
        im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(18*S)))
        d=ImageDraw.Draw(im); d.rounded_rectangle((m*S,m*S,(m+PW)*S,(m+PH)*S),40*S,fill=(18,18,20,236))
        ax=m+PW-60-150; ay=m+40
        av=self.av.resize((150*S,150*S),Image.LANCZOS); mk=Image.new("L",(150*S,150*S),0); ImageDraw.Draw(mk).ellipse((0,0,150*S-1,150*S-1),fill=255)
        d.ellipse(((ax-4)*S,(ay-4)*S,(ax+154)*S,(ay+154)*S),fill=WHITE); im.paste(av,(ax*S,ay*S),mk); d=ImageDraw.Draw(im)
        bx,by=ax+75,ay+150; r=26
        d.ellipse(((bx-r)*S,(by-r)*S,(bx+r)*S,(by+r)*S),fill=WHITE if followed else RED)
        if followed:
            p=[(bx-11,by+1),(bx-3,by+9),(bx+12,by-9)]; d.line([(x*S,y*S) for x,y in p],fill=RED,width=6*S,joint="curve")
        else:
            d.line([((bx-11)*S,by*S),((bx+11)*S,by*S)],fill=WHITE,width=6*S); d.line([(bx*S,(by-11)*S),(bx*S,(by+11)*S)],fill=WHITE,width=6*S)
        tx=ax-36
        d.text((tx*S,(m+78)*S),"the.dan.studio",font=_font(54),fill=WHITE,anchor="rm")
        d.text((tx*S,(m+140)*S),"שאלות שכולם חשבו עליהן",font=_font(36,"Medium"),fill=(200,200,205),anchor="rm")
        d.text(((m+PW/2)*S,(m+250)*S),"כל יום מסבירים פה משהו חדש",font=_fit(d,"כל יום מסבירים פה משהו חדש",48,PW-80),fill=YEL,anchor="mm")
        return im.resize((w,h),Image.LANCZOS)
    def apply(self,im,t,pressed_dt=0.12):
        if not (0<=t<DUR): return im
        k_in=_eo(t/0.25); k_out=_ss((t-(DUR-0.30))/0.30) if t>DUR-0.30 else 0.0
        a=k_in*(1-k_out); dy=60*(1-k_in)-30*k_out*(-1)*0+30*k_out
        if a<=0.003: return im
        out=im.convert("RGBA"); dim=self.dim.copy(); dim.putalpha(dim.split()[3].point(lambda v:int(v*a))); out=Image.alpha_composite(out,dim)
        followed=t>=T_TAP+pressed_dt; card=self.b if followed else self.a; m=60
        c=card.copy(); 
        if a<1: c.putalpha(c.split()[3].point(lambda v:int(v*a)))
        oy=round(dy); out.alpha_composite(c,(PX0-m,PY0-m+oy))
        # button
        pressed=T_TAP<=t<T_TAP+pressed_dt
        btn=self._button(followed,pressed); sc=0.93 if pressed else 1.0
        if sc!=1.0: btn=btn.resize((round(btn.width*sc),round(btn.height*sc)),Image.LANCZOS)
        if a<1: btn.putalpha(btn.split()[3].point(lambda v:int(v*a)))
        cx,cy=PX0+PW//2,PY0+345+oy; out.alpha_composite(btn,(cx-btn.width//2,cy-btn.height//2))
        return out.convert("RGB")
def endline(im,t_left,n,span=1.0):
    """last second: 'עוד N סרטונים כאלה בפרופיל' (N = real profile video count at upload). t_left = seconds until the end of the video."""
    if not (0<=t_left<=span): return im
    k=_ss((span-t_left)/0.25); out=im.convert("RGBA")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); txt=f"עוד {n} סרטונים כאלה בפרופיל"
    f=_font(64); y=1500
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((W/2,y+4),txt,font=f,fill=(0,0,0,200),anchor="mm"); sh=sh.filter(ImageFilter.GaussianBlur(6))
    d.text((W/2,y),txt,font=f,fill=(255,255,255,255),anchor="mm")
    ov=Image.alpha_composite(sh,ov); ov.putalpha(ov.split()[3].point(lambda v:int(v*k)))
    return Image.alpha_composite(out,ov).convert("RGB")
if __name__=="__main__":
    import sys; fc=FollowCard(); ts=[0.0,0.12,0.25,1.0,2.1,2.2,2.5,3.0]
    sheet=Image.new("RGB",(4*540,2*520))
    for i,t in enumerate(ts):
        bg=Image.new("RGB",(W,H),(70,90,110)); im=fc.apply(bg,t).crop((0,1060,1080,2000-0)).resize((540,470)); sheet.paste(im,((i%4)*540,(i//4)*520))
        ImageDraw.Draw(sheet).text(((i%4)*540+6,(i//4)*520+6),f"t={t}",fill=(255,255,0))
    sheet.save(sys.argv[1] if len(sys.argv)>1 else "follow_v11_sheet.jpg",quality=90)
