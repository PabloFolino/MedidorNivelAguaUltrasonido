"""Tanque con costuras, exacto en cualquier posicion de la tapa: suma los ordenes azimutales m.
Uso: anillos.py sumar nombre d(o -) alto_mm parte partes   y luego   anillos.py juntar nombre
Usa la mitad de las frecuencias (ventana de 20 ms); correr con SIGMA=400."""
import sys
from costuras import *
from corneta import _mod, _integral
from scipy.special import jvp
POS = (0.0, 10.0, 20.0, 27.0, 33.0, 40.0)                # cm del centro
TROMPAS = {'10x10': (10, 10.0), '15x15': (15, 15.0)}     # largo, boca
IDX = np.arange(0, len(f), 2)

def modos_m(m, R):
    z = jnp_zeros(m, int(KM * R / np.pi) + 3)
    if m == 0: z = np.r_[0, z]
    z = z[z < KM * R]; j = jv(m, z)
    n2 = np.pi * (2 if m == 0 else 1) * R * R / 2 * (1 - (m / np.where(z > 0, z, 1)) ** 2) * j ** 2
    return z / R, 1 / np.sqrt(n2)
def acople_m(m, Rg, Rc):
    a, na = modos_m(m, Rc); b, nb = modos_m(m, Rg); A1, B1 = a[:, None], b[None, :]; den = A1 ** 2 - B1 ** 2; malo = np.abs(den) < 1e-4 * (A1 ** 2 + 1)
    I = Rc * B1 * jv(m, A1 * Rc) * jvp(m, B1 * Rc) / np.where(malo, 1, den)
    I = np.where(malo, Rc * Rc / 2 * (1 - (m / np.where(A1 > 0, A1 * Rc, 1)) ** 2) * jv(m, A1 * Rc) ** 2, I)
    return a, b, nb, np.pi * (2 if m == 0 else 1) * I * na[:, None] * nb[None, :]

def sumar(nombre, d, alto, parte, partes, diam=DIAM_AF, anillos=COSTURAS, ancho=ANCHO_COSTURA):
    Rg, Rc, w = diam / 200, diam / 200 - alto / 1000, ancho / 1000
    ks = {n: (lambda r: _mod(r))(float(perfil(L - .025, b, 'exp', 2.5, L)) / 100) + (float(perfil(L - .025, b, 'exp', 2.5, L)) / 100,) for n, (L, b) in TROMPAS.items()}
    zs = [z / 100 for z in anillos if d is None or z / 100 + w < d / 100 - .002]; pos = zs[-1] + w if zs else 0.0
    Hb = np.zeros((len(POS), len(IDX)), complex); Hz = {n: np.zeros((len(POS), len(IDX), len(v[0]), len(v[0])), complex) for n, v in ks.items()}
    for m in [q for q in range(int(K0 * max(POS) / 100 + 15)) if q % partes == parte]:
        if m > KM * Rc - 3: break
        c, b, nb, M = acople_m(m, Rg, Rc); ub = b * A; W0 = np.where(ub > 1e-9, 2 * jv(1, ub) / np.where(ub > 1e-9, ub, 1), 1)
        col, donde = [], []
        for j, r0 in enumerate(POS):
            if m > K0 * r0 / 100 + 15: continue
            v = jv(m, b * r0 / 100) * nb; col.append((v * W0)[:, None]); donde.append((j, None))
            for n, (ah, nh, rh) in ks.items(): col.append((2 * np.pi * _integral(ah, b, rh) * nh[:, None] * v[None, :]).T); donde.append((j, n))
        I1, I2 = np.eye(len(b)), np.eye(len(c)); X = np.concatenate(col, axis=1)
        for q, i in enumerate(IDX):
            rz = lambda p: (lambda v: np.where(v.imag > 0, -v, v))(np.sqrt(k[i] ** 2 - p ** 2 + 0j)); kb, kc = rz(b), rz(c); Yb, Yc = kb / k[i], kc / k[i]; Ec = np.exp(-1j * kc * w)
            g0 = np.zeros(len(b), complex) if d is None else np.exp(-2j * kb * (d / 100 - pos)); Z = np.diag((1 + g0) / (1 - g0) / Yb)
            for s in range(len(zs) - 1, -1, -1):
                ZY = (M @ Z @ M.T) * Yc[None, :]; g = np.linalg.solve(ZY + I2, ZY - I2); g = Ec[:, None] * g * Ec[None, :]
                Ya = Yc[:, None] * np.linalg.solve((I2 + g).T, (I2 - g).T).T; Yl = M.T @ Ya @ M; G = np.linalg.solve(np.diag(Yb) + Yl, np.diag(Yb) - Yl)
                E = np.exp(-1j * kb * (zs[s] - (zs[s - 1] + w if s else 0.0))); G = E[:, None] * G * E[None, :]
                Z = np.linalg.solve((I1 - G).T, (I1 + G).T).T / Yb[None, :]
            ZX = Z @ X; o = 0
            for (j, n), cc in zip(donde, col):
                t = cc.shape[1]; bl = cc.T @ ZX[:, o:o + t]; o += t
                if n is None: Hb[j, q] += bl[0, 0]
                else: Hz[n][j, q] += bl
    np.savez(f'an_{nombre}_{parte}.npz', Hb=Hb, **{'z' + n: v for n, v in Hz.items()})

def juntar(nombre):
    import glob
    P = [np.load(p) for p in sorted(glob.glob(f'an_{nombre}_[0-9]*.npz'))]; Hb = sum(p['Hb'] for p in P); out = {}
    def tiempo(H):
        pad = np.zeros(H.shape[:-1] + (NT // 2,), complex); pad[..., :len(IDX)] = H * ESP[IDX]; ta = tau[:NT // 2]
        return np.abs(np.fft.ifft(pad, axis=-1)) * np.exp(SIGMA * ta) * 10 ** (-ALFA * (2 * np.maximum(x[:NT // 2], 0) / 100) / 20)
    out['sin'] = tiempo(Hb)
    for n, (L, b) in TROMPAS.items():
        cc = cascada(boca=b, largo=L); Zt = sum(p['z' + n] for p in P); H = np.zeros((len(POS), len(IDX)), complex); Id = np.eye(len(cc['a']))
        for j in range(len(POS)):
            for q, i in enumerate(IDX):
                ZY = Zt[j, q] * cc['Y'][i]; R = cc['R'][i]; H[j, q] = cc['c0'][i] + cc['g'][i] @ np.linalg.solve((R + Id) - ZY @ (R - Id), (ZY - Id) @ cc['s'][i])
        out[n] = tiempo(H)
    np.savez(f'AN_{nombre}.npz', **{n: v.astype('f4') for n, v in out.items()})
if __name__ == '__main__':
    if sys.argv[1] == 'sumar': sumar(sys.argv[2], None if sys.argv[3] == '-' else float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
    else: juntar(sys.argv[2])
