"""Modelo acustico de un tanque cilindrico cerrado con un sensor JSN-SR04T en la tapa.

Resuelve la ecuacion de ondas por suma de modos del cilindro (paredes, tapa y agua
rigidas), con el sensor como piston circular que emite y recibe. Cada termino m es
el sonido que toco m veces el agua. Los rebotes en la pared salen solos del calculo.
Medidas en cm en la entrada; SI adentro.
"""
import os
import numpy as np
from scipy.special import jv, jnp_zeros

# ---- parametros que se pueden cambiar ----
DIAMETRO = 70.0      # cm, interior
ALTURA = 140.0       # cm, del fondo a la cara del sensor (sensor al ras de la tapa)
TEMP = 22.0          # C (el programa del ESP usa 58 us/cm, que equivale a 22 C)
HUMEDAD = 95.0       # %
HAZ = float(os.environ.get("HAZ", 75))           # grados, angulo total a -6 dB (dato del fabricante: 75)
CICLOS = 8           # pulsos de 40 kHz por disparo
BANDA = 4000.0       # Hz, ancho de banda supuesto de la capsula
CIEGA = 20.0         # cm, zona ciega del modulo (dato del fabricante)
MINIMO = 25.0        # cm, distancia minima que acepta el programa del ESP
ALCANCE = 600.0      # cm, alcance maximo publicado: fija el umbral estimado

F0 = 40000.0
C = 331.3 * np.sqrt(1 + TEMP / 273.15)
K0 = 2 * np.pi * F0 / C
A = 2.2 / np.sin(np.radians(HAZ / 2)) / K0      # radio del piston equivalente, m

def absorcion(f=F0, t=TEMP, h=HUMEDAD):
    """dB por metro, ISO 9613-1, a 1 atm."""
    T = t + 273.15; T0 = 293.15
    hm = h * 10 ** (-6.8346 * (273.16 / T) ** 1.261 + 4.6151)
    fo = 24 + 4.04e4 * hm * (0.02 + hm) / (0.391 + hm)
    fn = (T / T0) ** -.5 * (9 + 280 * hm * np.exp(-4.17 * ((T / T0) ** (-1 / 3) - 1)))
    return 8.686 * f * f * (1.84e-11 * (T / T0) ** .5 + (T / T0) ** -2.5 * (
        0.01275 * np.exp(-2239.1 / T) / (fo + f * f / fo)
        + 0.1068 * np.exp(-3352 / T) / (fn + f * f / fn)))
ALFA = absorcion()

T_TOTAL = 0.040
SIGMA = float(os.environ.get("SIGMA", 200))        # amortiguamiento numerico; se compensa al volver al tiempo
f = np.arange(26000, 54000, 1 / T_TOTAL)
w = 2 * np.pi * f - 1j * SIGMA
k = w / C
NT = 16384
tau = np.arange(NT) * T_TOTAL / NT
ATRASO = 3.8         # cm, del comienzo al pico de un pulso; se descuenta del eje
x = tau * C / 2 * 100 - ATRASO                 # distancia aparente del pico, cm

def _espectro():
    tp = CICLOS / F0
    def sinc(u): return np.sinc(u * tp)
    s = sinc(f - F0) * np.exp(-1j * np.pi * (f - F0) * tp)
    r = 1 / (1 + 1j * (f - F0) / (BANDA / 2))   # resonancia, al emitir y al recibir
    return s * r * r
ESP = _espectro()

def _modos(R, r0, kmax):
    kts, pesos = [], []
    mmax = 0 if r0 == 0 else int(K0 * 1.35 * r0 + 25)
    for m in range(mmax + 1):
        z = jnp_zeros(m, int(kmax * R / np.pi) + 3)
        z = z[z < kmax * R]
        if m == 0: z = np.r_[0, z]
        if not len(z): break
        jm = jv(m, z)
        norma = jm ** 2 * (1 - (m / np.where(z > 0, z, 1)) ** 2)
        kt = z / R; u = kt * A
        W = np.where(u > 1e-9, 2 * jv(1, u) / np.where(u > 1e-9, u, 1), 1)
        kts.append(kt); pesos.append((1 if m == 0 else 2) * jv(m, kt * r0) ** 2 / norma * W ** 2)
    return np.concatenate(kts), np.concatenate(pesos)

