import sys
import anillos as an
an.POS=(8.0,); an.TROMPAS={'10x10':(10,10.0)}; n=sys.argv[2]
if sys.argv[1]=='s': an.sumar(n,None,3.0,int(sys.argv[3]),4)
else:
    an.juntar(n); from anillos import *; Y=np.load(f'AN_{n}.npz'); xx=x[:NT//2]
    for q,L in (('sin',0),('10x10',10)):
        v=db(Y[q][0],REF); print(n,HAZ,'umbral %.0f'%UMBRAL,q,[round(float(v[(xx>max(25,L+a))&(xx<L+b)].max()),1) for a,b in ((25,50),(50,78),(78,95),(100,125))])
