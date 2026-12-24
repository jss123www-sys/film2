# motion preview sheet: every 8th frame at 30 fps (0.27 s apart), spoken word under each frame
import os,glob,json
from PIL import Image,ImageDraw,ImageFont
os.environ["S2"]="1"; import film
TXT=["למה הכול עגול?","למה מכסה ביוב הוא עגול? יש כמה סיבות.","אחת: הוא לא יכול ליפול דרך החור.","שתיים: הוא מתיישב מושלם, לא משנה איך מניחים אותו.",None,"ויש עוד סיבה: כשלוחצים על מרובע, המאמץ מתרכז בפינות. כאן, כאן, כאן וכאן.","בעיגול המאמץ מתפזר שווה על כל ההיקף."]
L=json.load(open("narration/lines.json"))["lines"]; ORDER=[0,1,2,3,None,5,6]
words=[]
for t,idx in zip(TXT,ORDER):
    if t is None: continue
    ln=L[idx]; ws=t.split(); a=ln["speech_start"]; b=ln["speech_end"]
    if ln["start_in_full"]>0 and a<ln["start_in_full"]: a+=ln["start_in_full"]; b+=ln["start_in_full"]
    tot=sum(len(w) for w in ws); c=a
    for w in ws: d=(b-a)*len(w)/tot; words.append([w,c,c+d]); c+=d
# measured onsets of the four "כאן" (silence analysis of 06.mp3, +17.541)
kn=[w for w in words if w[0].startswith(("כאן","וכאן"))]
for w,s in zip(kn,[22.71,23.35,23.87,24.58]): w[2]=w[2]-w[1]+s; w[1]=s
json.dump(words,open("narration/words_est.json","w"),ensure_ascii=False)
def spoken(t):
    cur=[w for w in words if w[1]-0.02<=t<w[2]+0.05]; return cur[-1][0].strip(".,:?") if cur else ""
F=ImageFont.truetype("fonts/DejaVuSans-Bold.ttf",13,layout_engine=ImageFont.Layout.RAQM)
fs=sorted(glob.glob("prev/p*.png")); ims=[Image.open(f).convert("RGB") for f in fs]; w,h=ims[0].size
cols=14; rows=(len(ims)+cols-1)//cols; c=Image.new("RGB",(w*cols,(h+36)*rows),(16,16,16)); d=ImageDraw.Draw(c)
for k,(f,im) in enumerate(zip(fs,ims)):
    n=int(os.path.basename(f)[1:6]); t=film.t_of(n); i,(nm,D,sc),u=film.shot_of(n); x=(k%cols)*w; y=(k//cols)*(h+36)
    c.paste(im,(x,y)); d.text((x+3,y+h+2),"%.2fs %s"%(t,nm),font=F,fill=(190,190,190)); d.text((x+3,y+h+18),spoken(t),font=F,fill=(255,217,61))
c.save("prev_sheet.jpg",quality=80); print(c.size,len(ims))
