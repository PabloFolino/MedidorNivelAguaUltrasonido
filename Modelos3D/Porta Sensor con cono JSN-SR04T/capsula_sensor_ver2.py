"""Cápsula estanca con corneta incorporada para el sensor (sonda) del JSN-SR04T. Medidas en mm.
Uso: pip install cadquery ; python capsula_sensor_ver2.py carpeta_de_salida
Z=0: cara de abajo de la base, la que mira a la tapa del tanque. -Z: hacia el agua.
La boca del caño apunta a +X."""
import sys, math, os
import cadquery as cq

# ---- Medidas a confirmar con calibre --------------------------------------
SENSOR_ARO = 25.0        # diámetro mayor del sensor, en el borde de la cara que emite
SENSOR_CUERPO = 21.5     # diámetro del cuerpo
SENSOR_ALTO = 19.0       # alto total, sin el cable
CANO_D = 16.5            # diámetro exterior del caño
# ---- Alojamiento del sensor -----------------------------------------------
JUEGO_SENSOR = 0.6
ALOJ_R = (SENSOR_ARO + JUEGO_SENSOR)/2
VENTANA_R = 10.5         # abertura por donde emite; el resto del borde lo sostiene
FILO = 0.6               # espesor del borde que sostiene al sensor
LABIO = 0.8              # abocinado, solo en el probador
# ---- Corneta exponencial, medida desde la cara del sensor -------------------
CORNETA_L, GARGANTA_D = 100.0, 25.0
BOCA_CORNETA_D, CORNETA_E = 100.0, 3.0     # diámetro EXTERIOR en la boca, y pared
CUELLO_R = 17.0
AGUJERO_TANQUE_D = 105.0
# ---- Base -----------------------------------------------------------------
BASE_R, BASE_E = 41.0, 12.0       # plataforma donde apoya la campana
DISCO_R, DISCO_E0, DISCO_E1 = 66.0, 8.0, 6.5   # disco que tapa el agujero, con caída hacia afuera
OREJA_E, FIJ_R, FIJ_D, OREJA_R = 6.5, 74.0, 5.5, 8.5
FIJ_ANG = (60, 180, 300)
# ---- Campana --------------------------------------------------------------
INT_R, PARED, TECHO_E, TECHO_Z = 24.0, 5.0, 6.0, 48.0
ALA_R, ALA_E, FALDON_H, FALDON_JUEGO = 44.0, 6.0, 3.4, 0.5
EXT_R, ALTO = INT_R + PARED, TECHO_Z + TECHO_E
TORN_R, TORN_ANG = 36.0, (30, 90, 150, 210, 270, 330)
TORN_PILOTO, TORN_PASO, CABEZA_D, PILOTO_L = 2.5, 3.4, 7.5, 8.0
RAN_R, RAN_A, RAN_P = 28.6, 3.6, 2.2     # ranura de la junta
JUNTA_A, JUNTA_H = 2.6, 2.9
# ---- Boca del caño --------------------------------------------------------
JUEGO_CANO, BOCA_L, BOCA_D, PASO_D, EJE_Z, TOPE_X = 0.3, 18.0, 26.0, 13.0, 33.0, 28.0
BOCA_X = TOPE_X + BOCA_L
# ---- Prensa y junta del tanque --------------------------------------------
PRENSA_R, PRENSA_E, PRENSA_TORN_R, CABLE_D = 22.5, 4.0, 18.0, 9.0
PRENSA_ANG = (60, 180, 300)
JT_E = 2.0

PRENSA_LUZ = 2.4         # entre la prensa y la base, para poder apretar
SENSOR_Z1 = BASE_E + PRENSA_LUZ
SEDE_Z = SENSOR_Z1 - SENSOR_ALTO          # cara del sensor: el aro apoya en un cono de 45 grados
VENT_Z = SEDE_Z - (SENSOR_ARO/2 - VENTANA_R)   # arista de arriba de la ventana
BOCA_Z = SEDE_Z - CORNETA_L

def radio(z):
    """Radio interior de la corneta."""
    g = GARGANTA_D/2; b = BOCA_CORNETA_D/2 - CORNETA_E
    return g*(b/g)**((SEDE_Z-z)/CORNETA_L)
