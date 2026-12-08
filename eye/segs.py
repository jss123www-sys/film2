import sys
f=int(sys.argv[1]); ft=f/10
S=[(0,8.3,9),(8.3,17.3,3),(17.3,22.6,4),(22.6,26.0,5),(26.0,29.4,6),(29.4,33,7)]
for a,b,s in S:
    if ft<b or s==7:
        print(s,round(ft,2),round((ft-a)/(b-a),3)); break
