"""Corre el estudio con corneta y dibuja sus graficas en Images2/. Ejecutar antes ejecutar.py"""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('Images2', exist_ok=True)
env = dict(os.environ, OPENBLAS_NUM_THREADS='1')
for caso in ('20 10 0', '15 10 0', '20 10 10', '15 10 10', '20 7.5 10'):
    ps = [subprocess.Popen([sys.executable, 'calcular_corneta.py', *caso.split(), str(p)], env=env) for p in range(4)]
    if any([p.wait() for p in ps]): sys.exit('Fallo un calculo')
subprocess.run([sys.executable, 'graficar_corneta.py'], check=True)
