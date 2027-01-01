"""Barrido fino de nivel. Uso: fino.py largo boca pos(0 centro,1 a 10 cm,2 costado) parte"""
from grilla import *
L, b, q, p = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
niv = np.unique(np.r_[np.arange(5, 101, 5.0), 98])[p::4]; c = cascada(boca=b, largo=L)
y = np.abs(ecos_corneta(c, [ALTURA + L - LLENO * v / 100 for v in niv], (0.0, 10.0, costado(b))[q])).astype('f4')
np.savez(f'f_{L:g}_{b:g}_{q}_{p}.npz', niv=niv, y=y)
