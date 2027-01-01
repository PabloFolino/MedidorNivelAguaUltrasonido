"""Corre todos los calculos (4 procesos a la vez) y dibuja las graficas en Images5/.
   python ejecutar.py          todo, cerca de una hora y media
   python ejecutar.py tanque   solo el tanque de 70 x 140 cm
   python ejecutar.py affinity solo los Affinity"""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for c in ('Images', 'Images5'): os.makedirs(c, exist_ok=True)
que = sys.argv[1] if len(sys.argv) > 1 else 'todo'; P = range(4)
def tanda(casos, **extra):
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', **extra)
    ps = [subprocess.Popen([sys.executable, *map(str, c)], env=env) for c in casos]
    if any([p.wait() for p in ps]): sys.exit('Fallo un calculo')
if que in ('todo', 'tanque'):
    tanda([['calcular.py', 'centro'], ['calcular.py', 'tubo']])
    tanda([['calcular.py', 'corrido', p] for p in P])
    tanda([['calcular.py', 'posicion', p] for p in P])
    tanda([['costado.py', p, 28] for p in P])
    tanda([['grilla.py', p, 4] for p in P])
    for L, b, q in ((10, 10, 0), (10, 10, 1), (10, 10, 2), (15, 12.5, 1), (20, 10, 1), (30, 10, 1)): tanda([['fino.py', L, b, q, p] for p in P])
    for g in ('graficar.py', 'graficar_v03.py'): tanda([[g]])
if que in ('todo', 'affinity'):
    tanda([['af_liso.py', 'pos', p] for p in (0, 1)])                                          # sin costuras
    for n, d, alto in (('h3', '-', 3), ('n50h3', 85.5, 3), ('h1', '-', 1)):                    # d: tapa-agua en cm, - = sin agua
        tanda([['anillos.py', 'sumar', n, d, alto, p, 4] for p in P], SIGMA='400'); tanda([['anillos.py', 'juntar', n]], SIGMA='400')
    tanda([['extra.py', 's', p] for p in P], SIGMA='400'); tanda([['extra.py', 'j']], SIGMA='400')
    for h in ('45', '60'):                                                                    # haces mas angostos
        tanda([['sens_af.py', 's', 'haz' + h, p] for p in P], SIGMA='400', HAZ=h); tanda([['sens_af.py', 'j', 'haz' + h]], SIGMA='400', HAZ=h)
    for n in 'd3 d2 e3 e2 p2 d3f d2f p2f l3 l2 r3 r2 d3n10 d3n20 d3n30 d3n50 d3n100 d2n10 d2n20 d2n30 d2n38 d2n50 d2n100'.split():   # corneta hacia adentro
        tanda([['dentro.py', 's', n, p, 4] for p in P], SIGMA='400'); tanda([['dentro.py', 'j', n]], SIGMA='400')
    tanda([['hueco.py', 'v'], ['hueco.py', 'm']], SIGMA='400'); tanda([['graficar_v05.py']], SIGMA='400')
