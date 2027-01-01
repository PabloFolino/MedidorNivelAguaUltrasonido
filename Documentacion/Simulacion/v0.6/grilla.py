"""Compara cornetas. Uso: grilla.py parte de  -> guarda g_{largo}_{boca}_{posicion}.npz"""
import os, sys, time
from corneta import *
LLENO = 112.0                                   # cm de agua con el tanque al 100 % (28 cm libres)
LARGOS, BOCAS = (10, 15, 20, 25, 30, 35), (7.5, 10.0, 12.5, 15.0)
def costado(b): return DIAMETRO / 2 - b / 2 - 1.0      # boca a 1 cm de la pared
if __name__ == '__main__':
    p, n = int(sys.argv[1]), int(sys.argv[2]); casos = [(L, b, q) for L in LARGOS[::-1] for b in BOCAS[::-1] for q in (0, 1, 2)]
    casos = [c for i, c in enumerate(casos) if (i // 3) % n == p]; ant = None
    for L, b, q in casos:
        t = time.time(); nom = f'g_{L}_{b:g}_{q}.npz'
        if os.path.exists(nom): continue
        if ant != (L, b): c = cascada(boca=b, largo=L); ant = (L, b)
        r0 = (0.0, 10.0, costado(b))[q]; niv = np.array([10, 30, 50, 70, 90, 100.] if q == 0 else [10, 50, 100.])
        y = np.abs(ecos_corneta(c, [None] + [ALTURA + L - LLENO * v / 100 for v in niv], r0)).astype('f4')
        np.savez(nom, niv=np.r_[np.nan, niv], y=y, r0=r0); print(nom, round(time.time() - t, 1), flush=True)
