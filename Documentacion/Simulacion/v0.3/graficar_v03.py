"""Figuras del informe v0.3 (tanque lleno: agua a 28 cm de la tapa)"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, glob, shutil
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.signal import find_peaks
from grilla import *
AZ, NA, VE, TI, T2 = '#257de0', '#f47230', '#00b894', '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': T2, 'text.color': TI, 'xtick.color': T2, 'ytick.color': T2,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10, 'axes.titlelocation': 'left', 'axes.grid': True, 'grid.color': '#eeeeee',
    'axes.axisbelow': True, 'figure.dpi': 170, 'savefig.bbox': 'tight'})
UM = dict(color=TI, lw=.9, ls=(0, (4, 3))); NIV = (10, 30, 50, 70, 90, 100); LIB = ALTURA - LLENO
def guardar(n): plt.savefig(f'Images3/ACU-001_{n}_v0.3.png'); plt.close()
D = np.arange(13, 133, 1.0); cen = np.load('d_centro.npy'); c20 = np.zeros_like(cen)
for p in range(4): c20[p::4] = np.load(f'd_corrido{p}.npy')
z = [np.load(f's_28_{p}.npz') for p in range(4)]; Dc = np.concatenate([q['D'] for q in z]); o = np.argsort(Dc); Dc = Dc[o]; cos = np.concatenate([q['y'] for q in z])[o]
def fino(L, b, q):
    z = [np.load(f'f_{L}_{b}_{q}_{p}.npz') for p in range(4)]; n = np.concatenate([a['niv'] for a in z]); o = np.argsort(n); return n[o], np.concatenate([a['y'] for a in z])[o]
def ley(fig, y=.935, otros='Rebote en la pared'):
    fig.legend(handles=[Line2D([], [], color=AZ, lw=2, label='Eco del agua'), Line2D([], [], color=NA, lw=2, label=otros), Line2D([], [], color=VE, lw=2, label='Repetición'),
        Line2D([], [], color='#7d8a99', lw=1, label='Señal total simulada'), Line2D([], [], label='Umbral estimado', **UM)], loc='upper center', ncol=5, frameon=False, bbox_to_anchor=(.5, y), fontsize=8)
def senal(ax, y, marcas, tit, top=45, pri=False):
    s = (x > 0) & (x < 200); q = db(y, REF); ax.axvspan(0, 20, color='#e6e6e6', lw=0, zorder=0); ax.axvspan(20, 25, color='#f3f3f3', lw=0, zorder=0)
    ax.fill_between(x[s], -45, q[s], color='#e9eef5', lw=0); ax.plot(x[s], q[s], color='#7d8a99', lw=.9); ax.axhline(UMBRAL, **UM)
    for v, co in marcas:
        if 0 < v < 200: ax.plot([v, v], [-45, q[(x > v - .5) & (x < v + .5)].max()], color=co, lw=2)
    ax.set_ylim(-45, top); ax.set_yticks([-40, -20, 0, 20, 40]); ax.set_xlim(0, 200); ax.set_title(tit)
    if pri: ax.text(10, top - 3, 'zona\nciega', ha='center', va='top', fontsize=7, color=T2)

# A tanque y opciones
fig, axs = plt.subplots(1, 4, figsize=(10.5, 4.6))
for ax, t, L, r0, sub in zip(axs, ('Sensor al ras', 'Corneta de 10 cm', 'Corneta de 20 cm', 'Corneta de 35 cm'), (0, 10, 20, 35), (22, 10, 10, 10), ('28 cm', '38 cm', '48 cm', '63 cm')):
    ax.set_aspect('equal'); ax.grid(False); ax.axis('off'); ax.set_title(t, loc='center'); w = 5 if L else 2
    ax.add_patch(Rectangle((-35, 0), 70, 112, color='#d9e8fa', lw=0)); ax.plot([r0 - w, -35, -35, 35, 35, r0 + w], [140, 140, 0, 0, 140, 140], color='#888888', lw=1.5)
    if L:
        zz = np.linspace(0, L, 60); rr = perfil(zz, 10, 'exp', 2.5, L)
        for s_ in (1, -1): ax.plot(r0 + s_ * rr, 140 + L - zz, color=NA, lw=2)
    ax.add_patch(Rectangle((r0 - 2, 140 + L), 4, 5, color=TI)); ax.annotate('', (r0, 112), (r0, 140 + L), arrowprops=dict(arrowstyle='<->', color=AZ, lw=1.3))
    ax.text(r0 - 4, 124, sub, ha='right', fontsize=9); ax.text(0, 55, '100 %\n112 cm de agua', ha='center', color=T2, fontsize=8); ax.set_xlim(-38, 38); ax.set_ylim(-3, 184)
guardar('Opciones')

# B sin corneta por nivel, centro y a 20 cm
for nom, dat, DD, r0 in (('Ecos_Centro', cen, D, 0), ('Ecos_Corrido', c20, D, 20)):
    fig, axs = plt.subplots(6, 1, figsize=(9, 10.5), sharex=True, sharey=True); fig.subplots_adjust(hspace=.34)
    for ax, n in zip(axs, NIV):
        d = 140 - 1.12 * n; i = np.argmin(abs(DD - d)); ss = [35] if r0 == 0 else [15, 55]
        senal(ax, dat[i], [(np.hypot(d, s), NA) for s in ss] + ([(v, NA) for v in (35, 70) if abs(v - d) > 2] if r0 == 0 else []) + [(2 * d, VE), (3 * d, VE), (d, AZ)], f'Tanque al {n} %: agua a {d:.0f} cm del sensor', pri=n == 10)
    axs[-1].set_xlabel('Distancia que marcaría cada eco (cm)'); axs[2].set_ylabel('Intensidad (dB)'); ley(fig); guardar(nom)

# C mapa sin corneta
cm = LinearSegmentedColormap.from_list('a', ['#ffffff', '#cfe2f8', '#7fb2ee', '#257de0', '#0b2f5c']); s = (x > 0) & (x < 200)
nf, yf = fino(10, 10, 1); fig, axs = plt.subplots(1, 3, figsize=(11, 4.2), sharey=True, layout='constrained')
for ax, dat, d, t in zip(axs, (cen, c20, cos), (D, D, Dc), ('Sensor en el centro', 'Sensor a 20 cm del centro', 'Sensor a 28 cm, junto a la pared')):
    im = ax.pcolormesh(x[s], (140 - d) / 1.12, db(dat[:, s], REF), cmap=cm, vmin=UMBRAL, vmax=36, shading='nearest', rasterized=True); ax.grid(False); ax.plot(d, (140 - d) / 1.12, **UM)
    ax.set_title(t); ax.set_ylim(7, 100); ax.set_xlabel('Distancia que marcaría cada eco (cm)')
axs[0].set_ylabel('Nivel del tanque (%)'); fig.colorbar(im, ax=axs, label='Intensidad (dB)', pad=.02); guardar('Mapa')

# D perfiles de corneta
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4)); 
for ax, casos, t in ((axs[0], [(L, 10) for L in LARGOS], 'Distintos largos, boca de 10 cm'), (axs[1], [(20, b) for b in BOCAS], 'Distintas bocas, largo de 20 cm')):
    ax.set_aspect('equal'); ax.grid(False); ax.axis('off'); ax.set_title(t, loc='center'); X0 = 0
    for L, b in casos:
        zz = np.linspace(0, L, 60); rr = perfil(zz, b, 'exp', 2.5, L)
        for s_ in (1, -1): ax.plot(X0 + s_ * rr, -zz, color=NA, lw=2)
        ax.add_patch(Rectangle((X0 - 1.25, 0), 2.5, 2.2, color=TI)); ax.text(X0, -L - 1.2, f'{L} cm' if ax is axs[0] else f'Ø {str(b).replace(".0","").replace(".",",")} cm\n{str(b/2.5).replace(".0","")} veces', ha='center', va='top', fontsize=8.5); X0 += 13 if ax is axs[0] else 17
    ax.set_ylim(-40, 4)
guardar('Perfiles')

# E ecos segun largo, 50 %
fig, axs = plt.subplots(6, 1, figsize=(9, 10.5), sharex=True, sharey=True); fig.subplots_adjust(hspace=.34)
for ax, L in zip(axs, LARGOS):
    q = np.load(f'g_{L}_10_1.npz'); y = q['y'][list(q['niv']).index(50)] if 50 in q['niv'] else None; v = db(q['y'][0], REF); w = (x > L - 3) & (x < L + 5); m = x[w][np.argmax(v[w])]; d = 84 + L
    senal(ax, y, [(m, NA), (d + 84, VE), (2 * d, VE), (d, AZ)], f'Corneta de {L} cm: agua a {d} cm del sensor', pri=L == 10, top=48)
axs[-1].set_xlabel('Distancia que marcaría cada eco (cm)'); axs[2].set_ylabel('Intensidad (dB)'); ley(fig, otros='Boca de la corneta'); guardar('Ecos_Largo')

# F tabla de ecos falsos
fig, axs = plt.subplots(1, 3, figsize=(11, 4.6), sharey=True, layout='constrained'); cn = LinearSegmentedColormap.from_list('n', ['#ffffff', '#fbd3bd', '#f47230', '#a8420f']); T = {}
for q, ax in enumerate(axs):
    F = np.array([[(lambda v: v[(x > MINIMO) & (x < 140)].max())(db(np.load(f'g_{L}_{b:g}_{q}.npz')['y'][0], REF)) for b in BOCAS] for L in LARGOS]); T[q] = F
    im = ax.imshow(F, cmap=cn, vmin=UMBRAL, vmax=15, aspect='auto'); ax.grid(False); ax.set_xticks(range(4), ['7,5\n(3×)', '10\n(4×)', '12,5\n(5×)', '15\n(6×)']); ax.set_yticks(range(6), [f'{L} cm' for L in LARGOS])
    for i in range(6):
        for j in range(4): ax.text(j, i, ('✓ ' if F[i, j] < UMBRAL else '') + f'{F[i, j]:.0f}'.replace('-', '−'), ha='center', va='center', color='white' if F[i, j] > 6 else TI, fontweight='bold' if F[i, j] < UMBRAL else 'normal')
    ax.set_title(('En el centro', 'A 10 cm del centro', 'Al costado, junto a la pared')[q]); ax.set_xlabel('Diámetro de la boca (cm)'); ax.tick_params(length=0)
axs[0].set_ylabel('Largo de la corneta'); fig.colorbar(im, ax=axs, label='Mayor eco falso (dB)', pad=.02); guardar('Comparacion')

# G corneta de 10 por nivel
fig, axs = plt.subplots(6, 1, figsize=(9, 10.5), sharex=True, sharey=True); fig.subplots_adjust(hspace=.34)
for ax, n in zip(axs, NIV):
    d = 150 - 1.12 * n; senal(ax, yf[list(nf).index(n)], [(8.0, NA), (2 * d - 10, VE), (2 * d, VE), (d, AZ)], f'Tanque al {n} %: agua a {d:.0f} cm del sensor', pri=n == 10)
axs[-1].set_xlabel('Distancia que marcaría cada eco (cm)'); axs[2].set_ylabel('Intensidad (dB)'); ley(fig, otros='Boca de la corneta'); guardar('Ecos_Corneta10')

# H intensidad
def pic(y, d): return db(y[(x > d - 1.5) & (x < d + 3)].max(), REF)
fig, ax = plt.subplots(figsize=(8.5, 4)); n = np.arange(8, 101); ax.plot(n, db(directo(140 - 1.12 * n), REF), color=NA, lw=2, label='Sin corneta'); n20, y20 = fino(20, 10, 1)
ax.plot(nf, [pic(v, 150 - 1.12 * a) for a, v in zip(nf, yf)], color=AZ, lw=2, label='Corneta de 10 cm, boca de 10'); ax.plot(n20, [pic(v, 160 - 1.12 * a) for a, v in zip(n20, y20)], color=VE, lw=2, label='Corneta de 20 cm, boca de 10')
ax.axhline(UMBRAL, **UM); ax.text(6, UMBRAL + 1.5, 'umbral estimado', fontsize=8, color=T2); ax.set_ylim(-28, 62); ax.set_xlabel('Nivel del tanque (%)'); ax.set_ylabel('Intensidad del eco del agua (dB)'); ax.legend(frameon=False, loc='upper left', ncol=3, fontsize=8); guardar('Intensidad')

# I lectura (con la cuenta del programa)
def lectura(v, ciega=25.0):
    q = db(v, REF); i, _ = find_peaks(q, height=UMBRAL, prominence=3); i = i[x[i] > ciega]; return x[i[0]] if len(i) else np.nan
def pagina(l, L): return np.nan if not l >= MINIMO else float(np.clip(100 * (140 + L - l) / LLENO, 0, 100))
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True); R = {}
def serie(ax, nom, n, y, L, co, mk):
    p = np.array([pagina(lectura(v), L) for v in y]); R[nom] = np.c_[n, p]; ax.plot(n, p, mk, color=co, ms=4.5, label=nom)
h = np.arange(8, 101, 4.0)
for nom, dat, DD, co, mk in (('En el centro', cen, D, NA, 's'), ('A 20 cm del centro', c20, D, AZ, 'o'), ('Junto a la pared', cos, Dc, VE, '^')):
    ii = [np.argmin(abs(DD - (140 - 1.12 * a))) for a in h]; serie(axs[0], nom, (140 - DD[ii]) / 1.12, dat[ii], 0, co, mk)
for (L, b, q), co, mk, nom in (((30, 10, 1), NA, 's', 'Corneta de 30 cm'), ((10, 10, 1), AZ, 'o', 'Corneta de 10 cm')): serie(axs[1], nom, *fino(L, b, q), L, co, mk)
for ax, t in zip(axs, ('Sin corneta', 'Con corneta, a 10 cm del centro')): ax.plot([5, 100], [5, 100], label='Lectura correcta', color=T2, lw=1, ls=(0, (4, 3))); ax.set_title(t); ax.set_xlabel('Nivel real (%)'); ax.set_ylim(0, 105); ax.set_xlim(4, 102); ax.legend(frameon=False, fontsize=8, loc='lower right')
axs[0].set_ylabel('Nivel que mostraría la página (%)'); guardar('Lectura')
for a, b in (('Recorridos', 'Images'), ('Posicion', 'Images'), ('Cano', 'Images')): shutil.copy(f'Images/ACU-001_{a}_v0.1.png', f'Images3/ACU-001_{a}_v0.3.png')
if __name__ == '__main__':
    np.set_printoptions(precision=1, suppress=True, linewidth=200)
    for q in T: print('falsos', q); print(T[q])
    for k_, v in R.items(): e = v[:, 1] - v[:, 0]; print(k_, 'error max %.1f %%' % np.nanmax(abs(e)), 'sin lectura', int(np.isnan(e).sum()), v[abs(e) > 2][:4].tolist())
    for q in (0, 1, 2):
        a, y = fino(10, 10, q); l = np.array([lectura(v) for v in y]); l2 = np.array([lectura(v, 20.0) for v in y]); print('10x10 pos', q, 'error cm', l - (150 - 1.12 * a), 'ciega20 max', np.nanmax(abs(l2 - (150 - 1.12 * a))), 'ppal', np.array([pic(v, 150 - 1.12 * t) for t, v in zip(a, y)]))
    a, y = fino(15, 12.5, 1); print('15x12.5 err', np.array([lectura(v) for v in y]) - (155 - 1.12 * a))
    for n in NIV: d = 140 - 1.12 * n; print(n, d, 'sin %.1f rep %.1f@%.0f' % (db(directo(d), REF), db(directo(2 * d), REF), 2 * d), 'pared cen %.1f@%.1f' % (pic(cen[np.argmin(abs(D - d))], np.hypot(d, 35)), np.hypot(d, 35)), 'c10 %.1f' % pic(yf[list(nf).index(n)], d + 10), 'c20 %.1f' % pic(y20[list(n20).index(n)], d + 20))
