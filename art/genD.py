"""The scratch: half a turn of record with four stabs pressed into it, read back at the hand's speed."""
import numpy as np
SR=44100; N=79380//2; rng=np.random.default_rng(11)
def band(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(f/lo)**2/(1+(f/lo)**2)/(1+(f/hi)**4)**.5,len(x))
def formants(x,fs):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); H=sum(g/(1+((f-c)/w)**2) for c,w,g in fs); return np.fft.irfft(X*H,len(x))
out=np.zeros(N); step=N//4
# base pitch, sweep up and back ("wick"), or down ("ah"), length, level, vowel
A=[(820,110,1.),(1250,140,.9),(2700,260,.55)]; I=[(430,90,.7),(1900,170,1.),(2900,280,.7)]
for i,(f0,a,b,c,ln,g,v) in enumerate([(210,.75,1.9,1.1,.80,1.,A),(250,1.5,2.3,.8,.62,.85,I),(210,1.7,1.2,.6,.84,1.,A),(270,.9,2.4,1.5,.58,.8,I)]):
    n=int(step*ln); u=np.arange(n)/n; k=np.interp(u,[0,.35,1],[a,b,c]); ph=np.cumsum(f0*k)/SR
    saw=2*(ph%1)-1; det=2*((ph*1.007+.3)%1)-1; hiss=rng.standard_normal(n)*.9*k/k.max()
    x=formants(saw+.7*det+hiss,v); x/=np.sqrt((x**2).mean())
    e=np.minimum(u/.03,1)*np.minimum((1-u)/.22,1)**1.3*(.75+.25*np.cos(6.28*u))
    out[i*step:i*step+n]+=np.tanh(x*.8)*e*g
out=band(out,260,7000)+band(rng.standard_normal(N),900,5200)*.05      # the needle in the groove
out=out/abs(out).max()*30000
out.round().astype('<i2').tofile('../gen/scratch.bin')
open('../gen/assets4.h','w').write(f'enum {{ SCRATCH_N={N} }};\nextern const unsigned char a_scratch[];\n')
open('../gen/assets4.S','w').write('.section .note.GNU-stack,"",%progbits\n.section .rodata\n.balign 16\n.globl a_scratch\na_scratch:\n.incbin "gen/scratch.bin"\n')
print('rms',int(np.sqrt((out**2).mean())))
