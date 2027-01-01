"""Dibuja las 8 figuras del estudio a partir de los .npy de calcular.py"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.signal import find_peaks
from modelo_ecos import *
AZ, NA, VE, TI, T2, GR = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#dddddd'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': T2, 'text.color': TI,
    'xtick.color': T2, 'ytick.color': T2, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10,
    'axes.titlelocation': 'left', 'axes.grid': True, 'grid.color': '#eeeeee', 'axes.axisbelow': True, 'figure.dpi': 180, 'savefig.bbox': 'tight'})
D = np.arange(13, 133, 1.0); P = 4; R0 = 20.0; S = DIAMETRO / 2 - R0
cen = np.load('d_centro.npy'); cor = np.zeros_like(cen)
for p in range(P): cor[p::P] = np.load(f'd_corrido{p}.npy')
def guardar(n): plt.savefig(f'Images/ACU-001_{n}_v0.1.png'); plt.close()
def ciega(ax, txt=True):
    ax.axvspan(0, CIEGA, color='#e6e6e6', lw=0, zorder=0)
    if txt: ax.text(CIEGA / 2, .97, 'zona\nciega', transform=ax.get_xaxis_transform(), ha='center', va='top', fontsize=7, color=T2)
NIV = [10, 30, 50, 70, 80, 90]; dist = lambda n: ALTURA * (1 - n / 100)

# 1 recorridos
fig, axs = plt.subplots(1, 4, figsize=(10, 5.2)); d = 70
def tanque(ax, t, agua=d):
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-40, 40); ax.set_ylim(-146, 14); ax.set_title(t, fontsize=9, loc='center')
    ax.add_patch(Rectangle((-35, -140), 70, 140 - agua, color='#d9e8fa', lw=0)); ax.plot([-35, -35, 35, 35, -35], [0, -140, -140, 0, 0], color='#888888', lw=1.5)
    ax.text(0, -110, 'agua', ha='center', color=T2)
def camino(ax, px, py, c):
    ax.plot(px, py, color=c, lw=2)
    for i in range(len(px) - 1):
        mx, my = (px[i] + px[i+1]) / 2, (py[i] + py[i+1]) / 2
        ax.annotate('', (mx + (px[i+1]-px[i])*.05, my + (py[i+1]-py[i])*.05), (mx, my), arrowprops=dict(arrowstyle='-|>', color=c, lw=1.5))
tanque(axs[0], 'Eco principal\nbaja y vuelve derecho'); camino(axs[0], [-1, -1], [0, -d], AZ); camino(axs[0], [1, 1], [-d, 0], AZ)
tanque(axs[1], 'Rebote en pared y agua\nllega siempre después'); camino(axs[1], [0, 35, 0], [0, -d, 0], NA)
tanque(axs[2], 'Rebote de costado\nno toca el agua'); camino(axs[2], [0, 35], [-1, -1], NA); camino(axs[2], [35, 0], [-4, -4], NA)
tanque(axs[3], 'Repetición\nagua, tapa y agua')
for q, (a, b) in zip((-3, -1, 1, 3), ((0, -d), (-d, 0), (0, -d), (-d, 0))): camino(axs[3], [q, q], [a, b], VE)
for ax in axs: ax.add_patch(Rectangle((-2.5, 0), 5, 6, color=TI))
guardar('Recorridos')

# 2 y 3 ecogramas
def ecograma(datos, nombre, r0):
    fig, axs = plt.subplots(6, 1, figsize=(9, 11), sharex=True, sharey=True); fig.subplots_adjust(hspace=.32)
    for ax, n in zip(axs, NIV):
        d = dist(n); y = db(datos[np.argmin(abs(D - d))], REF); s = (x > 0) & (x < 200)
        ax.fill_between(x[s], -45, y[s], color='#e9eef5', lw=0); ax.plot(x[s], y[s], color='#7d8a99', lw=.9)
        ax.axhline(UMBRAL, color=TI, lw=.9, ls=(0, (4, 3))); ciega(ax, n == 10)
        L = [(k * d, AZ if k == 1 else VE) for k in (1, 2, 3)]
        s1 = [DIAMETRO / 2] if r0 == 0 else [DIAMETRO / 2 - r0, DIAMETRO / 2 + r0]
        L += [(np.hypot(d, q), NA) for q in s1] + ([(q, NA) for q in (35, 70) if abs(q - d) > 2] if r0 == 0 else [])
        L.sort(key=lambda t: t[1] == AZ)      # el principal, siempre arriba
        for q, c in L:
            if q < 200: ax.plot([q, q], [-45, float(np.interp(q, x, y))], color=c, lw=2)
        ax.set_ylim(-45, 45); ax.set_yticks([-40, -20, 0, 20, 40]); ax.set_xlim(0, 200)
        ax.set_title(f'Tanque al {n} %: agua a {d:.0f} cm del sensor')
    axs[-1].set_xlabel('Distancia que marcaría cada eco (cm)'); axs[2].set_ylabel('Intensidad (dB)')
    fig.legend(handles=[Line2D([], [], color=AZ, lw=2, label='Eco principal'), Line2D([], [], color=NA, lw=2, label='Rebote en la pared'),
        Line2D([], [], color=VE, lw=2, label='Repetición agua-tapa'), Line2D([], [], color='#7d8a99', lw=1, label='Señal total simulada'),
        Line2D([], [], color=TI, lw=.9, ls=(0, (4, 3)), label='Umbral estimado')], loc='upper center', ncol=5, frameon=False, bbox_to_anchor=(.5, .935), fontsize=8)
    guardar(nombre)
ecograma(cen, 'Ecos_Centro', 0); ecograma(cor, 'Ecos_Corrido', R0)

# 4 mapa
cm = LinearSegmentedColormap.from_list('a', ['#ffffff', '#cfe2f8', '#7fb2ee', '#257de0', '#0b2f5c'])
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True, layout='constrained'); s = (x > 0) & (x < 200)
niv = 100 * (1 - D / ALTURA)
for ax, dat, t in zip(axs, (cen, cor), ('Sensor en el centro', 'Sensor a 20 cm del centro')):
    im = ax.pcolormesh(x[s], niv, db(dat[:, s], REF), cmap=cm, vmin=UMBRAL, vmax=36, shading='nearest', rasterized=True); ax.grid(False)
    ax.plot(D, niv, color=TI, lw=1, ls=(0, (4, 3))); ax.plot([CIEGA] * 2, [niv.min(), niv.max()], color=T2, lw=1)
    ax.set_title(t); ax.set_xlabel('Distancia que marcaría cada eco (cm)'); ax.set_ylim(niv.min(), niv.max())
    ax.annotate('eco principal', (100, 100 * (1 - 100 / 140)), (22, 14), fontsize=8, arrowprops=dict(arrowstyle='-', color=TI, lw=.7), bbox=dict(fc='white', ec='none', pad=1.5))
axs[0].set_ylabel('Nivel del tanque (%)'); axs[0].annotate('rebotes de costado,\nfijos en 35 y 70 cm', (70, 13), (100, 9), fontsize=8, arrowprops=dict(arrowstyle='-', color=TI, lw=.7), bbox=dict(fc='white', ec='none', pad=1.5))
fig.colorbar(im, ax=axs, label='Intensidad (dB)', pad=.02); guardar('Mapa')

# 5 intensidad por nivel
def pico(dat, a, b): return np.array([db(y[(x > p) & (x < q)].max(), REF) for y, p, q in zip(dat, a, b)])
L1 = np.hypot(D, DIAMETRO / 2); fig, ax = plt.subplots(figsize=(8.5, 4.4))
par = pico(cen, L1 - 1, L1 + 4); n = 100 * (1 - D / ALTURA)
par_g = np.where(D < CIEGA, np.nan, par)       # mas cerca se mezcla con las repeticiones
for y, c, t, dy in ((db(directo(D), REF), AZ, 'Eco principal', -5), (par_g, NA, 'Pared y agua, sensor centrado', 3), (db(directo(2 * D), REF), VE, 'Repetición (2 veces el agua)', -5)):
    ax.plot(n, y, color=c, lw=2, label=t)
ax.axhline(UMBRAL, color=TI, lw=.9, ls=(0, (4, 3))); ax.text(10, UMBRAL + 1, 'umbral estimado', fontsize=8, color=T2)
ax.axvspan(100 * (1 - CIEGA / ALTURA), 91, color='#e6e6e6', lw=0); ax.text(88.3, 41, 'zona ciega', ha='center', fontsize=8, color=T2)
ax.set_xlim(6, 91); ax.set_ylim(-28, 45); ax.set_xlabel('Nivel del tanque (%)'); ax.set_ylabel('Intensidad (dB)'); ax.legend(frameon=False, loc='upper left'); guardar('Intensidad')

# 6 posicion
r = np.arange(0, 28.1, 1.0); lat = np.zeros((len(r), NT))
for p in range(P): lat[p::P] = np.load(f'd_pos{p}.npy')[:, 0]
v = lat[:, (x > MINIMO) & (x < 126)].max(1); v = db(v, REF)
fig, ax = plt.subplots(figsize=(8.5, 3.8)); ax.plot(r, v, color=NA, lw=2, marker='o', ms=5)
ax.axhline(UMBRAL, color=TI, lw=.9, ls=(0, (4, 3))); ax.text(.2, UMBRAL - 2.2, 'umbral estimado', fontsize=8, color=T2)
ax.set_xlabel('Distancia del sensor al centro de la tapa (cm)'); ax.set_ylabel('Mayor rebote de costado (dB)'); ax.set_ylim(-36, 0); guardar('Posicion')
print('posicion', dict(zip(r.astype(int), np.round(v, 1))))

# 7 lectura
def lectura(y):
    q = db(y, REF); i, _ = find_peaks(q, height=UMBRAL, prominence=3); i = i[x[i] > CIEGA]
    return x[i[0]] if len(i) else np.nan
lc, lo = [np.array([lectura(y) for y in z]) for z in (cen, cor)]
def niv_leido(l): return np.where(l < MINIMO, np.nan, 100 * (1 - l / ALTURA))
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
for ax, l, t in zip(axs, (lc, lo), ('Sensor en el centro', 'Sensor a 20 cm del centro')):
    ax.axvspan(100 * (1 - MINIMO / ALTURA), 91, color='#e6e6e6', lw=0); ax.plot([0, 91], [0, 91], color=T2, lw=1, ls=(0, (4, 3)), label='Lectura correcta')
    ax.plot(niv, niv_leido(l), 'o', color=AZ, ms=3.5, label='Lectura simulada'); ax.set_title(t); ax.set_xlabel('Nivel real (%)'); ax.set_xlim(5, 91); ax.set_ylim(0, 100)
    ax.text(86.6, 4, 'más de\n82 %', ha='center', fontsize=8, color=T2)
axs[0].set_ylabel('Nivel que mostraría la página (%)'); axs[0].legend(frameon=False, loc='lower center'); guardar('Lectura')
for n_, l in (('centro', lc), ('corrido', lo)): print(n_, [(int(a), round(float(b), 1)) for a, b in zip(D, l) if a < 40 or a % 7 == 0])

# 8 tubo
tb = np.load('d_tubo.npy'); fig, ax = plt.subplots(figsize=(8.5, 3.8)); s = (x > 0) & (x < 150)
r20 = np.abs(lat[20]); ax.plot(x[s], db(tb[0][s], REF), color=NA, lw=1.6, label='Con caño liso de 110 mm y 21 cm de largo'); ax.plot(x[s], db(r20[s], REF), color=AZ, lw=1.6, label='Sin caño, a 20 cm del centro')
ax.axhline(UMBRAL, color=TI, lw=.9, ls=(0, (4, 3))); ax.text(149, UMBRAL + 1.5, 'umbral estimado', fontsize=8, color=T2, ha='right'); ciega(ax)
ax.set_ylim(-50, 45); ax.set_xlim(0, 150); ax.set_xlabel('Distancia que marcaría cada eco (cm)'); ax.set_ylabel('Intensidad (dB)'); ax.legend(frameon=False, loc='upper right'); guardar('Cano')
# tabla
for N in NIV:
    d = dist(N); j = np.argmin(abs(D - d)); print(N, d, 'ppal %.1f pared_cen %.1f@%.1f rep %.1f@%.0f | lect c %.1f o %.1f' % (db(directo(d), REF), par[j], L1[j], db(directo(2*d), REF), 2*d, lc[j], lo[j]))
