import sys
import anillos as an
an.POS=(5.0,8.0,12.0,15.0); an.TROMPAS={'10x7.5':(10,7.5),'10x10':(10,10.0),'10x12.5':(10,12.5)}
if sys.argv[1]=='s': an.sumar('ext',None,3.0,int(sys.argv[2]),4)
else:
    an.juntar('ext'); from anillos import *; Y=np.load('AN_ext.npz'); xx=x[:NT//2]
    for n in ('sin','10x7.5','10x10','10x12.5'):
        L=0 if n=='sin' else 10
        for j,r0 in enumerate(an.POS):
            v=db(Y[n][j],REF); o=[]
            for z in COSTURAS:
                a=L+np.hypot(z,48.5-r0)-3; b=L+np.hypot(z,48.5+r0)+4
                w=(xx>max(a,25))&(xx<b); i=np.argmax(v[w]); o.append((round(float(xx[w][i])-L),round(float(v[w][i]),1)))
            print(n,r0,o)
