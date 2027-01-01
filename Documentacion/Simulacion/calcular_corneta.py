"""Barridos con corneta. Uso: calcular_corneta.py largo boca posicion parte (de 4)"""
import sys
from corneta import *
L, b, r0 = map(float, sys.argv[1:4]); p = int(sys.argv[4])
agua = np.arange(8, 134, 2.0 if r0 == 0 else 6.0)            # cm de agua en el tanque
c = cascada(boca=b, largo=L); ag = list(agua[p::4])
y = ecos_corneta(c, ([None] if p == 0 else []) + [ALTURA + L - a for a in ag], r0)
np.savez(f'k_{L:g}_{b:g}_{r0:g}_{p}.npz', agua=np.array(([np.nan] if p == 0 else []) + ag), y=np.abs(y).astype('f4'))
