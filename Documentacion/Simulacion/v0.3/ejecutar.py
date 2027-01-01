"""Corre todos los barridos (4 procesos a la vez) y dibuja las graficas en Images3/."""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for c in ('Images', 'Images3'): os.makedirs(c, exist_ok=True)
env = dict(os.environ, OPENBLAS_NUM_THREADS='1')
def tanda(casos):
    ps = [subprocess.Popen([sys.executable, *map(str, c)], env=env) for c in casos]
    if any([p.wait() for p in ps]): sys.exit('Fallo un calculo')
P = range(4)
tanda([['calcular.py', 'centro'], ['calcular.py', 'tubo']])
tanda([['calcular.py', 'corrido', p] for p in P])
tanda([['calcular.py', 'posicion', p] for p in P])
tanda([['costado.py', p, 28] for p in P])
tanda([['grilla.py', p, 4] for p in P])
for L, b, q in ((10, 10, 0), (10, 10, 1), (10, 10, 2), (15, 12.5, 1), (20, 10, 1), (30, 10, 1)): tanda([['fino.py', L, b, q, p] for p in P])
for g in ('graficar.py', 'graficar_v03.py'): subprocess.run([sys.executable, g], check=True)
