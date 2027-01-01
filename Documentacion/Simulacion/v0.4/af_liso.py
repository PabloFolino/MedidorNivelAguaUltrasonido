"""Affinity sin costuras: barrido de nivel con el sensor corrido, y posicion."""
import sys
from grilla import *
q=sys.argv[1]
if q=='pos':
    p=int(sys.argv[2]); r=np.arange(0,45,1.0)[p::2]; np.savez(f'af_pos{p}.npz',r=r,y=np.array([np.abs(ecos([126.0],a,diam=97,toques=1)[0,0]) for a in r]).astype('f4'))
