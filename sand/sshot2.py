import sys
FPS=15; B=[0,2.2,5.0,8.0,12.4,17.2,23.2,29.1,32.3,38.4,40.6,44.6,49.12]; SC=[101,102,103,104,106,107,108,109,110,111,112,113]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(len(SC)) if t>=B[j]) if t<B[-1] else len(SC)-1
print(SC[i], round(min(1.0,(t-B[i])/(B[i+1]-B[i])),4), round(B[i+1]-B[i],3))
