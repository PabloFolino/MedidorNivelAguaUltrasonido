"""Figuras del aro de la rosca en el tanque chico (v0.6). Correr con SIGMA=400."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, glob
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Rectangle, Polygon
from anillos import *
AZ, NA, TI, T2 = '#257de0', '#f47230', '#191919', '#666666'; xx = x[:NT // 2]
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': T2, 'text.color': TI, 'xtick.color': T2, 'ytick.color': T2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.titlesize': 10, 'axes.titlelocation': 'left', 'axes.grid': True, 'grid.color': '#eeeeee', 'axes.axisbelow': True, 'figure.dpi': 170, 'savefig.bbox': 'tight'})
UM = dict(color=TI, lw=.9, ls=(0, (4, 3)))
def guardar(n): plt.savefig(f'Images6/ACU-001_{n}_v0.6.png'); plt.close()
# 1 tapa: planta y corte
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.4), width_ratios=(1, 1.25))
for ax in (a, b): ax.set_aspect('equal'); ax.grid(False); ax.axis('off')
a.set_title('Tapa vista desde arriba', loc='center'); b.set_title('Corte (alturas estimadas de las fotos)', loc='center')
a.add_patch(Circle((0, 0), 26.5, fc='#e9e9e9', ec='#888888', lw=1.2)); a.add_patch(Circle((0, 0), 23.75, fc='none', ec=NA, lw=3)); a.add_patch(Circle((0, 0), 10.5, fc='#dcdcdc', ec='#aaaaaa', lw=.8))
for g in (45, 135, 225, 315): a.add_patch(Rectangle((11.5, -1.5), 10.5, 3, angle=g, rotation_point=(0, 0), color='#888888'))
a.add_patch(Circle((15, 0), 1.7, color=AZ)); a.annotate('', (15, 0), (0, 0), arrowprops=dict(arrowstyle='<->', color=AZ, lw=1.2, shrinkB=5)); a.text(5, 1, '15 cm', ha='center', color=TI)
a.add_patch(Circle((0, 22), .7, fc='none', ec=TI, lw=1.2)); a.text(0, 18.6, '22 cm: choca\ncon la rosca', ha='center', va='center', fontsize=8); a.text(0, -31, 'rosca, 47,5 cm de diámetro', ha='center', fontsize=8.5); a.plot([0, 0], [-28.6, -24], color=NA, lw=1); a.set_xlim(-28, 28); a.set_ylim(-32, 28)
s = np.tan(np.radians(14)); f_ = lambda r: 0 if r < 10.5 else -(r - 10.5) * s; rs = [-26.5, -10.5, 10.5, 26.5]; b.plot(rs, [f_(abs(r)) for r in rs], color='#888888', lw=2.5)
for q in (-1, 1): b.plot([q * 23.3] * 2, [f_(23.3), f_(23.3) - 5], color=NA, lw=4, solid_capstyle='butt')
fz = f_(15) - .56; b.add_patch(Rectangle((13.8, fz), 2.4, 2.4, color=AZ, zorder=3)); b.plot([15, 15], [fz, -18], color=AZ, lw=1, ls=(0, (4, 3))); b.annotate('', (23, -5.7), (15, fz), arrowprops=dict(arrowstyle='->', color=NA, lw=1.4)); b.annotate('', (-23, -6.4), (15, fz), arrowprops=dict(arrowstyle='->', color=NA, lw=1.4))
b.text(15, 2.2, 'sensor, a plomo', ha='center', fontsize=8.5); b.text(-8, -8.6, 'parte del sonido rebota en el aro', ha='center', fontsize=8.5); b.text(15, -20, 'al agua', ha='center', fontsize=8.5); b.set_xlim(-29, 29); b.set_ylim(-24, 10); guardar('Rosca_Tapa')
# 2 posicion
ma = lambda v: v[:, (xx > 28) & (xx < 130)].max(1)
L = [np.load(p) for p in ('ar_3_23.npz', 'ar_5_23.npz', 'ar_8_23.npz')]; r = np.arange(22.); M = np.array([ma(z['v'][0]) for z in L]); s0 = ma(np.load('ar_0.01_23.npz')['v'][0])
fig, ax = plt.subplots(figsize=(9, 4)); ax.axvspan(18.5, 22, color='#eeeeee', lw=0, zorder=0); ax.text(20.2, -2.5, 'choca con\nla rosca', ha='center', va='center', fontsize=8.5, color=T2)
ax.fill_between(r, M.min(0), M.max(0), color=NA, alpha=.22, lw=0); ax.plot(r, M.max(0), color=NA, lw=2, label='Con el aro, sin corneta (peor caso; la banda es el aro de 3 a 8 cm)'); ax.plot(r, s0, color=AZ, lw=2, label='Sin el aro, sin corneta')
hv = db(1, 1) * 0 + np.load('ac_5_15_0.npz')['v']; ax.plot(15, hv[(xx > 38) & (xx < 90)].max(), 'D', color=TI, ms=8, label='Con el aro y la corneta de 10 cm por encima de la tapa', ls='none')
ax.axhline(UMBRAL, **UM); ax.text(.1, UMBRAL - 1.6, 'umbral estimado', fontsize=8, color=T2); ax.axvline(15, color=T2, lw=.8); ax.set_xlim(0, 22); ax.set_ylim(-34, 1); ax.set_xticks(range(0, 23, 2)); ax.set_xlabel('Distancia del sensor al centro de la tapa (cm)'); ax.set_ylabel('Mayor eco falso (dB)'); ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(.5, 1.24), fontsize=8.5); guardar('Rosca_Posicion')
# 3 senales
z = np.load('ar_5_23_75.npz'); v1 = z['v'][list(z['d']).index(85), list(z['r']).index(15)]; v2 = np.load('ac_5_15_84.npz')['v']; s = (xx > 0) & (xx < 200)
fig, axs = plt.subplots(2, 1, figsize=(9, 4.6), sharex=True, sharey=True); fig.subplots_adjust(hspace=.35)
for ax, v, d, t in ((axs[0], v1, 85, 'Sin corneta: agua a 85 cm del sensor'), (axs[1], v2, 94, 'Corneta de 10 cm por encima de la tapa: agua a 94 cm del sensor')):
    ax.axvspan(0, 20, color='#e6e6e6', lw=0, zorder=0); ax.axvspan(20, 25, color='#f3f3f3', lw=0, zorder=0); ax.fill_between(xx[s], -45, v[s], color='#e9eef5', lw=0); ax.plot(xx[s], v[s], color='#7d8a99', lw=.9); ax.axhline(UMBRAL, **UM); ax.plot([d, d], [-45, v[(xx > d - .5) & (xx < d + .5)].max()], color=AZ, lw=2); ax.set_title(t); ax.set_ylim(-45, 42); ax.set_xlim(0, 200); ax.set_ylabel('Intensidad (dB)')
w = (xx > 50) & (xx < 75); q = xx[w][np.argmax(v1[w])]; axs[0].plot([q, q], [-45, v1[w].max()], color=NA, lw=2); axs[1].set_xlabel('Distancia que marcaría cada eco (cm)')
fig.legend(handles=[Line2D([], [], color=AZ, lw=2, label='Eco del agua'), Line2D([], [], color=NA, lw=2, label='Rebote en el aro'), Line2D([], [], color='#7d8a99', lw=1, label='Señal total simulada'), Line2D([], [], label='Umbral estimado', **UM)], loc='upper center', ncol=4, frameon=False, bbox_to_anchor=(.5, 1.01), fontsize=8); guardar('Rosca_Ecos')
print(np.round(M[:, 12:19], 1), np.round(s0[12:23], 1), 'aro', round(float(q), 1), round(float(v1[w].max()), 1))
