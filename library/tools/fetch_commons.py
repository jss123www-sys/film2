# runner-side: reference photos from Wikimedia Commons categories/files, with license info (references only)
import json, os, sys, urllib.request, urllib.parse, shutil, time
UA={"User-Agent":"film2-reference-fetch/1.0 (reference photos for 3D modelling)"}
API="https://commons.wikimedia.org/w/api.php"
def api(**p):
    p["format"]="json"; u=API+"?"+urllib.parse.urlencode(p)
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
OUT=sys.argv[1]; CATS=[c for c in sys.argv[2].split("|") if c]; FILES=[f for f in sys.argv[3].split("|") if f]; PER=int(sys.argv[4])
os.makedirs(OUT,exist_ok=True); log=[]
titles=list(FILES)
for c in CATS:
    try:
        r=api(action="query",list="categorymembers",cmtitle="Category:"+c,cmtype="file",cmlimit=str(PER)); titles+= [m["title"] for m in r["query"]["categorymembers"]]
    except Exception as e: log.append((c,"CATFAIL",str(e)[:60]))
seen=set()
for t in titles:
    if t in seen: continue
    seen.add(t)
    try:
        time.sleep(2); r=api(action="query",titles=t,prop="imageinfo",iiprop="url|extmetadata",iiurlwidth="1400"); pg=list(r["query"]["pages"].values())[0]; ii=pg["imageinfo"][0]; em=ii.get("extmetadata",{})
        lic=em.get("LicenseShortName",{}).get("value","?"); auth=em.get("Artist",{}).get("value","?")[:60]; u=ii.get("thumburl") or ii["url"]
        fn=t.replace("File:","").replace(" ","_").replace("/","_")
        dst=os.path.join(OUT,fn)
        if not os.path.exists(dst):
            for att in range(6):
                try:
                    with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90) as rr, open(dst,"wb") as f: shutil.copyfileobj(rr,f)
                    break
                except Exception as e2:
                    if "429" in str(e2): time.sleep(20*(att+1))
                    else: raise
        log.append((fn,lic,auth,ii.get("descriptionurl",""))); time.sleep(5)
    except Exception as e: log.append((t,"FAIL",str(e)[:80],""))
open(os.path.join(OUT,"LICENSES.tsv"),"w").write("\n".join("\t".join(map(str,r)) for r in log)+"\n"); print("\n".join("\t".join(map(str,r)) for r in log))