def ecos(distancias, r0=0.0, diam=DIAMETRO, toques=4):
    """Envolvente de cada termino. Devuelve [distancia, m, tiempo]."""
    R = diam / 200
    kt, p = _modos(R, r0 / 100, 1.35 * K0)
    out = np.zeros((len(distancias), toques + 1, NT))
    H = np.zeros((len(distancias), toques + 1, len(f)), complex)
    for i, ki in enumerate(k):
        kz = np.sqrt(ki ** 2 - kt ** 2 + 0j); kz = np.where(kz.imag > 0, -kz, kz)
        b = p * ki / kz / (np.pi * R * R)
        H[:, 0, i] = b.sum()
        for j, d in enumerate(distancias):
            e = np.exp(-2j * kz * d / 100); q = b.copy()
            for m in range(1, toques + 1):
                q = q * e; H[j, m, i] = 2 * q.sum()
    pad = np.zeros(H.shape[:2] + (NT,), complex); pad[..., :len(f)] = H * ESP
    y = np.fft.ifft(pad, axis=-1) * np.exp(SIGMA * tau)
    return y * 10 ** (-ALFA * (2 * np.maximum(x, 0) / 100) / 20)

def db(y, ref): return 20 * np.log10(np.abs(y) / ref + 1e-9)

def pared(d, m, n, diam=DIAMETRO):
    """Distancia aparente del camino con m toques de agua y n de pared (centrado)."""
    return np.sqrt((2 * m * np.asarray(d, float)) ** 2 + (n * diam) ** 2) / 2

def _calibrar():
    """Nivel del eco directo a 1 cm, sacado de un tanque tan ancho que la pared no llega."""
    y = ecos([25.0], 0, diam=400, toques=1)[0, 1]
    s = (x > 20) & (x < 30)
    return np.abs(y[s]).max() * 25 * 10 ** (ALFA * 0.5 / 20)
AMP1 = _calibrar()

def directo(d):
    """Amplitud del eco que solo toca el agua (o de su repeticion, con d = 2, 3... veces)."""
    d = np.asarray(d, float)
    return AMP1 / d * 10 ** (-ALFA * 2 * d / 100 / 20)
REF = float(directo(126.0))        # 0 dB: eco del agua con el tanque al 10 %
UMBRAL = float(db(directo(ALCANCE), REF))   # lo mas debil que el modulo ve, si llega a 600 cm

def con_tubo(distancias, d_tubo, l_tubo, diam=DIAMETRO):
    """Sensor arriba de un tubo centrado. distancias: de la cara del sensor al agua.
    Acople de modos en la boca del tubo. Devuelve la senal total [distancia, tiempo]."""
    r1, r2 = d_tubo / 200, diam / 200
    def mod(R, km):
        z = jnp_zeros(0, int(km * R / np.pi) + 4)
        z = np.r_[0, z]; z = z[z < km * R]
        return z / R, 1 / (np.sqrt(np.pi) * R * jv(0, z))
    a, na = mod(r1, 2 * K0); b, nb = mod(r2, 3 * K0)
    A1, B1 = a[:, None], b[None, :]
    den = B1 ** 2 - A1 ** 2; den = np.where(np.abs(den) < 1e-6, np.nan, den)
    I = r1 * B1 * jv(0, A1 * r1) * jv(1, B1 * r1) / den
    I = np.where(np.isnan(I), r1 ** 2 / 2 * jv(0, A1 * r1) ** 2, I)
    M = 2 * np.pi * I * na[:, None] * nb[None, :]
    u = a * A; W = na * np.where(u > 1e-9, 2 * jv(1, u) / np.where(u > 1e-9, u, 1), 1)
    H = np.zeros((len(distancias), len(f)), complex); Id = np.eye(len(a)); L = l_tubo / 100
    for i, ki in enumerate(k):
        def raiz(q):
            z = np.sqrt(ki ** 2 - q ** 2 + 0j); return np.where(z.imag > 0, -z, z)
        k1, k2 = raiz(a), raiz(b); E = np.exp(-1j * k1 * L); Y = k1 / ki
        for j, d in enumerate(distancias):
            if d is None: g = 1.0                      # sin agua: solo tubo y paredes
            else:
                e = np.exp(-2j * k2 * (d - l_tubo) / 100); g = (1 + e) / (1 - e)
            Z = (M * (ki / k2 * g)) @ M.T
            S = np.linalg.solve(Z * Y + Id, Z * Y - Id)
            am = np.linalg.solve(Id - E[:, None] * S * E, W / Y)
            H[j, i] = W @ (am + E * (S @ (E * am)))
    pad = np.zeros((len(distancias), NT), complex); pad[:, :len(f)] = H * ESP
    return np.fft.ifft(pad, axis=-1) * np.exp(SIGMA * tau) * 10 ** (-ALFA * (2 * np.maximum(x, 0) / 100) / 20)
