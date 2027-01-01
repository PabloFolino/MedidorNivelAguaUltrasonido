"""Corneta colgando hacia adentro del tanque: la boca queda LARGO cm por debajo de la tapa.
La boca se trata como si estuviera en una tapa a su misma altura; hueco.py comprueba ese atajo.
Uso: dentro.py s caso parte partes | dentro.py j caso     (correr con SIGMA=400)"""
import sys
import numpy as np
import anillos as an, corneta
_perfil = corneta.perfil
C3, C2 = (36.0, 71.0, 106.0), (47.0, 94.0)            # cm de la tapa: 3 costuras (supuesto) y 2 equidistantes en 141 cm
PC = (0.0, 5.0, 8.0, 10.0, 12.0, 15.0, 20.0); PL = (0.0, 5.0, 8.0, 10.0, 15.0, 20.0, 27.0, 33.0, 40.0)
T10 = {'10x7.5': (10, 7.5), '10x10': (10, 10.0), '10x12.5': (10, 12.5)}; T15 = {'15x12.5': (15, 12.5), '15x15': (15, 15.0)}
# caso: costuras, mm, cm de corneta adentro, tapa-agua (None = sin agua), posiciones, cornetas
CASOS = {
 'd3': (C3, 3., 10, None, PC, T10), 'd2': (C2, 3., 10, None, PC, T10),
 'd3f': (C3, 1., 10, None, (6., 8.), {'10x10': (10, 10.)}), 'd2f': (C2, 1., 10, None, (6., 8.), {'10x10': (10, 10.)}),
 'l3': (C3, 3., 15, None, (4., 6., 8.), T15), 'l2': (C2, 3., 15, None, (4., 6., 8.), T15),
 'p2': (C2, 3., 0, None, PL, {'10x10': (10, 10.)}), 'p2f': (C2, 1., 0, None, (6., 8.), {'10x10': (10, 10.)}),
}
for n_, c_ in (('d3', C3), ('d2', C2)):
    for pc in (10, 20, 30, 38, 50, 100): CASOS[f'{n_}n{pc}'] = (c_, 3., 10, 141 - 1.11 * pc, (6.,), {'10x10': (10, 10.)})
CASOS['e3'] = (C3, 3., 10, None, (2., 3., 4., 6.), {'10x9': (10, 9.), '10x10': (10, 10.), '10x11': (10, 11.)}); CASOS['e2'] = (C2,) + CASOS['e3'][1:]
for n_, c_ in (('r3', C3), ('r2', C2)):                # corneta de la capsula MEC-003 v0.2: boca interior de 94 mm y borde de 21 mm
    CASOS[n_] = (c_, 3., 10, None, (3., 5., 6., 8.), {'10x10': (10, 9.4)})
    for pc in (20, 50, 100): CASOS[f'{n_}n{pc}'] = (c_, 3., 10, 141 - 1.11 * pc, (5.,), {'10x10': (10, 9.4)})
def con_borde(z, boca=9.4, curva='exp', garganta=2.5, largo=10.):
    z = np.asarray(z, float); r = _perfil(z, boca, curva, garganta, largo)
    return np.where(z < .25, 1.25 - .2 * z / .25, np.where(z < .6, np.minimum(1.05 + (z - .25), r), r))
def fijar(n):
    cs, mm, dentro, d, pos, tr = CASOS[n]; an.POS = pos; an.TROMPAS = tr
    corneta.perfil = an.perfil = con_borde if n[0] == 'r' else _perfil
    return mm, None if d is None else d - dentro, tuple(c - dentro for c in cs), dentro
if __name__ == '__main__':
    n = sys.argv[2]; mm, d, cs, _ = fijar(n)
    if sys.argv[1] == 's': an.sumar(n, d, mm, int(sys.argv[3]), int(sys.argv[4]), anillos=cs)
    else: an.juntar(n)