# desde la ventana abre a 45 grados hasta encontrar la curva
_a, _b = VENT_Z-FILO-10, VENT_Z-FILO
for _ in range(60):
    _m = (_a+_b)/2
    if VENTANA_R + (VENT_Z-FILO-_m) > radio(_m): _a = _m
    else: _b = _m
UNION_Z = _a

def pol(r, a): return r*math.cos(math.radians(a)), r*math.sin(math.radians(a))
def cil(r, z0, z1, x=0, y=0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1-z0)
def cono(r0, r1, z0, z1):
    return cq.Workplane(cq.Solid.makeCone(r0, r1, z1-z0, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1)))
def cilx(d, x0, x1): return cq.Workplane("YZ", origin=(x0, 0, EJE_Z)).circle(d/2).extrude(x1-x0)
def caja(x0, x1, y, z0, z1):
    return cq.Workplane("XY").box(x1-x0, 2*y, z1-z0, centered=(False, True, False)).translate((x0, 0, z0))

def contorno(z0, z1, disco=DISCO_R):
    """Disco con las tres orejas de fijación."""
    s = cil(disco, z0, z1).rotate((0, 0, 0), (0, 0, 1), 60)   # costura del cilindro dentro de una oreja
    for a in FIJ_ANG:
        o = (cq.Workplane("XY").workplane(offset=z0).center(FIJ_R/2, 0).rect(FIJ_R, 2*OREJA_R)
             .extrude(z1-z0).union(cil(OREJA_R, z0, z1, FIJ_R)))
        s = s.union(o.rotate((0, 0, 0), (0, 0, 1), a))
    return s

def _revolucion(z0, extra, eje=0.0):
    """Sólido de revolución de la curva de la corneta, engrosada en 'extra', desde z0 hasta la boca."""
    n = 24; zs = [z0+(BOCA_Z-z0)*i/n for i in range(n+1)]
    pts = [(radio(z)+extra, z) for z in zs]
    return (cq.Workplane("XZ").moveTo(eje, z0).lineTo(*pts[0]).spline(pts[1:], includeCurrent=True)
            .lineTo(eje, BOCA_Z).close().revolve(360, (0, 0, 0), (0, 1, 0)))

def base():
    z1 = VENT_Z
    b = contorno(0, OREJA_E).union(cono(DISCO_R, BASE_R+4, DISCO_E1, DISCO_E0)).union(cil(BASE_R, 1, BASE_E))
    b = b.union(cil(CUELLO_R, -16, 1)).union(cono(CUELLO_R, CUELLO_R+10, -10, 0))
    b = b.union(_revolucion(-9, CORNETA_E))
    b = b.cut(cil(VENTANA_R, z1-FILO, 0)).cut(_revolucion(UNION_Z, 0))
    b = b.cut(cono(radio(UNION_Z), VENTANA_R, UNION_Z, z1-FILO))
    b = b.cut(cono(VENTANA_R, ALOJ_R, z1, z1+ALOJ_R-VENTANA_R)).cut(cil(ALOJ_R, z1+ALOJ_R-VENTANA_R, BASE_E+1))
    for a in FIJ_ANG: b = b.cut(cil(FIJ_D/2, -1, BASE_E+1, *pol(FIJ_R, a)))
    for r, angs in ((TORN_R, TORN_ANG), (PRENSA_TORN_R, PRENSA_ANG)):
        for a in angs: b = b.cut(cil(TORN_PILOTO/2, BASE_E-PILOTO_L, BASE_E+1, *pol(r, a)))
    return b.clean()

