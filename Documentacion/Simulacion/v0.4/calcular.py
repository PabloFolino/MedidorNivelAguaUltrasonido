"""Barridos que usan las graficas. Uso: calcular.py centro | corrido <parte> | posicion <parte> | tubo"""
import sys
from modelo_ecos import *
que = sys.argv[1]; parte = int(sys.argv[2]) if len(sys.argv) > 2 else 0
P = 4; CORRIDO = 20.0
D = np.arange(13, 133, 1.0)
if que == 'centro': np.save('d_centro.npy', np.abs(ecos(D, 0).sum(1)).astype('f4'))
if que == 'corrido': np.save(f'd_corrido{parte}.npy', np.abs(ecos(D[parte::P], CORRIDO).sum(1)).astype('f4'))
if que == 'posicion':
    r = np.arange(0, 28.1, 1.0)[parte::P]
    np.save(f'd_pos{parte}.npy', np.array([np.abs(ecos([126.0], q, toques=1)[0]) for q in r]).astype('f4'))
if que == 'tubo': np.save('d_tubo.npy', np.abs(con_tubo([None, 35.0], 10.4, 21.0)).astype('f4'))
if que == 'haz':
    y = np.abs(ecos([126.0], parte, toques=1)[0]); g = lambda a, b: round(float(db(y[0][(x > a) & (x < b)].max(), REF)), 1)
    print('HAZ', HAZ, 'posicion', parte, 'lateral 33-55, 55-88, 88-110:', g(33, 55), g(55, 88), g(88, 110), 'umbral', round(UMBRAL))
