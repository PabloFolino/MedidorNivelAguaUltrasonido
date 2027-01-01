"""Sensor en la garganta de una corneta curva montada sobre la tapa del tanque.

La corneta se corta en anillos finos y se acoplan los modos de cada anillo con el
siguiente; la boca se acopla a los modos del tanque, centrada o corrida del centro.
Las distancias al agua se miden desde la cara del sensor. Medidas en cm.
"""
from modelo_ecos import *

LARGO = 20.0         # cm, de la cara del sensor a la boca (dibujo)
GARGANTA = 2.5       # cm, diametro interior donde apoya la capsula
BOCA = 10.0          # cm, diametro de la boca: 4 veces la garganta (pedido: 3 o 4)
CURVA = 'exp'        # 'exp' = exponencial; un numero = potencia (2.7 copia el dibujo)

def perfil(z, boca=BOCA, curva=CURVA, garganta=GARGANTA, largo=LARGO):
    """Radio interior a z cm de la capsula."""
    u = np.asarray(z) / largo
    if curva == 'exp': return garganta / 2 * (boca / garganta) ** u
    return (garganta + (boca - garganta) * u ** curva) / 2

def _mod(R, km=1.6 * K0):
    z = np.r_[0, jnp_zeros(0, int(km * R / np.pi) + 3)]; z = z[z < km * R]
    return z / R, 1 / (np.sqrt(np.pi) * R * jv(0, z))
def _raiz(q):
    z = np.sqrt(k[:, None] ** 2 - q[None, :] ** 2 + 0j); return np.where(z.imag > 0, -z, z)
def _integral(a, b, r):
    """integral de J0(a x) J0(b x) x dx entre 0 y r, con J1(a r) = 0"""
    A1, B1 = a[:, None], b[None, :]; den = B1 ** 2 - A1 ** 2
    malo = np.abs(den) < 1e-4 * (A1 ** 2 + 1)
    I = r * B1 * jv(0, A1 * r) * jv(1, B1 * r) / np.where(malo, 1, den)
    return np.where(malo, r * r / 2 * jv(0, A1 * r) ** 2, I)

def cascada(boca=BOCA, curva=CURVA, paso=0.05, largo=LARGO, garganta=GARGANTA):
    """Corneta sola: a = s + R b en la boca, y presion en el sensor = c0 + g b."""
    n = int(round(largo / paso)); zc = (np.arange(n) + .5) * paso
    radios = perfil(zc, boca, curva, garganta, largo) / 100
    r1 = radios[0]; a, na = _mod(r1); Y = _raiz(a) / k[:, None]
    u = a * A; W = na * np.where(u > 1e-9, 2 * jv(1, u) / np.where(u > 1e-9, u, 1), 1)
    s = W / Y; R = np.tile(np.eye(len(a), dtype=complex), (len(k), 1, 1)); c0 = (W * W / Y).sum(1); g = np.tile(2 * W + 0j, (len(k), 1))
    for i, r2 in enumerate(radios):
        if i and r2 != r1:
            b, nb = _mod(r2); Y2 = _raiz(b) / k[:, None]
            M = 2 * np.pi * _integral(a, b, r1) * na[:, None] * nb[None, :]
            D_ = M.T[None] / Y2[:, :, None]; ZY = (M[None] @ D_) * Y[:, None, :]
            Id = np.eye(len(a)); Rm = R - Id
            K = (R + Id) - ZY @ Rm
            rhs = np.concatenate([((ZY - Id) @ s[:, :, None]), np.broadcast_to(2 * M, (len(k),) + M.shape)], axis=2)
            X = np.linalg.solve(K, rhs); q, T = X[:, :, 0], X[:, :, 1:]
            DY = D_ * Y[:, None, :]
            s = (DY @ (s[:, :, None] + Rm @ q[:, :, None]))[:, :, 0]
            c0 = c0 + (g * q).sum(1); g = (g[:, None, :] @ T)[:, 0]
            R = np.eye(len(b)) + DY @ (Rm @ T)
            a, na, r1, Y = b, nb, r2, Y2
        E = np.exp(-1j * _raiz(a) * paso / 100)
        s = E * s; g = g * E; R = E[:, :, None] * R * E[:, None, :]
    return dict(a=a, na=na, r=r1, Y=Y, s=s, R=R, c0=c0, g=g, largo=largo)

def _tanque(c, r0, diam):
    """Modos del tanque vistos por la boca, a r0 cm del centro."""
    Rt = diam / 200; km = (2.2 if r0 == 0 else 1.25) * K0; kt, M = [], []
    for m in range(0 if r0 == 0 else int(km * r0 / 100 + 20), -1, -1):
        z = jnp_zeros(m, int(km * Rt / np.pi) + 3); z = z[z < km * Rt]
        if m == 0: z = np.r_[0, z]
        if not len(z): continue
        jm = jv(m, z); nb = 1 / (np.sqrt(np.pi) * Rt * np.abs(jm) * np.sqrt(1 - (m / np.where(z > 0, z, 1)) ** 2))
        b = z / Rt; w = jv(m, b * r0 / 100) * np.sqrt(1 if m == 0 else 2) * nb
        ok = np.abs(w) > 1e-3 * np.abs(nb).max()
        if ok.any(): kt.append(b[ok]); M.append(2 * np.pi * _integral(c['a'], b[ok], c['r']) * c['na'][:, None] * w[None, ok])
    return np.concatenate(kt), np.concatenate(M, axis=1)

def ecos_corneta(c, distancias, r0=0.0, diam=DIAMETRO):
    """Senal total por distancia (de la cara del sensor al agua); None = sin agua."""
    kt, M = _tanque(c, r0, diam); Id = np.eye(len(c['a'])); H = np.zeros((len(distancias), len(f)), complex)
    for i, ki in enumerate(k):
        k2 = np.sqrt(ki ** 2 - kt ** 2 + 0j); k2 = np.where(k2.imag > 0, -k2, k2); y2 = ki / k2; Yi, R, s = c['Y'][i], c['R'][i], c['s'][i]
        for j, d in enumerate(distancias):
            if d is None: w = y2
            else: e = np.exp(-2j * k2 * (d - c['largo']) / 100); w = y2 * (1 + e) / (1 - e)
            Z = (M * w.real) @ M.T + 1j * ((M * w.imag) @ M.T); ZY = Z * Yi
            b = np.linalg.solve((R + Id) - ZY @ (R - Id), (ZY - Id) @ s)
            H[j, i] = c['c0'][i] + c['g'][i] @ b
    pad = np.zeros((len(distancias), NT), complex); pad[:, :len(f)] = H * ESP
    return np.fft.ifft(pad, axis=-1) * np.exp(SIGMA * tau) * 10 ** (-ALFA * (2 * np.maximum(x, 0) / 100) / 20)
