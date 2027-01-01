"""Corre los barridos (4 procesos a la vez) y dibuja las graficas en Images/."""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('Images', exist_ok=True)
env = dict(os.environ, OPENBLAS_NUM_THREADS='1')
for tanda in ([['centro'], ['tubo']], [['corrido', str(p)] for p in range(4)], [['posicion', str(p)] for p in range(4)]):
    ps = [subprocess.Popen([sys.executable, 'calcular.py', *a], env=env) for a in tanda]
    if any([p.wait() for p in ps]): sys.exit('Fallo un calculo')
subprocess.run([sys.executable, 'graficar.py'], check=True)
