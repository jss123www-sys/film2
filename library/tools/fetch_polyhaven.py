# runs on the GitHub runner: pulls CC0 Poly Haven models/textures into library/assets/street/ (own library, CC0 only)
import json, os, re, sys, urllib.request, shutil
UA={"User-Agent":"film2-library/1.0"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)
def jget(u): return json.load(get(u))
def dl(u,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    with get(u) as r, open(dst,"wb") as f: shutil.copyfileobj(r,f)
OUT=sys.argv[1]; MODEL_WORDS=sys.argv[2].split(","); TEX_WORDS=sys.argv[3].split(",")
models=jget("https://api.polyhaven.com/assets?t=models"); texs=jget("https://api.polyhaven.com/assets?t=textures")
def pick(db,words,limit):
    out=[]
    for k,v in db.items():
        blob=(k+" "+v.get("name","")).lower().replace("_"," ")
        if any(re.search(r"\b"+re.escape(w)+r"\b",blob) for w in words): out.append(k)
    return out[:limit]
log=[]; TOT=[0]
for kind,db,words,lim in (("models",models,MODEL_WORDS,40),("textures",texs,TEX_WORDS,20)):
    for k in pick(db,words,lim):
        try:
            fl=jget("https://api.polyhaven.com/files/"+k)
            if kind=="models":
                g=fl["gltf"]["1k"]["gltf"]; sz=g.get("size",0)+sum(i.get("size",0) for i in g.get("include",{}).values())
                if sz>22e6 or TOT[0]+sz>110e6: log.append((kind,k,"SKIP size",str(int(sz/1e6)))); continue
                TOT[0]+=sz; base=os.path.join(OUT,"models",k); dl(g["url"],os.path.join(base,os.path.basename(g["url"])))
                for rel,inc in g.get("include",{}).items(): dl(inc["url"],os.path.join(base,rel))
            else:
                base=os.path.join(OUT,"textures",k)
                for m in ("Diffuse","nor_gl"):
                    if m in fl and "1k" in fl[m]: x=fl[m]["1k"]["jpg"]; dl(x["url"],os.path.join(base,m+".jpg"))
            log.append((kind,k,db[k].get("name"),"|".join(db[k].get("tags",[]))))
        except Exception as e: log.append((kind,k,"FAIL",str(e)[:80]))
open(os.path.join(OUT,"MANIFEST.tsv"),"w").write("\n".join("\t".join(map(str,r)) for r in log)+"\n")
print("\n".join("\t".join(map(str,r)) for r in log))
