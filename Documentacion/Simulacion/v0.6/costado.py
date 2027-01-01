import sys
from modelo_ecos import *
p=int(sys.argv[1]); D=np.arange(20,133,1.0)[p::4]; r=float(sys.argv[2])
np.savez(f's_{r:g}_{p}.npz',D=D,y=np.abs(ecos(D,r).sum(1)).astype('f4'))
