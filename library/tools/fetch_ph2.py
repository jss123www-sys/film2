# runner-side: explicit Poly Haven CC0 ids + HDRIs by keyword (own library, CC0 only)
import json, os, re, sys, urllib.request, shutil
UA={"User-Agent":"film2-library/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120)
def jget(u): return json.load(get(u))
def dl(u,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    with get(u) as r, open(dst,"wb") as f: shutil.copyfileobj(r,f)
OUT=sys.argv[1]; MODELS=sys.argv[2].split(","); HDRI=sys.argv[3].split(","); TEX=sys.argv[4].split(","); CAP=float(sys.argv[5])*1e6
tot=0; log=[]
for k in MODELS:
    try:
        g=jget("https://api.polyhaven.com/files/"+k)["gltf"]["1k"]["gltf"]; sz=g.get("size",0)+sum(i.get("size",0) for i in g.get("include",{}).values())
        if tot+sz>CAP: log.append(("model",k,"SKIP size",int(sz/1e6))); continue
        tot+=sz; base=os.path.join(OUT,"models",k); dl(g["url"],os.path.join(base,os.path.basename(g["url"])))
        for rel,inc in g.get("include",{}).items(): dl(inc["url"],os.path.join(base,rel))
        log.append(("model",k,"ok",int(sz/1e6)))
    except Exception as e: log.append(("model",k,"FAIL",str(e)[:60]))
hd=jget("https://api.polyhaven.com/assets?t=hdris")
ids=[k for k,v in hd.items() if any(w and w in (k+" "+" ".join(v.get("tags",[]))+" "+" ".join(v.get("categories",[]))).lower() for w in HDRI)][:8]
for k in ids:
    try:
        h=jget("https://api.polyhaven.com/files/"+k)["hdri"]["1k"]["hdr"]; dl(h["url"],os.path.join(OUT,"hdri",k+"_1k.hdr")); log.append(("hdri",k,"ok",hd[k].get("name")))
    except Exception as e: log.append(("hdri",k,"FAIL",str(e)[:60]))
for k in TEX:
    try:
        fl=jget("https://api.polyhaven.com/files/"+k); base=os.path.join(OUT,"textures",k)
        for m in ("Diffuse","nor_gl","Rough","AO"):
            if m in fl and "1k" in fl[m]: dl(fl[m]["1k"]["jpg"]["url"],os.path.join(base,m+".jpg"))
        log.append(("tex",k,"ok",""))
    except Exception as e: log.append(("tex",k,"FAIL",str(e)[:60]))
open(os.path.join(OUT,"MANIFEST2.tsv"),"w").write("\n".join("\t".join(map(str,r)) for r in log)+"\n"); print("\n".join("\t".join(map(str,r)) for r in log))
