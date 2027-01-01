"""Cápsula estanca para el sensor (sonda) del JSN-SR04T. Medidas en mm.
Uso: pip install cadquery ; python capsula_sensor_ver1.py carpeta_de_salida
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
CUELLO_R, CUELLO_L = 17.0, 10.0   # pasa por el agujero de 35 mm de la tapa del tanque
LABIO, FILO = 0.8, 0.6  # abocinado de la salida y espesor del borde que sostiene
# ---- Base -----------------------------------------------------------------
BASE_R, BASE_E = 41.0, 10.0
OREJA_E, FIJ_R, FIJ_D, OREJA_R = 6.0, 51.0, 5.5, 8.5
FIJ_ANG = (60, 180, 300)
# ---- Campana --------------------------------------------------------------
INT_R, PARED, TECHO_E, TECHO_Z = 24.0, 5.0, 6.0, 46.0
ALA_R, ALA_E, FALDON_H, FALDON_JUEGO = 44.0, 6.0, 3.4, 0.5
EXT_R, ALTO = INT_R + PARED, TECHO_Z + TECHO_E
TORN_R, TORN_ANG = 36.0, (30, 90, 150, 210, 270, 330)
TORN_PILOTO, TORN_PASO, CABEZA_D, PILOTO_L = 2.5, 3.4, 7.5, 8.0
RAN_R, RAN_A, RAN_P = 28.6, 3.6, 2.2     # ranura de la junta
JUNTA_A, JUNTA_H = 2.6, 2.9
# ---- Boca del caño --------------------------------------------------------
JUEGO_CANO, BOCA_L, BOCA_D, PASO_D, EJE_Z, TOPE_X = 0.3, 18.0, 26.0, 13.0, 31.0, 28.0
BOCA_X = TOPE_X + BOCA_L
# ---- Prensa y junta del tanque --------------------------------------------
PRENSA_R, PRENSA_E, PRENSA_TORN_R, CABLE_D = 22.5, 4.0, 18.0, 9.0
PRENSA_ANG = (60, 180, 300)
JT_E = 2.0

# apoyo del aro sobre el cono de 45 grados
SEDE_Z = -CUELLO_L + LABIO + FILO + (SENSOR_ARO/2 - VENTANA_R)
SENSOR_Z1 = SEDE_Z + SENSOR_ALTO

def pol(r, a): return r*math.cos(math.radians(a)), r*math.sin(math.radians(a))
def cil(r, z0, z1, x=0, y=0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1-z0)
def cono(r0, r1, z0, z1):
    return cq.Workplane(cq.Solid.makeCone(r0, r1, z1-z0, cq.Vector(0, 0, z0), cq.Vector(0, 0, 1)))
def cilx(d, x0, x1): return cq.Workplane("YZ", origin=(x0, 0, EJE_Z)).circle(d/2).extrude(x1-x0)
def caja(x0, x1, y, z0, z1):
    return cq.Workplane("XY").box(x1-x0, 2*y, z1-z0, centered=(False, True, False)).translate((x0, 0, z0))

def contorno(z0, z1, disco=BASE_R):
    """Disco con las tres orejas de fijación."""
    s = cil(disco, z0, z1).rotate((0, 0, 0), (0, 0, 1), 60)   # costura del cilindro dentro de una oreja
    for a in FIJ_ANG:
        o = (cq.Workplane("XY").workplane(offset=z0).center(FIJ_R/2, 0).rect(FIJ_R, 2*OREJA_R)
             .extrude(z1-z0).union(cil(OREJA_R, z0, z1, FIJ_R)))
        s = s.union(o.rotate((0, 0, 0), (0, 0, 1), a))
    return s

def base():
    b = contorno(0, OREJA_E).union(cil(BASE_R, 0, BASE_E).rotate((0, 0, 0), (0, 0, 1), 60)).union(cil(CUELLO_R, -CUELLO_L, 1))
    z0 = -CUELLO_L + LABIO + FILO
    b = b.cut(cil(VENTANA_R, -CUELLO_L-1, 0)).cut(cono(VENTANA_R+LABIO, VENTANA_R, -CUELLO_L, z0-FILO))
    b = b.cut(cono(VENTANA_R, ALOJ_R, z0, z0+ALOJ_R-VENTANA_R)).cut(cil(ALOJ_R, z0+ALOJ_R-VENTANA_R, BASE_E+1))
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
    j = contorno(-JT_E, 0).cut(cil(CUELLO_R+0.5, -JT_E-1, 1))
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
def cano(): return cilx(CANO_D, TOPE_X, 80).cut(cilx(CANO_D-3, 0, 90))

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
        cq.exporters.export(q, os.path.join(out, f"CapsulaSensor_ver1_{n}.stl"), tolerance=0.02, angularTolerance=0.1)
    A = cq.Assembly(name="CapsulaSensor_ver1")
    for n, c in (("Base", "steelblue"), ("Campana", "lightgray"), ("Prensa", "goldenrod"), ("Junta", "tomato"),
                 ("Junta_Tanque", "tomato")): A.add(P[n], name=n, color=cq.Color(c))
    A.export(os.path.join(out, "CapsulaSensor_ver1.step"))
