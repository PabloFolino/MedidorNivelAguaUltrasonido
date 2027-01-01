"""Cápsula estanca para el sensor (sonda) del JSN-SR04T, para tapa de tanque inclinada. Medidas en mm.
Uso: pip install cadquery ; python capsula_sensor_ver1_1.py carpeta_de_salida
Z=0: superficie de la tapa en el eje del sensor. Z es la vertical; -Z, hacia el agua.
+X apunta al centro de la tapa, donde está la caja de la placa (MEC-002)."""
import sys, math, os
import cadquery as cq

# ---- Medidas a confirmar con calibre --------------------------------------
SENSOR_ARO = 25.0        # diámetro mayor del sensor, en el borde de la cara que emite
SENSOR_CUERPO = 21.5     # diámetro del cuerpo
SENSOR_ALTO = 19.0       # alto total, sin el cable
CANO_D = 16.5            # diámetro exterior del caño
# ---- Tapa del tanque: MEDIR ANTES DE IMPRIMIR ------------------------------
POS_R = 150.0            # del centro de la tapa al centro del sensor
DISCO_TAPA_R = 110.0     # radio del disco central plano
CAIDA = 10.0             # cuánto baja la tapa entre el disco central y el sensor
ESP_TAPA = 5.0           # espesor de la tapa
SUPLEMENTO = 8.0         # placa debajo de la caja MEC-002, para igualar las alturas
CAJA_EJE_Z = 20.0 + SUPLEMENTO   # altura del caño de la caja sobre el disco central
# ---- Alojamiento del sensor -----------------------------------------------
JUEGO_SENSOR = 0.6
ALOJ_R = (SENSOR_ARO + JUEGO_SENSOR)/2
VENTANA_R = 10.5         # abertura por donde emite; el resto del borde lo sostiene
CUELLO_R, CUELLO_L = 17.0, 9.0    # pasa por el agujero de 38 mm de la tapa del tanque
LABIO, FILO = 0.8, 0.6  # abocinado de la salida y espesor del borde que sostiene
# ---- Base -----------------------------------------------------------------
TAN = CAIDA/(POS_R-DISCO_TAPA_R); ANG = math.degrees(math.atan(TAN)); COS = math.cos(math.atan(TAN))
JT_E = 2.0
EJE_Z = CAIDA + CAJA_EJE_Z       # el caño sale horizontal, a la altura del de la caja
EJE_BASE = 18.0                  # del plano de la campana al eje del caño
BASE_R, BASE_E = 41.0, EJE_Z - EJE_BASE    # BASE_E: altura de la cara donde apoya la campana
OREJA_E, FIJ_R, FIJ_D, OREJA_R = 6.3, 54.0, 5.5, 8.5
FIJ_ANG = (50, -50, 105, -105)   # ninguna del lado de la rosca
# ---- Campana --------------------------------------------------------------
INT_R, PARED, TECHO_E, TECHO_Z = 24.0, 5.0, 6.0, BASE_E + 33.0
ALA_R, ALA_E, FALDON_H, FALDON_JUEGO = 44.0, 6.0, 3.4, 0.5
EXT_R, ALTO = INT_R + PARED, TECHO_Z + TECHO_E
TORN_R, TORN_ANG = 36.0, (30, 90, 150, 210, 270, 330)
TORN_PILOTO, TORN_PASO, CABEZA_D, PILOTO_L = 2.5, 3.4, 7.5, 8.0
RAN_R, RAN_A, RAN_P = 28.6, 3.6, 2.2     # ranura de la junta
JUNTA_A, JUNTA_H = 2.6, 2.9
# ---- Boca del caño --------------------------------------------------------
JUEGO_CANO, BOCA_L, BOCA_D, PASO_D, TOPE_X = 0.3, 18.0, 26.0, 13.0, 28.0
BOCA_X = TOPE_X + BOCA_L
# ---- Prensa y junta del tanque --------------------------------------------
PRENSA_R, PRENSA_E, PRENSA_TORN_R, CABLE_D = 22.5, 4.0, 18.0, 9.0
PRENSA_ANG = (60, 180, 300)
PRENSA_LUZ, ESPIGA_R = 1.5, 11.5   # la espiga baja hasta el sensor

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

