"""Dibuja las figuras del estudio con corneta a partir de los k_*.npz"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, glob
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.signal import find_peaks
from corneta import *
AZ, NA, VE, TI, T2 = '#257de0', '#f47230', '#00b894', '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': T2, 'text.color': TI, 'xtick.color': T2, 'ytick.color': T2,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10, 'axes.titlelocation': 'left', 'axes.grid': True, 'grid.color': '#eeeeee',
    'axes.axisbelow': True, 'figure.dpi': 180, 'savefig.bbox': 'tight'})
def guardar(n): plt.savefig(f'Images2/ACU-001_{n}_v0.2.png'); plt.close()
def leer(L, b, r0):
    z = [np.load(q) for q in glob.glob(f'k_{L}_{b}_{r0}_?.npz')]
    a = np.concatenate([q['agua'] for q in z]); y = np.concatenate([q['y'] for q in z]); o = np.argsort(a)
    a, y = a[o], y[o]; n = np.isnan(a); return a[~n], y[~n], y[n][0]
UM = dict(color=TI, lw=.9, ls=(0, (4, 3))); s200 = (x > 0) & (x < 200)
c20, c15, c0 = leer(20, 10, 0), leer(15, 10, 0), None

# 1 montaje
fig, axs = plt.subplots(1, 2, figsize=(9, 5.4), gridspec_kw=dict(width_ratios=[1.25, 1])); z = np.linspace(0, 20, 100); r = perfil(z)
ax = axs[0]; ax.set_aspect('equal'); ax.grid(False); ax.axis('off'); ax.set_title('Corneta simulada (medidas interiores)', loc='center')
ax.plot(r, -z, color=NA, lw=2.5); ax.plot(-r, -z, color=NA, lw=2.5); ax.add_patch(Rectangle((-1.1, 0), 2.2, 2, color=TI)); ax.text(1.6, 1, 'JSN-SR04T', va='center')
for q in (0, 5, 10, 15, 20):
    R_ = float(perfil(q)); ax.plot([-R_, R_], [-q, -q], color='#bbbbbb', lw=.8); ax.text(6, -q, f'a {q} cm: Ø {2*R_*10:.0f} mm', va='center', fontsize=8.5)
ax.annotate('', (-6.2, 0), (-6.2, -20), arrowprops=dict(arrowstyle='<->', color=T2)); ax.text(-6.6, -10, '20 cm', rotation=90, ha='right', va='center'); ax.set_xlim(-8, 13); ax.set_ylim(-21, 3)
ax = axs[1]; ax.set_aspect('equal'); ax.grid(False); ax.axis('off'); ax.set_title('Montaje supuesto', loc='center')
ax.add_patch(Rectangle((-35, 0), 70, 126, color='#d9e8fa', lw=0)); ax.plot([-5, -35, -35, 35, 35, 5], [140, 140, 0, 0, 140, 140], color='#888888', lw=1.5)
ax.plot(r, 160 - z, color=NA, lw=2); ax.plot(-r, 160 - z, color=NA, lw=2); ax.add_patch(Rectangle((-2, 160), 4, 5, color=TI))
ax.annotate('', (0, 126), (0, 160), arrowprops=dict(arrowstyle='<->', color=AZ, lw=1.5)); ax.text(9, 151, '34 cm al 90 %', color=TI); ax.text(0, 60, 'agua al 90 %\n126 cm', ha='center', color=T2); ax.set_xlim(-38, 48); ax.set_ylim(-3, 170)
guardar('Corneta')

# 2 ecogramas
fig, axs = plt.subplots(6, 1, figsize=(9, 11), sharex=True, sharey=True); fig.subplots_adjust(hspace=.32); a, y, _ = c20
for ax, n in zip(axs, (10, 30, 50, 70, 80, 90)):
    h = 1.4 * n; q = db(y[np.argmin(abs(a - h))], REF); d = 160 - h
    ax.axvspan(0, CIEGA, color='#e6e6e6', lw=0, zorder=0); ax.axvspan(CIEGA, MINIMO, color='#f3f3f3', lw=0, zorder=0)
    ax.fill_between(x[s200], -45, q[s200], color='#e9eef5', lw=0); ax.plot(x[s200], q[s200], color='#7d8a99', lw=.9); ax.axhline(UMBRAL, **UM)
    for v, co in ((20.6, NA), (20 + np.hypot(140 - h, 35), NA), (2 * d - 20, VE), (2 * d, VE), (d, AZ)):
        if v < 200:
            w = (x > v - 1.5) & (x < v + 2.5); ax.plot([v, v], [-45, q[w].max()], color=co, lw=2)
    ax.set_ylim(-45, 60); ax.set_yticks([-40, -20, 0, 20, 40, 60]); ax.set_xlim(0, 200); ax.set_title(f'Tanque al {n} %: agua a {d:.0f} cm del sensor')
axs[0].text(10, 56, 'zona\nciega', ha='center', va='top', fontsize=7, color=T2); axs[-1].set_xlabel('Distancia que marcaría cada eco (cm)'); axs[2].set_ylabel('Intensidad (dB)')
fig.legend(handles=[Line2D([], [], color=AZ, lw=2, label='Eco principal'), Line2D([], [], color=NA, lw=2, label='Boca de la corneta y pared'), Line2D([], [], color=VE, lw=2, label='Repetición'),
    Line2D([], [], color='#7d8a99', lw=1, label='Señal total simulada'), Line2D([], [], label='Umbral estimado', **UM)], loc='upper center', ncol=5, frameon=False, bbox_to_anchor=(.5, .935), fontsize=8); guardar('Ecos_Corneta')

# 3 mapa
D = np.arange(13, 133, 1.0); cen = np.load('d_centro.npy'); cm = LinearSegmentedColormap.from_list('a', ['#ffffff', '#cfe2f8', '#7fb2ee', '#257de0', '#0b2f5c'])
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True, layout='constrained')
for ax, dat, n, d, t in zip(axs, (cen, y), (100 * (1 - D / 140), a / 1.4), (D, 160 - a), ('Sin corneta, sensor en el centro', 'Con corneta de 20 cm en el centro')):
    im = ax.pcolormesh(x[s200], n, db(dat[:, s200], REF), cmap=cm, vmin=UMBRAL, vmax=45, shading='nearest', rasterized=True); ax.grid(False)
    ax.plot(d, n, **UM); ax.set_title(t); ax.set_xlabel('Distancia que marcaría cada eco (cm)'); ax.set_ylim(6, 91)
axs[0].set_ylabel('Nivel del tanque (%)'); fig.colorbar(im, ax=axs, label='Intensidad (dB)', pad=.02); guardar('Mapa')

# 4 ganancia
def ppal(a, y, L): return np.array([db(v[(x > 140 + L - h - 2) & (x < 140 + L - h + 3)].max(), REF) for h, v in zip(a, y)])
fig, ax = plt.subplots(figsize=(8.5, 4)); g = ppal(a, y, 20); n = a / 1.4
ax.plot(n, g, color=AZ, lw=2, label='Con corneta'); m = n < 82; ax.plot(n[m], db(directo(140 - a[m]), REF), color=NA, lw=2, label='Sin corneta (hasta 82 %)')
ax.axhline(UMBRAL, **UM); ax.text(7, UMBRAL + 1.5, 'umbral estimado', fontsize=8, color=T2); ax.set_ylim(-28, 58); ax.set_xlabel('Nivel del tanque (%)'); ax.set_ylabel('Intensidad del eco principal (dB)'); ax.legend(frameon=False, loc='upper left', ncol=2); guardar('Ganancia')

# 5 boca
fig, ax = plt.subplots(figsize=(8.5, 3.8)); q = (x > 5) & (x < 60)
for v, co, t in ((c20[2], NA, 'Corneta de 20 cm'), (c15[2], AZ, 'Corneta de 15 cm')): ax.plot(x[q], db(v[q], REF), color=co, lw=2, label=t)
ax.axvspan(0, 20, color='#e6e6e6', lw=0); ax.axvspan(20, 25, color='#f3f3f3', lw=0); ax.text(12.5, 37, 'zona ciega', ha='center', fontsize=8, color=T2); ax.text(22.5, 37, '20 a 25 cm\n(dudoso)', ha='center', va='center', fontsize=8, color=T2)
ax.axhline(UMBRAL, **UM); ax.text(40, UMBRAL + 1.5, 'umbral estimado', ha='center', fontsize=8, color=T2); ax.set_xlim(5, 60); ax.set_ylim(-45, 42); ax.set_xlabel('Distancia que marcaría cada eco (cm)'); ax.set_ylabel('Intensidad (dB)'); ax.legend(frameon=False); guardar('Boca')

# 6 lectura
def lectura(v, ciega):
    q = db(v, REF); i, _ = find_peaks(q, height=UMBRAL, prominence=3); i = i[x[i] > ciega]; return x[i[0]] if len(i) else np.nan
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True); res = {}
for L, b, r0 in ((20, 10, 0), (15, 10, 0), (20, 10, 10), (15, 10, 10), (20, 7.5, 10)):
    A_, Y_, _ = leer(L, b, r0)
    for cg in (20, 23, 25): res[L, b, r0, cg] = (A_, np.array([lectura(v, cg) for v in Y_]))
def lin(ax, clave, co, mk, t):
    A_, l = res[clave]; l = np.where(l < MINIMO, np.nan, l); ax.plot(A_ / 1.4, 100 * (1 - (l - clave[0]) / 140), mk, color=co, ms=4, label=t)
for ax, r0, t in ((axs[0], 0, 'Corneta en el centro de la tapa'), (axs[1], 10, 'Corneta a 10 cm del centro')):
    ax.plot([5, 95], [5, 95], color=T2, lw=1, ls=(0, (4, 3)), label='Lectura correcta'); lin(ax, (20, 10, r0, 25), NA, 's', 'Corneta de 20 cm, zona ciega de 25'); lin(ax, (15, 10, r0, 20), AZ, 'o', 'Corneta de 15 cm, zona ciega de 20')
    ax.set_title(t); ax.set_xlabel('Nivel real (%)'); ax.set_ylim(0, 100); ax.set_xlim(5, 96)
axs[0].set_ylabel('Nivel que mostraría la página (%)'); axs[1].legend(frameon=False, loc='lower right', fontsize=8); guardar('Lectura')
for q, (A_, l) in res.items():
    e = l - (140 + q[0] - A_); ok = A_ <= 126; print(q, 'error medio %.1f max %.1f | nivel>90:' % (np.nanmean(e[ok]), np.nanmax(abs(e[ok]))), np.round(e[~ok], 1), 'mal:', [(int(u), round(float(v), 1)) for u, v, w in zip(A_, l, e) if abs(w) > 3][:8])
pr = ppal(a, y, 20)
for N in (10, 30, 50, 70, 80, 90):
    i = np.argmin(abs(a - 1.4 * N)); print(N, 160 - a[i], 'ppal %.1f' % pr[i], 'sin %.1f' % db(directo(140 - a[i]), REF), 'rebote max antes %.1f' % db(y[i][(x > 25) & (x < 160 - a[i] - 5)].max(), REF) if N < 90 else '', 'lect', res[20, 10, 0, 25][1][i])
