"""Figuras de los dos Affinity con la corneta hacia adentro (v0.5). Correr con SIGMA=400."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.signal import find_peaks
import dentro as D
from anillos import *
AZ, NA, TI, T2 = '#257de0', '#f47230', '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': T2, 'text.color': TI, 'xtick.color': T2, 'ytick.color': T2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.titlesize': 10, 'axes.titlelocation': 'left', 'axes.grid': True, 'grid.color': '#eeeeee', 'axes.axisbelow': True, 'figure.dpi': 170, 'savefig.bbox': 'tight'})
UM = dict(color=TI, lw=.9, ls=(0, (4, 3))); xx = x[:NT // 2]; LL = 111.; RA = 48.5
def guardar(n): plt.savefig(f'Images6/ACU-001_{n}_v0.6.png'); plt.close()
def curva(n, q, r0): return db(np.load(f'AN_{n}.npz')[q][D.CASOS[n][4].index(r0)], REF)
def eco(n, q, r0, i, v=None):
    """eco de la costura i; la distancia de xx es desde la capsula"""
    cs, _, L, _, _, tr = D.CASOS[n]; h = 0 if q == 'sin' else tr[q][0]; v = curva(n, q, r0) if v is None else v
    a, b = [h + np.hypot(cs[i] - L, RA + s * r0) + e for s, e in ((-1, -3), (1, 4))]
    if i + 1 < len(cs): b = min(b, h + np.hypot(cs[i + 1] - L, RA - r0) - 3)
    return v[(xx > max(a, 25)) & (xx < b)].max()

# 1 montaje
fig, axs = plt.subplots(1, 2, figsize=(9, 5))
for ax, cs, t in ((axs[0], D.C3, 'Affinity de 3 costuras'), (axs[1], D.C2, 'Affinity de 2 costuras')):
    ax.set_aspect('equal'); ax.grid(False); ax.axis('off'); ax.set_title(t, loc='center'); ax.set_xlim(-52, 80); ax.set_ylim(-3, 152); r0 = 5
    ax.add_patch(Rectangle((-RA, 0), 2 * RA, LL, color='#d9e8fa', lw=0)); ax.plot([-RA, -RA, RA, RA, -RA], [141, 0, 0, 141, 141], color='#888888', lw=1.5)
    ax.text(-RA + 3, LL + 2, 'lleno: agua a 30 cm', fontsize=8)
    for i, z in enumerate(cs):
        for s in (-1, 1): ax.add_patch(Rectangle((s * RA - (3 if s > 0 else 0), 140 - z), 3, 2, color=TI))
        ax.text(RA + 3, 141 - z, f'{i+1}.ª costura,\na {z:.0f} cm de la tapa', va='center', fontsize=8)
    ax.add_patch(Rectangle((r0 - 2, 141), 4, 5, color=TI)); zz = np.linspace(0, 10, 60); rr = perfil(zz, 10, 'exp', 2.5, 10)
    for s in (1, -1): ax.plot(r0 + s * rr, 141 - zz, color=NA, lw=2)
    ax.annotate('corneta de 10 cm,\nhacia adentro', (r0 - 4, 133), (-RA + 3, 129), fontsize=8, va='center', arrowprops=dict(arrowstyle='-', color=T2, lw=.7))
guardar('Affinity_Montaje')

# 2 costuras: posicion por opcion
cn = LinearSegmentedColormap.from_list('n', ['#ffffff', '#fbd3bd', '#f47230', '#a8420f']); PP = (0., 5., 8., 10., 15., 20.)
def viejo(q, r0, i):                                   # v0.4: 3 costuras, corneta por encima
    n, P = ('ext', (5., 8., 12., 15.)) if r0 in (5., 8., 15.) else ('h3', (0., 10., 20., 27., 33., 40.)); v = db(np.load(f'AN_{n}.npz')[q][P.index(r0)], REF); h = 0 if q == 'sin' else 10
    a, b = h + np.hypot(D.C3[i], RA - r0) - 3, h + np.hypot(D.C3[i], RA + r0) + 4
    if i < 2: b = min(b, h + np.hypot(D.C3[i + 1], RA - r0) - 3)
    return v[(xx > max(a, 25)) & (xx < b)].max()
F = {('3', 'Sin corneta'): lambda r, i: viejo('sin', r, i), ('3', 'Corneta por encima de la tapa'): lambda r, i: viejo('10x10', r, i), ('3', 'Corneta hacia adentro'): lambda r, i: eco('d3', '10x10', r, i),
     ('2', 'Sin corneta'): lambda r, i: eco('p2', 'sin', r, i), ('2', 'Corneta por encima de la tapa'): lambda r, i: eco('p2', '10x10', r, i), ('2', 'Corneta hacia adentro'): lambda r, i: eco('d2', '10x10', r, i)}
fig, axs = plt.subplots(3, 2, figsize=(10, 6), layout='constrained', height_ratios=(1, 1, 1)); T = {}
for (c, t), fn in F.items():
    cs = D.C3 if c == '3' else D.C2; ax = axs[['Sin corneta', 'Corneta por encima de la tapa', 'Corneta hacia adentro'].index(t), 0 if c == '3' else 1]
    M = np.array([[fn(r, i) for r in PP] for i in range(len(cs))]); T[c, t] = M; im = ax.imshow(M, cmap=cn, vmin=UMBRAL, vmax=12, aspect='auto'); ax.grid(False); ax.tick_params(length=0)
    ax.set_yticks(range(len(cs)), [f'{i+1}.ª ({z:.0f} cm)' for i, z in enumerate(cs)]); ax.set_xticks(range(len(PP)), [f'{r:.0f}' for r in PP]); ax.set_title(f'{c} costuras. {t}')
    for i in range(len(cs)):
        for j in range(len(PP)): ok = M[i, j] < UMBRAL; ax.text(j, i, ('✓ ' if ok else '') + f'{round(M[i, j]) + 0:.0f}'.replace('-', '−'), ha='center', va='center', color='white' if M[i, j] > 5 else TI, fontweight='bold' if ok else 'normal')
for ax in axs[2]: ax.set_xlabel('Distancia del sensor al centro de la tapa (cm)')
fig.colorbar(im, ax=axs, label='Eco de la costura (dB)', pad=.02); guardar('Affinity_Costuras')

# 3 senales con agua: 50 % y 20 %
fig, axs = plt.subplots(2, 2, figsize=(10, 4.8), sharex=True, sharey=True); fig.subplots_adjust(hspace=.35, wspace=.06); s = (xx > 0) & (xx < 200)
for col, (n, cs, t) in enumerate((('d3', D.C3, '3 costuras'), ('d2', D.C2, '2 costuras'))):
    for ax, pc in ((axs[0, col], 50), (axs[1, col], 20)):
        v = curva(f'{n}n{pc}', '10x10', 6.); d = 141 - 1.11 * pc; ax.axvspan(0, 20, color='#e6e6e6', lw=0, zorder=0); ax.axvspan(20, 25, color='#f3f3f3', lw=0, zorder=0)
        ax.fill_between(xx[s], -45, v[s], color='#e9eef5', lw=0); ax.plot(xx[s], v[s], color='#7d8a99', lw=.9); ax.axhline(UMBRAL, **UM); ax.plot([d, d], [-45, v[(xx > d - .5) & (xx < d + .5)].max()], color=AZ, lw=2)
        z = cs[-1]
        if z < d: a = 10 + np.hypot(z - 10, RA - 6); w = (xx > a - 2) & (xx < min(d - 2, a + 3)); q = xx[w][np.argmax(v[w])]; ax.plot([q, q], [-45, v[w].max()], color=NA, lw=2)
        ax.set_title(f'{t}, tanque al {pc} %: agua a {d:.0f} cm'); ax.set_ylim(-45, 42); ax.set_xlim(0, 200)
for ax in axs[:, 0]: ax.set_ylabel('Intensidad (dB)')
for ax in axs[1]: ax.set_xlabel('Distancia que marcaría cada eco (cm)')
fig.legend(handles=[Line2D([], [], color=AZ, lw=2, label='Eco del agua'), Line2D([], [], color=NA, lw=2, label='Última costura'), Line2D([], [], color='#7d8a99', lw=1, label='Señal total simulada'), Line2D([], [], label='Umbral estimado', **UM)], loc='upper center', ncol=4, frameon=False, bbox_to_anchor=(.5, 1.01), fontsize=8); guardar('Affinity_Ecos')

# 4 lectura
def leer(v, h, cs, L, r0, nivel):
    d = 141 - nivel; i, _ = find_peaks(v, height=UMBRAL, prominence=3)          # d: tapa-agua
    for p in i:
        q = xx[p] - h + L                                                     # tapa-eco
        if xx[p] <= 25 or q >= d - 1: continue
        vis = [z for z in cs if L + np.hypot(z - L, RA - r0) - 3 <= q]
        if vis and max(vis) < d - 1: return 141 - q
    return nivel
def directa(n, pc):
    """lectura con el calculo completo a ese nivel"""
    v = curva(f'{n}n{pc}', '10x10', 6.); i, _ = find_peaks(v, height=UMBRAL, prominence=3); i = i[xx[i] > 25]; return min(100, 100 * (141 - xx[i[0]]) / LL), round(float(xx[i[0]]), 1), round(float(v[i[0]]), 1)
fig, axs = plt.subplots(1, 2, figsize=(10, 4.3), sharey=True); nv = np.arange(5, 101, 3.); R = {}
v3s = db(np.load('AN_ext.npz')['sin'][1], REF)
for ax, n, cs, t, vs in ((axs[0], 'd3', D.C3, '3 costuras de 3 mm', v3s), (axs[1], 'd2', D.C2, '2 costuras de 3 mm', curva('p2', 'sin', 8.))):
    vd = curva('e' + n[1], '10x10', 6.)
    for v, h, L, r0, co, mk, nom in ((vs, 0, 0, 8, NA, 's', 'Sin corneta'), (vd, 10, 10, 6, AZ, 'o', 'Corneta hacia adentro')):
        p = np.array([min(100, 100 * leer(v, h, cs, L, r0, a * LL / 100) / LL) for a in nv]); R[n, nom] = p; ax.plot(nv, p, mk, color=co, ms=4.5, label=nom)
    pcs = [10, 20, 30, 50, 100] + ([38] if n == 'd2' else []); ex = [directa(n, q) for q in pcs]; R[n, 'directa'] = list(zip(pcs, ex)); ax.plot(pcs, [e[0] for e in ex], 'o', mfc='none', mec=TI, ms=9, label='Corneta: verificado con agua'); ax.plot([5, 100], [5, 100], color=T2, lw=1, ls=(0, (4, 3)), label='Lectura correcta')
    ax.set_title(t); ax.set_xlabel('Nivel real (%)'); ax.set_ylim(0, 105)
axs[0].set_ylabel('Nivel que mostraría la página (%)'); axs[0].legend(frameon=False, loc='lower right', fontsize=8); guardar('Affinity_Lectura')
if __name__ == '__main__':
    np.set_printoptions(precision=1, suppress=True, linewidth=200)
    for a, b in T.items(): print(a, '\n', b)
    for a, b in R.items(): print(a, np.round(b).astype(int).tolist() if a[1] != 'directa' else b)
