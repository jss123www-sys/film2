# heavy_first.py: order the render starts so the slowest batches go first (the last wave then ends with short jobs).
# Usage: python3 common/heavy_first.py <film_dir> <count> scene:seconds [scene:seconds ...]
#   seconds = measured time of one still of that scene (from the stills round, sNN.txt), or job time from a previous run.
# Prints the JSON list for the frames workflow's `starts` input.
import sys, os, json, runpy
d,count=sys.argv[1],int(sys.argv[2]); cost={int(a):float(b) for a,b in (x.split(":") for x in sys.argv[3:])}
g=runpy.run_path(os.path.join(d,"film.py"),run_name="heavy_first")
T=g["TOTAL"]; so=g["shot_of"]; dflt=sum(cost.values())/max(1,len(cost))
w=[(sum(cost.get(so(f)[1][2],dflt) for f in range(s,min(T,s+count))),s) for s in range(0,T,count)]
print(json.dumps([s for _,s in sorted(w,reverse=True)]))