def tapa_sup(dz, z1=-60.0):
    """Sólido por debajo de la superficie cónica de la tapa, corrida 'dz' en vertical."""
    a = DISCO_TAPA_R; b = 300.0; za = (POS_R-a)*TAN + dz; zb = (POS_R-b)*TAN + dz
    return (cq.Workplane("XZ").moveTo(0, z1).lineTo(b, z1).lineTo(b, zb).lineTo(a, za).lineTo(0, za).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (0, 0, 1), 0).translate((POS_R, 0, 0)))

def inclinado(q, a):
    """Lleva una pieza hecha en el eje Z, con la tapa en Z=0, al punto de fijación 'a', perpendicular a la tapa."""
    x, y = pol(FIJ_R, a)
    d = math.hypot(POS_R-x, y); az = math.degrees(math.atan2(y, x-POS_R))   # rumbo hacia afuera del tanque
    return (q.rotate((0, 0, 0), (0, 1, 0), ANG).rotate((0, 0, 0), (0, 0, 1), az)
            .translate((x, y, (POS_R-d)*TAN)))

def orejas(z0, z1):
    out = None
    for a in FIJ_ANG:
        x, y = pol(FIJ_R, a); az = math.degrees(math.atan2(y, x-POS_R))
        largo = 24.0       # hacia el eje de la cápsula
        o = (cq.Workplane("XY").workplane(offset=z0).center(-largo/2, 0).rect(largo, 2*OREJA_R).extrude(z1-z0)
             .union(cil(OREJA_R, z0, z1))).rotate((0, 0, 0), (0, 0, 1), a-az)
        o = inclinado(o, a)
        out = o if out is None else out.union(o)
    return out

AGUJERO_D = 38.0          # agujero en la tapa, perforado perpendicular a ella
JV = JT_E/COS             # junta, medida en vertical

def base():
    b = cil(BASE_R, -30, BASE_E).union(orejas(-3, JT_E+OREJA_E)).cut(tapa_sup(JV))
    b = b.union(cil(CUELLO_R, -CUELLO_L, BASE_E-3))
    z0 = -CUELLO_L + LABIO + FILO
    b = b.cut(cil(VENTANA_R, -CUELLO_L-1, 0)).cut(cono(VENTANA_R+LABIO, VENTANA_R, -CUELLO_L, z0-FILO))
    b = b.cut(cono(VENTANA_R, ALOJ_R, z0, z0+ALOJ_R-VENTANA_R)).cut(cil(ALOJ_R, z0+ALOJ_R-VENTANA_R, BASE_E+1))
    for a in FIJ_ANG:
        b = b.cut(inclinado(cil(FIJ_D/2, -10, 40), a)).cut(inclinado(cil(6.0, JT_E+OREJA_E, 40), a))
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
    z = BASE_E + PRENSA_LUZ
    p = cil(PRENSA_R, z, z+PRENSA_E).union(cil(ESPIGA_R, SENSOR_Z1, z+1))
    p = p.cut(cil(CABLE_D/2, SENSOR_Z1-1, z+PRENSA_E+1)).cut(caja(0, PRENSA_R+1, CABLE_D/2, SENSOR_Z1-1, z+PRENSA_E+1))
    for a in PRENSA_ANG: p = p.cut(cil(TORN_PASO/2, z-1, z+PRENSA_E+1, *pol(PRENSA_TORN_R, a)))
    return p.clean()

def junta():
    return cil(RAN_R+JUNTA_A/2, BASE_E+RAN_P-JUNTA_H, BASE_E+RAN_P).cut(cil(RAN_R-JUNTA_A/2, 0, 90))

