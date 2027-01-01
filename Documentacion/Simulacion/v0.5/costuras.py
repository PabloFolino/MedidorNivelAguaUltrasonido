"""Tanque con costuras: anillos que sobresalen ALTO mm hacia adentro, sensor o corneta en el centro.

Calculo exacto (acople de modos) para el eje; fuera del centro se usa anillo_corrido(),
una estimacion que reparte el anillo en tramos y usa la dispersion medida en el caso exacto.
"""
from corneta import *
from corneta import _mod, _integral
DIAM_AF, ALTO_AF, LIBRE_AF = 97.0, 141.0, 30.0      # cm: diametro, alto, tapa-agua con el tanque lleno
COSTURAS = (36.0, 71.0, 106.0)                      # cm desde la tapa (SUPUESTO: cada 35 cm)
ALTO_COSTURA, ANCHO_COSTURA = 3.0, 10.0             # mm (SUPUESTO)
KM = 1.25 * K0

def _acople(Rg, Rc):
    a, na = _mod(Rc, KM); b, nb = _mod(Rg, KM)
    return 2 * np.pi * _integral(a, b, Rc) * na[:, None] * nb[None, :]

def carga(d, diam, anillos, alto, ancho, idx):
    """Reflexion modal vista desde la tapa, a la frecuencia idx. d: tapa-agua en cm (None = sin fondo)."""
    Rg, Rc = diam / 200, diam / 200 - alto / 1000; ki = k[idx]
    b, nb = _mod(Rg, KM); c, nc = _mod(Rc, KM); M = _CACHE.setdefault((Rg, Rc), _acople(Rg, Rc))
    rz = lambda q: (lambda v: np.where(v.imag > 0, -v, v))(np.sqrt(ki ** 2 - q ** 2 + 0j))
    kb, kc = rz(b), rz(c); Yb, Yc = kb / ki, kc / ki; w = ancho / 1000; Ec = np.exp(-1j * kc * w)
    zs = [z / 100 for z in sorted(anillos) if d is None or z / 100 + w < d / 100 - .002]
    pos = zs[-1] + w if zs else 0.0
    G = np.zeros((len(b), len(b)), complex) if d is None else np.diag(np.exp(-2j * kb * (d / 100 - pos)))
    I1, I2 = np.eye(len(b)), np.eye(len(c))
    for i in range(len(zs) - 1, -1, -1):
        Z = np.linalg.solve((I1 - G).T, ((I1 + G)).T).T / Yb[None, :]           # Z = (1+G)(1-G)^-1 / Y
        Zc = M @ Z @ M.T; ZY = Zc * Yc[None, :]; g = np.linalg.solve(ZY + I2, ZY - I2); g = Ec[:, None] * g * Ec[None, :]
        Ya = Yc[:, None] * np.linalg.solve((I2 + g).T, (I2 - g).T).T            # admitancia arriba del anillo
        Yl = M.T @ Ya @ M; G = np.linalg.solve(np.diag(Yb) + Yl, np.diag(Yb) - Yl)
        arriba = zs[i] - (zs[i - 1] + w if i else 0.0); E = np.exp(-1j * kb * arriba); G = E[:, None] * G * E[None, :]
    return b, nb, Yb, G
_CACHE = {}

def senal(d, diam=DIAM_AF, anillos=COSTURAS, alto=ALTO_COSTURA, ancho=ANCHO_COSTURA, corneta=None, salto=1):
    """Envolvente en el centro. d: distancia tapa-agua. corneta: resultado de cascada() o None (sensor al ras)."""
    H = np.zeros(len(f), complex)
    if corneta is None: b, nb = _mod(diam / 200, KM); u = b * A; W = nb * np.where(u > 1e-9, 2 * jv(1, u) / np.where(u > 1e-9, u, 1), 1)
    else:
        b, nb = _mod(diam / 200, KM); Mh = 2 * np.pi * _integral(corneta['a'], b, corneta['r']) * corneta['na'][:, None] * nb[None, :]; Id = np.eye(len(corneta['a']))
    for i in range(len(f)):
        _, _, Y, G = carga(d, diam, anillos, alto, ancho, i); I = np.eye(len(b))
        if corneta is None: a = np.linalg.solve(I - G, W / Y); H[i] = W @ (a + G @ a)
        else:
            Z = np.linalg.solve((I - G).T, (I + G).T).T / Y[None, :]; Zh = Mh @ Z @ Mh.T; ZY = Zh * corneta['Y'][i]; R = corneta['R'][i]
            H[i] = corneta['c0'][i] + corneta['g'][i] @ np.linalg.solve((R + Id) - ZY @ (R - Id), (ZY - Id) @ corneta['s'][i])
    pad = np.zeros(NT, complex); pad[:len(f)] = H * ESP
    return np.fft.ifft(pad) * np.exp(SIGMA * tau) * 10 ** (-ALFA * (2 * np.maximum(x, 0) / 100) / 20)
