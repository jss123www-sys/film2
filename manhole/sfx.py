# synthesized sound effects for the two-part sample (roll, clang, thud, groan); returns a mono wav per part, times relative to the part start
import numpy as np, wave
SR=44100
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/max(a,1e-4),1.0)*np.exp(-t/d)
def thud(L,f=62,d=0.22,g=1.0):
    n=int(SR*L); t=np.arange(n)/SR; x=np.sin(2*np.pi*(f+40*np.exp(-t*30))*t)*np.exp(-t/d)+0.25*np.random.randn(n)*np.exp(-t/0.03); return g*x
def clang(L=1.3,g=1.0):
    n=int(SR*L); t=np.arange(n)/SR; x=0
    for f,a in ((410,1),(683,.8),(1090,.6),(1560,.5),(2210,.3)): x=x+a*np.sin(2*np.pi*f*t)*np.exp(-t/(0.35*(600/f)**0.35))
    return g*0.3*x*np.minimum(t/0.002,1)
def roll(L,g=1.0):
    n=int(SR*L); t=np.arange(n)/SR; x=np.random.randn(n); k=np.ones(40)/40; x=np.convolve(x,k,'same')
    x=x*(0.5+0.5*np.sin(2*np.pi*(3+6*t/L)*t)**2)*np.minimum(t/0.08,1)*np.minimum((L-t)/0.12,1); return g*0.9*x
def groan(L,g=1.0):
    n=int(SR*L); t=np.arange(n)/SR; f=52+14*np.sin(2*np.pi*0.7*t)+10*t/L*8; ph=2*np.pi*np.cumsum(f)/SR
    x=(np.sin(ph)+0.5*np.sin(2*ph)+0.3*np.sin(3*ph))*np.minimum(t/0.4,1)*np.minimum((L-t)/0.3,1); return g*0.5*x
def mk(events,total,path):
    out=np.zeros(int(SR*total))
    for t0,x in events:
        i=int(t0*SR); j=min(len(out),i+len(x)); 
        if i<len(out): out[i:j]+=x[:j-i]
    out=np.tanh(out*1.2)*0.9; w=wave.open(path,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
np.random.seed(3)
A=[(0.0,roll(1.1,0.8)),(1.12,thud(0.6,60,0.25,1.0)),(1.15,clang(1.0,0.5)),(1.62,thud(0.3,70,0.12,0.5)),
   (5.93,clang(1.4,1.0)),(5.95,thud(0.3,80,0.1,0.6)),(6.3,clang(0.8,0.35)),(7.23,thud(0.7,55,0.3,1.0)),
   (8.05,thud(0.5,68,0.2,0.9)),(8.07,clang(0.7,0.25)),(9.25,thud(0.5,66,0.2,0.9)),(9.27,clang(0.7,0.25)),(10.45,thud(0.5,64,0.2,0.9)),(10.47,clang(0.7,0.25))]
mk(A,11.3,"sfx_A.wav")
kt=[5.17,5.81,6.33,7.04]
B=[(0.9,thud(0.4,90,0.12,0.7)),(0.95,groan(6.4,0.9))]+[(k+17.541-17.541+0.0,thud(0.35,75,0.1,0.8)) for k in kt]+[(7.4,groan(3.2,0.8)),(7.5,thud(0.4,90,0.12,0.7))]
mk(B,10.8,"sfx_B.wav")
