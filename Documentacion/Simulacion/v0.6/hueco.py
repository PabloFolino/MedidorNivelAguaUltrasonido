"""Comprueba el atajo de dentro.py en el eje: agrega el hueco entre la corneta, la pared y la tapa (exacto)."""
from costuras import *
from costuras import _mod,_integral
from scipy.special import yv, jvp, yvp
from scipy.optimize import brentq
import sys
def anular(a,b):
    F=lambda q:jv(1,q*a)*yv(1,q*b)-jv(1,q*b)*yv(1,q*a); q=np.arange(1,KM,1.0); v=F(q); r=[0]+[brentq(F,q[i],q[i+1]) for i in np.where(v[:-1]*v[1:]<0)[0]]
    return np.array(r)
def corrida(d,anillos,cc,L,hueco):
    Rg=DIAM_AF/200; a=cc['r']; b,nb=_mod(Rg,KM); Mh=2*np.pi*_integral(cc['a'],b,a)*cc['na'][:,None]*nb[None,:]; Id=np.eye(len(cc['a'])); I=np.eye(len(b))
    if hueco:
        q=anular(a,Rg); r=np.linspace(a,Rg,4001); wr=np.full(len(r),r[1]-r[0]); wr[[0,-1]]/=2; wr=wr*r*2*np.pi
        P=np.array([np.ones(len(r)) if v==0 else jv(0,v*r)*yv(1,v*a)-jv(1,v*a)*yv(0,v*r) for v in q]); P/=np.sqrt((P**2*wr).sum(1))[:,None]
        Ma=(P*wr)@(jv(0,np.outer(r,b))*nb)
    H=np.zeros(len(f),complex)
    for i in range(0,len(f)):
        _,_,Y,G=carga(d,DIAM_AF,anillos,3.0,10.0,i); Z=np.linalg.solve((I-G).T,(I+G).T).T/Y[None,:]
        if hueco:
            kz=np.sqrt(k[i]**2-q**2+0j); kz=np.where(kz.imag>0,-kz,kz); e=np.exp(-2j*kz*L/100); Ya=kz/k[i]*(1-e)/(1+e)
            Z=np.linalg.solve(I+Z@(Ma.T*Ya)@Ma,Z)
        ZY=(Mh@Z@Mh.T)*cc['Y'][i]; R=cc['R'][i]; H[i]=cc['c0'][i]+cc['g'][i]@np.linalg.solve((R+Id)-ZY@(R-Id),(ZY-Id)@cc['s'][i])
    p=np.zeros(NT,complex); p[:len(f)]=H*ESP
    return db(np.fft.ifft(p)*np.exp(SIGMA*tau)*10**(-ALFA*(2*np.maximum(x,0)/100)/20),REF)
if __name__=='__main__':
    cs=(26.,61.,96.); d={'v':None,'m':75.5}[sys.argv[1]]; cc=cascada(boca=10.,largo=10)
    for h in (0,1):
        v=corrida(d,cs,cc,10,h); print(sys.argv[1],'hueco' if h else 'atajo',[(a,round(float(v[(x>a)&(x<b)].max()),1),round(float(x[(x>a)&(x<b)][np.argmax(v[(x>a)&(x<b)])]))) for a,b in ((25,40),(40,60),(60,80),(80,100),(100,125),(125,150))],flush=True)
