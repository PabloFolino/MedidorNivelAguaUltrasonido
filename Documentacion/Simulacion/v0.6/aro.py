"""Tanque de 71 cm con el aro de la rosca (radio interior RA, baja h cm) alrededor del sensor, sin corneta.
Exacto para tapa plana y sensor vertical. Uso: aro.py h_cm RA_cm agua1,agua2,...(0 = sin agua)   (SIGMA=400)"""
import sys
from anillos import *
DT = 71.0; R0 = np.arange(*map(float, __import__('os').environ.get('POS', '0,22,1').split(',')))
def calcular(h, ra, aguas, pos=R0, diam=DT):
    Rg, Rc = diam / 200, ra / 100; H = np.zeros((len(aguas), len(pos), len(IDX)), complex); hh = h / 100
    for m in range(int(K0 * max(pos) / 100 + 15)):
        c, b, nb, M = acople_m(m, Rg, Rc); _, nc = modos_m(m, Rc); u = c * A; W = nc * np.where(u > 1e-9, 2 * jv(1, u) / np.where(u > 1e-9, u, 1), 1)
        V = jv(m, np.outer(pos / 100, c)) * W; I = np.eye(len(c))
        for q, i in enumerate(IDX):
            rz = lambda p: (lambda v: np.where(v.imag > 0, -v, v))(np.sqrt(k[i] ** 2 - p ** 2 + 0j)); kb, kc = rz(b), rz(c); Yb, Yc = kb / k[i], kc / k[i]; E = np.exp(-1j * kc * hh)
            for j, d in enumerate(aguas):
                g0 = 0 if not d else np.exp(-2j * kb * (d / 100 - hh)); z = (1 + g0) / (1 - g0) / Yb
                ZY = ((M * z) @ M.T) * Yc; g = np.linalg.solve(ZY + I, ZY - I); g = E[:, None] * g * E
                H[j, :, q] += np.einsum('pi,pi->p', V, np.linalg.solve(I - g, (V / Yc).T).T + np.linalg.solve(I - g, g @ (V / Yc).T).T)
    pad = np.zeros(H.shape[:-1] + (NT // 2,), complex); pad[..., :len(IDX)] = H * ESP[IDX]; ta = tau[:NT // 2]
    return db(np.abs(np.fft.ifft(pad, axis=-1)) * np.exp(SIGMA * ta) * 10 ** (-ALFA * 2 * np.maximum(x[:NT // 2], 0) / 100 / 20), REF)
if __name__ == '__main__':
    h, ra = map(float, sys.argv[1:3]); ag = [float(q) for q in sys.argv[3].split(',')]; v = calcular(h, ra, ag); np.savez(f'ar_{h:g}_{ra:g}{__import__("os").environ.get("SUF", "")}.npz', v=v, r=R0, d=ag)
    xx = x[:NT // 2]
    for j, r in enumerate(R0): print(f'h{h:g} ra{ra:g} r{r:.0f}', [(round(float(v[0, j][(xx > a) & (xx < b)].max()), 1)) for a, b in ((20, 25), (25, 28), (28, 50), (50, 80), (80, 135))])
