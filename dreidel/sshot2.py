import sys
FPS=15; B=[0,3.6,9.4,13.0,16.4,21.0,25.0,29.0,35.6]; SC=[1,2,3,4,5,6,8,7]
f=int(sys.argv[1]); t=f/FPS
i=max(j for j in range(len(SC)) if t>=B[j]) if t<B[-1] else len(SC)-1
print(SC[i], round(min(1.0,(t-B[i])/(B[i+1]-B[i])),4), round(B[i+1]-B[i],3))