def junta_tanque():
    """Apoyada en la tapa, para el conjunto."""
    j = cil(BASE_R, -30, 40).union(orejas(-3, 12)).intersect(tapa_sup(JV)).cut(tapa_sup(0))
    j = j.cut(cil(AGUJERO_D/2/COS, -30, 40))
    for a in FIJ_ANG: j = j.cut(inclinado(cil(FIJ_D/2, -10, 40), a))
    return j

def junta_plana():
    """La misma junta desarrollada en plano: para imprimir y para marcar la tapa. +X, hacia el centro."""
    def des(x, y):
        """Desarrollo del cono de la tapa."""
        d = math.hypot(POS_R-x, y); az = math.atan2(y, POS_R-x)*COS; L = d/COS; L0 = POS_R/COS
        return L0-L*math.cos(az), L*math.sin(az)
    pts = [des(*pol(BASE_R, a)) for a in range(0, 360, 5)]
    j = cq.Workplane("XY").spline(pts, periodic=True).close().extrude(JT_E)
    for a in FIJ_ANG:
        x, y = des(*pol(FIJ_R, a)); g = math.degrees(math.atan2(y, x)); L = math.hypot(x, y)
        o = cq.Workplane("XY").center(L-12, 0).rect(24, 2*OREJA_R).extrude(JT_E).union(cil(OREJA_R, 0, JT_E, L))
        j = j.union(o.rotate((0, 0, 0), (0, 0, 1), g))
    for a in FIJ_ANG: j = j.cut(cil(FIJ_D/2, -1, JT_E+1, *des(*pol(FIJ_R, a))))
    return j.cut(cil(AGUJERO_D/2, -1, JT_E+1))

def suplemento():
    """Placa para levantar la caja MEC-002. Se dibuja en su lugar, sobre el disco central."""
    p = (cq.Workplane("XY").rect(110, 94).extrude(SUPLEMENTO).edges("|Z").fillet(10)
         .faces(">Z").edges().chamfer(1))
    for x in (19, -19):
        for y in (38.2, -38.2): p = p.cut(cil(FIJ_D/2, -1, SUPLEMENTO+1, x, y))
    return p.translate((POS_R, 0, CAIDA))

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
CANO_L = POS_R - 54.0 - BOCA_X + 2*BOCA_L     # hasta el tope de la caja MEC-002
def cano(): return cilx(CANO_D, TOPE_X, TOPE_X+CANO_L).cut(cilx(CANO_D-3, 0, TOPE_X+CANO_L+5))

def piezas():
    return dict(Base=base(), Campana=campana(), Prensa=prensa(), Junta=junta(), Junta_Tanque=junta_tanque(), Suplemento=suplemento(),
                Ref_Sensor=sensor(), Ref_Cano=cano())

# se imprimen dadas vuelta
INVERTIR = ("Base", "Campana", "Prensa")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    P = piezas(); P["Junta_Tanque"] = junta_plana(); P["Probador"] = probador()
    for n, q in P.items():
        if n.startswith("Ref_"): continue
        if n in INVERTIR: q = q.rotate((0, 0, 0), (1, 0, 0), 180)
        q = q.translate((0, 0, -q.val().BoundingBox().zmin))
        cq.exporters.export(q, os.path.join(out, f"CapsulaSensor_ver1.1_{n}.stl"), tolerance=0.02, angularTolerance=0.1)
    P["Junta_Tanque"] = junta_tanque()
    A = cq.Assembly(name="CapsulaSensor_ver1.1")
    for n, c in (("Base", "steelblue"), ("Campana", "lightgray"), ("Prensa", "goldenrod"), ("Junta", "tomato"),
                 ("Junta_Tanque", "tomato"), ("Suplemento", "lightgray")): A.add(P[n], name=n, color=cq.Color(c))
    A.export(os.path.join(out, "CapsulaSensor_ver1.1.step"))
