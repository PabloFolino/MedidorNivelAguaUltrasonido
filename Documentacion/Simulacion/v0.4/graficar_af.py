"""Figuras del tanque Affinity (con costuras)"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.signal import find_peaks
from anillos import *
AZ, NA, VE, TI, T2 = '#257de0', '#f47230', '#00b894', '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': T2, 'text.color': TI, 'xtick.color': T2, 'ytick.color': T2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.titlesize': 10, 'axes.titlelocation': 'left', 'axes.grid': True, 'grid.color': '#eeeeee', 'axes.axisbelow': True, 'figure.dpi': 170, 'savefig.bbox': 'tight'})
UM = dict(color=TI, lw=.9, ls=(0, (4, 3))); xx = x[:NT // 2]; LL = ALTO_AF - LIBRE_AF; RA = DIAM_AF / 2
def guardar(n): plt.savefig(f'Images4/ACU-001_{n}_v0.4.png'); plt.close()
h3, h1, ext, n50 = [np.load(f'AN_{n}.npz') for n in ('h3', 'h1', 'ext', 'n50h3')]; PEXT = (5.0, 8.0, 12.0, 15.0)

# 1 montaje
fig, axs = plt.subplots(1, 2, figsize=(9, 5.2))
for ax, t, L, r0 in ((axs[0], 'Sensor al ras: las costuras devuelven eco', 0, 8), (axs[1], 'Corneta de 10 cm: el haz se cierra', 10, 8)):
    ax.set_aspect('equal'); ax.grid(False); ax.axis('off'); ax.set_title(t, loc='center'); w = 5 if L else 2; ax.set_xlim(-52, 78); ax.set_ylim(-3, 160)
    ax.add_patch(Rectangle((-RA, 0), 2 * RA, 55, color='#d9e8fa', lw=0)); ax.plot([r0 - w, -RA, -RA, RA, RA, r0 + w], [141, 141, 0, 0, 141, 141], color='#888888', lw=1.5)
    ax.plot([-RA, RA], [LL, LL], color=AZ, lw=1, ls=':'); ax.text(-RA + 3, LL + 2, 'lleno: agua a 30 cm', fontsize=8)
    for i, z in enumerate(COSTURAS):
        for s in (-1, 1): ax.add_patch(Rectangle((s * RA - (3 if s > 0 else 0), 140 - z), 3, 2, color=TI))
        ax.text(RA + 3, 141 - z, f'{i+1}.ª costura,\na {z:.0f} cm de la tapa', va='center', fontsize=8)
    top = 141 + L; ax.add_patch(Rectangle((r0 - 2, top), 4, 5, color=TI))
    if L:
        zz = np.linspace(0, L, 60); rr = perfil(zz, 10, 'exp', 2.5, L)
        for s in (1, -1): ax.plot(r0 + s * rr, top - zz, color=NA, lw=2)
        ax.fill([r0 - 5, r0 + 5, r0 + 25, r0 - 25], [141, 141, 55, 55], color=AZ, alpha=.12, lw=0)
    else:
        ax.fill([r0, RA, RA, -RA, -RA], [141, 141 - 36, 55, 55, 141 - 60], color=AZ, alpha=.12, lw=0)
        for z in COSTURAS[:2]: ax.plot([r0, RA - 3], [141, 141 - z], color=NA, lw=1.3)
guardar('Affinity_Montaje')

# 2 tabla de ecos de costuras
def costura(v, L, r0, i):
    z = COSTURAS[i]; a, b = L + np.hypot(z, RA - r0) - 3, L + np.hypot(z, RA + r0) + 4
    if i < 2: b = min(b, L + np.hypot(COSTURAS[i + 1], RA - r0) - 3)
    w = (xx > max(a, MINIMO)) & (xx < b); return v[w].max()
cn = LinearSegmentedColormap.from_list('n', ['#ffffff', '#fbd3bd', '#f47230', '#a8420f']); PP = [(0, h3, 0), (5, ext, 0), (8, ext, 1), (10, h3, 1), (12, ext, 2), (15, ext, 3), (20, h3, 2), (27, h3, 3), (33, h3, 4), (40, h3, 5)]
fig, axs = plt.subplots(2, 1, figsize=(9.5, 5), layout='constrained', sharex=True); T = {}
for ax, n, L, t in ((axs[0], 'sin', 0, 'Sin corneta'), (axs[1], '10x10', 10, 'Corneta de 10 cm con boca de 10 cm')):
    F = np.array([[costura(db(Y[n][j], REF), L, r0, i) for r0, Y, j in PP] for i in range(3)]); T[n] = F
    im = ax.imshow(F, cmap=cn, vmin=UMBRAL, vmax=12, aspect='auto'); ax.grid(False); ax.set_yticks(range(3), [f'{i+1}.ª ({z:.0f} cm)' for i, z in enumerate(COSTURAS)]); ax.set_xticks(range(len(PP)), [str(p[0]) for p in PP]); ax.tick_params(length=0); ax.set_title(t)
    for i in range(3):
        for j in range(len(PP)): ax.text(j, i, ('✓ ' if F[i, j] < UMBRAL else '') + f'{F[i, j]:.0f}'.replace('-', '−'), ha='center', va='center', color='white' if F[i, j] > 5 else TI, fontweight='bold' if F[i, j] < UMBRAL else 'normal')
axs[1].set_xlabel('Distancia del sensor al centro de la tapa (cm)'); fig.colorbar(im, ax=axs, label='Eco de la costura (dB)', pad=.02); guardar('Affinity_Costuras')

# 3 senales al 50 %
fig, axs = plt.subplots(2, 1, figsize=(9, 4.6), sharex=True, sharey=True); fig.subplots_adjust(hspace=.35); s = (xx > 0) & (xx < 200)
for ax, n, L, t in ((axs[0], 'sin', 0, 'Sin corneta'), (axs[1], '10x10', 10, 'Con corneta de 10 cm')):
    v = db(n50[n][1], REF); ax.axvspan(0, 20, color='#e6e6e6', lw=0, zorder=0); ax.axvspan(20, 25, color='#f3f3f3', lw=0, zorder=0); ax.fill_between(xx[s], -45, v[s], color='#e9eef5', lw=0); ax.plot(xx[s], v[s], color='#7d8a99', lw=.9); ax.axhline(UMBRAL, **UM)
    for i in (0, 1):
        a = L + np.hypot(COSTURAS[i], RA - 10); w = (xx > a - 1.5) & (xx < a + 3) & (xx < L + 81); q = xx[w][np.argmax(v[w])]; ax.plot([q, q], [-45, v[w].max()], color=NA, lw=2)
    d = L + 85.5; ax.plot([d, d], [-45, v[(xx > d - .5) & (xx < d + .5)].max()], color=AZ, lw=2); ax.set_title(f'{t}: agua a {d:.1f} cm del sensor'.replace('.', ',')); ax.set_ylim(-45, 42); ax.set_xlim(0, 200); ax.set_ylabel('Intensidad (dB)')
axs[1].set_xlabel('Distancia que marcaría cada eco (cm)'); fig.legend(handles=[Line2D([], [], color=AZ, lw=2, label='Eco del agua'), Line2D([], [], color=NA, lw=2, label='Costuras'), Line2D([], [], color='#7d8a99', lw=1, label='Señal total simulada'), Line2D([], [], label='Umbral estimado', **UM)], loc='upper center', ncol=4, frameon=False, bbox_to_anchor=(.5, 1.0), fontsize=8); guardar('Affinity_Ecos')

# 4 lectura: primer eco de costura descubierta, si llega antes que el agua
def leer(v, L, r0, h):
    d = ALTO_AF - h; i, _ = find_peaks(v, height=UMBRAL, prominence=3)
    for p in i:
        q = xx[p] - L
        if xx[p] <= MINIMO or q >= d - 1: continue
        vis = [z for z in COSTURAS if np.hypot(z, RA - r0) - 3 <= q]
        if vis and max(vis) < d - 1: return ALTO_AF - q
    return h
fig, axs = plt.subplots(1, 2, figsize=(10, 4.3), sharey=True); nv = np.arange(5, 101, 3.0); R = {}
for ax, Y, t in ((axs[0], h3, 'Costuras que sobresalen 3 mm'), (axs[1], h1, 'Costuras que sobresalen 1 mm')):
    for n, L, co, mk, nom in (('sin', 0, NA, 's', 'Sin corneta'), ('10x10', 10, AZ, 'o', 'Con corneta de 10 cm')):
        p = np.array([min(100, 100 * leer(db(Y[n][1], REF), L, 10, a * LL / 100) / LL) for a in nv]); R[t, n] = p; ax.plot(nv, p, mk, color=co, ms=4.5, label=nom)
    ax.plot([5, 100], [5, 100], color=T2, lw=1, ls=(0, (4, 3)), label='Lectura correcta'); ax.set_title(t); ax.set_xlabel('Nivel real (%)'); ax.set_ylim(0, 105)
axs[0].set_ylabel('Nivel que mostraría la página (%)'); axs[0].legend(frameon=False, loc='lower right', fontsize=8); guardar('Affinity_Lectura')
if __name__ == '__main__':
    np.set_printoptions(precision=1, suppress=True, linewidth=220); print([p[0] for p in PP]); [print(k_, '\n', v) for k_, v in T.items()]
    for k_, v in R.items(): print(k_, list(zip(nv.astype(int).tolist(), np.round(v).astype(int).tolist())))
    for n, L in (('sin', 0), ('10x10', 10)):
        v = db(n50[n][1], REF); i, _ = find_peaks(v, height=UMBRAL, prominence=3); i = i[xx[i] > 25][:4]; print('50% exacto', n, [(round(float(xx[p] - L), 1), round(float(v[p]), 1)) for p in i])
        for r0, Y, j in PP[:6]: v = db(Y[n][j], REF); w = (xx > 25) & (xx < L + 95); print('  r0', r0, 'max hasta 95 cm: %.1f@%.0f' % (v[w].max(), xx[w][np.argmax(v[w])] - L))