def campana():
    z0 = BASE_E; z1 = z0+ALA_E
    c = cil(ALA_R, z0-FALDON_H, z1).union(cono(ALA_R, EXT_R, z1, z1+ALA_R-EXT_R)).union(cil(EXT_R, z0, ALTO))
    c = c.union(cilx(BOCA_D, 0, BOCA_X)).union(caja(0, BOCA_X, BOCA_D/2, EJE_Z, ALTO))
    c = c.cut(cil(BASE_R+FALDON_JUEGO, z0-FALDON_H-1, z0)).cut(cil(INT_R, z0-1, TECHO_Z))
    c = c.cut(cilx(PASO_D, 0, TOPE_X+1)).cut(cilx(CANO_D+JUEGO_CANO, TOPE_X, BOCA_X+1))
    r = (CANO_D+JUEGO_CANO)/2     # chaflán para el cordón de sellador
    c = c.cut(cq.Workplane(cq.Solid.makeCone(r, r+1.5, 1.5, cq.Vector(BOCA_X-1.5, 0, EJE_Z), cq.Vector(1, 0, 0))))
    c = c.cut(cil(RAN_R+RAN_A/2, z0-1, z0+RAN_P).cut(cil(RAN_R-RAN_A/2, z0-2, z0+RAN_P+1)))
    for a in TORN_ANG:
        x, y = pol(TORN_R, a)
        c = c.cut(cil(TORN_PASO/2, z0-1, z1+1, x, y)).cut(cil(CABEZA_D/2, z1, ALTO+1, x, y))
    return c.clean()

def prensa():
    z = SENSOR_Z1
    p = cil(PRENSA_R, z, z+PRENSA_E).cut(cil(CABLE_D/2, z-1, z+PRENSA_E+1)).cut(caja(0, PRENSA_R+1, CABLE_D/2, z-1, z+PRENSA_E+1))
    for a in PRENSA_ANG: p = p.cut(cil(TORN_PASO/2, z-1, z+PRENSA_E+1, *pol(PRENSA_TORN_R, a)))
    return p.clean()

def junta():
    return cil(RAN_R+JUNTA_A/2, BASE_E+RAN_P-JUNTA_H, BASE_E+RAN_P).cut(cil(RAN_R-JUNTA_A/2, 0, 20))

def junta_tanque():
    j = contorno(-JT_E, 0).cut(cil(AGUJERO_TANQUE_D/2+1, -JT_E-1, 1))
    for a in FIJ_ANG: j = j.cut(cil(FIJ_D/2, -JT_E-1, 1, *pol(FIJ_R, a)))
    return j.clean()

def probador():
    """Pieza corta para probar el sensor y el caño antes de imprimir todo."""
    d = 33.0; z0 = LABIO+FILO
    p = cil(CUELLO_R, 0, 9).union(cil(BOCA_D/2, 0, 9, d)).union(caja(0, d, 6, 0, 9))
    p = p.cut(cil(VENTANA_R, -1, 9)).cut(cono(VENTANA_R+LABIO, VENTANA_R, 0, LABIO))
    p = p.cut(cono(VENTANA_R, ALOJ_R, z0, z0+ALOJ_R-VENTANA_R)).cut(cil(ALOJ_R, z0+ALOJ_R-VENTANA_R, 10))
    return p.cut(cil((CANO_D+JUEGO_CANO)/2, -1, 10, d)).clean()

def sensor():
    """Referencia simplificada. El alto del aro (2 mm) es supuesto."""
    return (cil(SENSOR_ARO/2, SEDE_Z, SEDE_Z+2).union(cil(SENSOR_CUERPO/2, SEDE_Z, SENSOR_Z1)))
def cano(): return cilx(CANO_D, TOPE_X, 95).cut(cilx(CANO_D-3, 0, 105))

def piezas():
    return dict(Base=base(), Campana=campana(), Prensa=prensa(), Junta=junta(), Junta_Tanque=junta_tanque(),
                Ref_Sensor=sensor(), Ref_Cano=cano())

# campana y base se imprimen dadas vuelta
INVERTIR = ("Base", "Campana")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    P = piezas(); P["Probador"] = probador()
    for n, q in P.items():
        if n.startswith("Ref_"): continue
        if n in INVERTIR: q = q.rotate((0, 0, 0), (1, 0, 0), 180)
        q = q.translate((0, 0, -q.val().BoundingBox().zmin))
        cq.exporters.export(q, os.path.join(out, f"CapsulaSensor_ver2_{n}.stl"), tolerance=0.02, angularTolerance=0.1)
    A = cq.Assembly(name="CapsulaSensor_ver2")
    for n, c in (("Base", "steelblue"), ("Campana", "lightgray"), ("Prensa", "goldenrod"), ("Junta", "tomato"),
                 ("Junta_Tanque", "tomato")): A.add(P[n], name=n, color=cq.Color(c))
    A.export(os.path.join(out, "CapsulaSensor_ver2.step"))
