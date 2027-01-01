"""Igual que aro.py, con la corneta de 10 cm por encima de la tapa y la boca al ras. Uso: aro_corneta.py h_cm radio_cm posicion_cm tapa-agua_cm(0 = sin agua)   (SIGMA=400)"""
import sys
from anillos import *
from corneta import _integral
h, ra, r0, d = map(float, sys.argv[1:5]); Rg, Rc, hh = .355, ra / 100, h / 100; cc = cascada(boca=10., largo=10); n = len(cc['a']); Zt = np.zeros((len(IDX), n, n), complex)
for m in range(int(K0 * r0 / 100 + 45)):                      # la boca ocupa 5 cm de radio
    c, b, nb, M = acople_m(m, Rg, Rc); _, nc = modos_m(m, Rc); P = 2 * np.pi * _integral(cc['a'], c, cc['r']) * cc['na'][:, None] * (jv(m, c * r0 / 100) * nc); I = np.eye(len(c))
    for q, i in enumerate(IDX):
        rz = lambda p: (lambda v: np.where(v.imag > 0, -v, v))(np.sqrt(k[i] ** 2 - p ** 2 + 0j)); kb, kc = rz(b), rz(c); Yc = kc / k[i]; E = np.exp(-1j * kc * hh)
        e = np.exp(-2j * kb * (d / 100 - hh)) if d else 0; ZY = ((M * (k[i] / kb * (1 + e) / (1 - e))) @ M.T) * Yc; g = np.linalg.solve(ZY + I, ZY - I); g = E[:, None] * g * E; Zt[q] += P @ ((I + g) @ np.linalg.solve(I - g, (P / Yc).T))
H = np.zeros(len(IDX), complex); Id = np.eye(n)
for q, i in enumerate(IDX): ZY = Zt[q] * cc['Y'][i]; R = cc['R'][i]; H[q] = cc['c0'][i] + cc['g'][i] @ np.linalg.solve((R + Id) - ZY @ (R - Id), (ZY - Id) @ cc['s'][i])
pad = np.zeros(NT // 2, complex); pad[:len(IDX)] = H * ESP[IDX]; ta = tau[:NT // 2]; xx = x[:NT // 2]
v = db(np.abs(np.fft.ifft(pad)) * np.exp(SIGMA * ta) * 10 ** (-ALFA * 2 * np.maximum(xx, 0) / 100 / 20), REF)
np.savez(f'ac_{h:g}_{r0:g}_{d:g}.npz', v=v); j = np.where((xx > 25) & (v > UMBRAL))[0]; print('agua', d, 'primer cruce', round(float(xx[j[0]]), 1) if len(j) else None, h, ra, r0, HAZ, [(a, round(float(v[(xx > a) & (xx < b)].max()), 1)) for a, b in ((25, 38), (38, 60), (60, 90), (90, 140))], flush=True)
