# cover.py IN OUT "line1|line2" [cy]: 1080x1920 channel cover, title centred in the safe zone, JPG <= 1 MB
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src,out,txt=sys.argv[1],sys.argv[2],sys.argv[3]; cy=int(sys.argv[4]) if len(sys.argv)>4 else 880
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
im=Image.open(src).convert("RGB")
W,H=1080,1920; r=max(W/im.width,H/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
x0,y0=(im.width-W)//2,(im.height-H)//2; im=im.crop((x0,y0,x0+W,y0+H))
lines=txt.split("|"); YEL=(255,207,51)
def fnt(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
sizes=[]
for l in lines:
    s=150
    while s>90:
        bb=ImageDraw.Draw(im).textbbox((0,0),l,font=fnt(s),stroke_width=14)
        if bb[2]-bb[0]<=W-120: break
        s-=6
    sizes.append(s)
gap=26; hs=[s*1.18 for s in sizes]; total=sum(hs)+gap*(len(lines)-1); top=cy-total/2
# soft dark band behind the title so it reads on any frame
band=Image.new("L",(W,H),0); bd=ImageDraw.Draw(band); bd.rectangle((0,top-70,W,top+total+70),fill=125)
band=band.filter(ImageFilter.GaussianBlur(60)); dark=Image.new("RGB",(W,H),(0,0,0)); im=Image.composite(dark,im,band)
d=ImageDraw.Draw(im); y=top
for i,(l,s,h) in enumerate(zip(lines,sizes,hs)):
    f=fnt(s); bb=d.textbbox((0,0),l,font=f); x=(W-(bb[2]-bb[0]))/2-bb[0]
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh); sd.text((x+8,y+10-bb[1]),l,font=f,fill=(0,0,0,170),stroke_width=14,stroke_fill=(0,0,0,170))
    im.paste(sh.filter(ImageFilter.GaussianBlur(6)),(0,0),sh.filter(ImageFilter.GaussianBlur(6)))
    d=ImageDraw.Draw(im); d.text((x,y-bb[1]),l,font=f,fill=(255,255,255) if i==0 else YEL,stroke_width=14,stroke_fill=(0,0,0))
    y+=h+gap
q=92
while True:
    im.save(out,quality=q,optimize=True,progressive=True)
    import os
    if os.path.getsize(out)<=1_000_000 or q<60: break
    q-=4
print(out,os.path.getsize(out),"q",q,"title y",int(top),int(top+total))
