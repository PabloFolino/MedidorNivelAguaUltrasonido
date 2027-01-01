"""Caja estanca para la fuente de 220 V a 3,3 V y el ESP-01, versión 1. Medidas en mm.
Uso: pip install cadquery ; python caja_fuente_ver1.py carpeta_de_salida
Eje X: de la boca del caño (hacia la caja del sensor, X<0) a la entrada de 220 V (X>LX).
Interior: X de 0 a LX. Y=0: eje del caño. Z=0: cara de apoyo de la caja, sobre la cuña."""
import sys, math, os
import cadquery as cq

# ---- MEDIR ANTES DE IMPRIMIR ----------------------------------------------
FTE_L, FTE_A, FTE_H = 24.8, 18.8, 14.0    # fuente: largo, ancho con las patitas y alto total (dato de un vendedor)
FTE_PCB = 1.6                             # espesor de su placa (supuesto)
FTE_CUERPO = 15.0                         # ancho sin las patitas (medido sobre la foto)
ESP_L, ESP_A, ESP_PCB = 24.8, 14.3, 1.0   # ESP-01
CANO_D = 16.5                             # diámetro exterior del caño
PRENSA_D = 15.5                           # agujero para el prensacables PG9 (cable redondo de 4 a 8 mm)
CAIDA_10 = 2.5                            # cuánto baja la tapa del tanque cada 10 mm (10 mm en 40: estimado de fotos)
DISCO_TAPA_R = 110.0                      # radio del disco central plano de la tapa
# ---- Ubicación sobre la tapa ------------------------------------------------
EJE_TAPA = 28.0                           # altura del caño sobre el disco central, igual que CajaJSN_ver2
CUNA_MIN = 5.0                            # espesor de la cuña sobre el disco
CANO_VISTO = 30.0
POS_X = 54.0 + CANO_VISTO + 21.0          # del centro de la tapa al interior de esta caja: 105
# ---- Caja -------------------------------------------------------------------
PARED, PISO, TAPA_E = 3.0, 3.0, 4.0
LV, TABIQUE, HV = 42.0, 3.0, 56.0         # compartimiento del ESP, tabique y compartimiento de 220 V
LX, LY, LZ, R_INT = LV+TABIQUE+HV, 66.0, 44.0, 4.0
H = PISO + LZ
EJE_Z = EJE_TAPA - CUNA_MIN               # 23
JUEGO_CANO, BOCA_L, BOCA_D, PASO_D = 0.3, 18.0, 24.0, 14.0
PRENSA_Y = 14.0                           # el cable entra derecho a la bornera
RAN_IN, RAN_A, RAN_P, REBORDE = 1.8, 3.6, 2.2, 7.2
JUNTA_A, JUNTA_H = 2.6, 2.9
TORN_PILOTO, TORN_PASO, LOBULO_R = 2.5, 3.4, 5.0
PIE_X0, PIE_X1, PIE_Y, PIE_E = -8.0, LX+8.0, 108.0, 5.0
FIJ = [(x, s*46.2) for x in (14.5, LX-14.5) for s in (1, -1)]      # M4 a la cuña
FIJ_D, FIJ_PIL = 4.5, 3.4
# ---- Bandejas -----------------------------------------------------------------
APOYO_H, BAND_E = 4.0, 2.5
BZ = PISO + APOYO_H + BAND_E              # cara de arriba de las bandejas: 9,5
BL = (1.0, LV-1.0)                        # bandeja del ESP, en X
BH = (LV+TABIQUE+1.0, LX-9.0)             # bandeja de la fuente; deja lugar a la tuerca del prensacables
BT_L = [(36.5, -28.0), (5.5, 28.0)]       # tornillos de las bandejas
BT_H = [(50.0, 28.5), (88.0, -28.0)]
FTE_X, FTE_Y0, FTE_Z = LV+TABIQUE+6.5, -28.0, BZ+5.0    # esquina de la fuente (salida 3,3 V, borde de atrás)
BOR_X, BOR_Y, BOR_L, BOR_A, BOR_H = 59.0, 14.0, 20.0, 30.0, 15.0   # bornera de 3 polos (supuesta)
ESP_X, ESP_Y0, ESP_Z = 21.0, -31.0, BZ+9.0    # centro en X; el borde de la antena mira a -Y
TRABA_E, TRABA_A, GANCHO, LUZ = 1.4, 6.0, 1.0, 0.2

WP = cq.Workplane
def bx(x0, x1, y0, y1, z0, z1):
    return WP("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cil(x, y, d, z0, h): return WP("XY").workplane(offset=z0).center(x, y).circle(d/2).extrude(h)
def cilx(d, x0, x1, y=0): return WP("YZ", origin=(x0, 0, EJE_Z)).center(y, 0).circle(d/2).extrude(x1-x0)
def rr(off, z0, h):
    """Contorno interior desplazado 'off'."""
    return (WP("XY").workplane(offset=z0).center(LX/2, 0).rect(LX+2*off, LY+2*off).extrude(h)
            .edges("|Z").fillet(R_INT+off))
k = 13.3*math.sqrt(.5)
TORN = [(LX/2+sx*(LX/2-R_INT+k), sy*(LY/2-R_INT+k)) for sx in (1, -1) for sy in (1, -1)] \
     + [(LX*f, s*(LY/2+9.2)) for f in (1/3, 2/3) for s in (1, -1)]
def lobulos(z0, h, cartela=False):
    out = None
    for n, (x, y) in enumerate(TORN):
        if n < 4:
            ix = LX/2+math.copysign(LX/2-R_INT+3.5, x-LX/2); iy = math.copysign(LY/2-R_INT+3.5, y)
        else: ix, iy = x, math.copysign(LY/2+1.5, y)
        L = math.hypot(x-ix, y-iy); a = math.degrees(math.atan2(y-iy, x-ix))
        s = (WP("XY").workplane(offset=z0).center((x+ix)/2, (y+iy)/2)
             .transformed(rotate=(0, 0, a)).slot2D(L+2*LOBULO_R, 2*LOBULO_R).extrude(h))
        if cartela:                # pendiente a 45 grados: no necesita soportes
            p = (WP("XZ").polyline([(-20, z0), (L+LOBULO_R-h+16, z0), (L+LOBULO_R+.01, z0+h-16),
                 (L+LOBULO_R+.01, z0+h), (-20, z0+h)]).close().extrude(8, both=True))
            s = s.intersect(p.rotate((0, 0, 0), (0, 0, 1), a).translate((ix, iy, 0)))
        out = s if out is None else out.union(s)
    return out
def pie(z0, h):
    return (WP("XY").workplane(offset=z0).center((PIE_X0+PIE_X1)/2, 0).rect(PIE_X1-PIE_X0, PIE_Y)
            .extrude(h).edges("|Z").fillet(10))

def base():
    t = REBORDE-PARED
    b = rr(PARED, 0, H).union(rr(REBORDE, H-5-t, 5+t).faces("<Z").chamfer(t))
    b = b.union(lobulos(H-28, 28, True)).union(pie(0, PIE_E))
    x1 = -PARED-BOCA_L
    b = b.union(cilx(BOCA_D, x1, -0.5)).union(bx(x1, -0.5, -BOCA_D/2, BOCA_D/2, 0, EJE_Z))
    b = b.cut(rr(0, PISO, LZ+1))
    b = b.cut(cilx(PASO_D, -PARED-1, 1)).cut(cilx(CANO_D+JUEGO_CANO, x1-1, -PARED))
    r = (CANO_D+JUEGO_CANO)/2     # chaflán para el cordón de sellador
    b = b.cut(WP(cq.Solid.makeCone(r+1.5, r, 1.5, cq.Vector(x1, 0, EJE_Z), cq.Vector(1, 0, 0))))
    b = b.cut(cilx(PRENSA_D, LX-1, LX+PARED+1, PRENSA_Y))
    # tabique entre 220 V y 3,3 V, hasta 0,4 mm de la tapa; una sola abertura, arriba, para los 2 cables de 3,3 V
    tb = bx(LV, LV+TABIQUE, -LY/2-0.5, LY/2+0.5, PISO-0.5, H-0.4)
    for s in (1, -1): tb = tb.cut(bx(LV-1, LV+TABIQUE+1, *sorted((s*(LY/2-2.8), s*(LY/2+2))), H-2.5, H+1))
    b = b.union(tb.cut(bx(LV-1, LV+TABIQUE+1, -24, -16, H-7, H+1)))
    for x, y in AP: b = b.union(cil(x, y, 8, PISO-0.5, APOYO_H+0.5))
    for x, y in BT_L+BT_H: b = b.cut(cil(x, y, TORN_PILOTO, 1.5, 9))    # el piso queda cerrado
    b = b.cut(rr(RAN_IN+RAN_A, H-RAN_P, RAN_P+1).cut(rr(RAN_IN, H-RAN_P-1, RAN_P+3)))
    for x, y in TORN: b = b.cut(cil(x, y, TORN_PILOTO, H-12, 13))
    for x, y in FIJ: b = b.cut(cil(x, y, FIJ_D, -1, PIE_E+2))
    return b.clean()
AP = BT_L + BT_H + [(5.5, -28.0), (36.5, 28.0), (50.0, -28.0), (88.0, 28.5)]

def tapa():
    t = rr(REBORDE, H, TAPA_E).union(lobulos(H, TAPA_E))
    t = t.union(rr(-0.3, H-2, 2.5).cut(rr(-2.3, H-3, 3)))
    for x, y in TORN: t = t.cut(cil(x, y, TORN_PASO, H-1, TAPA_E+2))
    for s, tam, y in (("PELIGRO", 11, 9), ("220 V", 15, -9)):
        t = t.cut(WP("XY").workplane(offset=H+TAPA_E-0.8).center(LX/2, y).text(s, tam, 2, font="DejaVu Sans", kind="bold"))
    return t

def junta():
    m = RAN_IN+RAN_A/2
    return rr(m+JUNTA_A/2, H-RAN_P, JUNTA_H).cut(rr(m-JUNTA_A/2, H-RAN_P-1, JUNTA_H+2))

def placa_bandeja(X, tornillos):
    b = bx(X[0], X[1], -LY/2+.6, LY/2-.6, BZ-BAND_E, BZ).edges("|Z").fillet(3.5)
    for x, y in tornillos: b = b.cut(cil(x, y, TORN_PASO, 0, 20))
    return b
def ranuras(b, x, y, sep, eje="Y"):
    """Par de ranuras para un precinto de hasta 3,6 mm."""
    for s in (1, -1):
        dx, dy = (0, s*sep/2) if eje == "Y" else (s*sep/2, 0)
        a, c = (4.4, 2.0) if eje == "Y" else (2.0, 4.4)
        b = b.cut(bx(x+dx-a/2, x+dx+a/2, y+dy-c/2, y+dy+c/2, 0, 20))
    return b

def bandeja_fuente():
    b = placa_bandeja(BH, BT_H)
    x0, x1, y0, y1 = FTE_X, FTE_X+FTE_L, FTE_Y0, FTE_Y0+FTE_A; j = LUZ; zt = FTE_Z+FTE_PCB+1.0
    for sx, xe in ((-1, x0), (1, x1)):           # cuatro esquinas que la encierran
        for sy, ye in ((-1, y0), (1, y1)):
            ex, ey = xe+sx*j, ye+sy*j
            b = b.union(bx(*sorted((ex, ex+sx*2)), *sorted((ey+sy*2, ey-sy*4)), BZ-.5, zt))
            b = b.union(bx(*sorted((ex+sx*2, ex-sx*(2.5 if sy < 0 else 1.5))), *sorted((ey, ey+sy*2)), BZ-.5, zt))
        # apoyos: solo las dos esquinas de atrás, donde la placa no tiene soldaduras
        b = b.union(bx(*sorted((xe+sx*1, xe-sx*1.5)), y0-1, y0+1.2, BZ-.5, FTE_Z))
    yc = y0+FTE_CUERPO                           # tercer apoyo: borde de adelante, entre 220 V y 3,3 V
    xm = x0+7.4
    b = b.union(bx(xm-2.4, xm+2.4, yc-1.5, yc+2.5, BZ-.5, FTE_Z))
    b = ranuras(b, x0+12.5, y0+FTE_CUERPO/2, FTE_CUERPO+4)   # precinto por encima del transformador
    b = ranuras(b, BOR_X+BOR_L/2, BOR_Y, BOR_A+1.9)                 # precinto de la bornera
    for s in (1, -1):                            # topes de la bornera
        xe = BOR_X+BOR_L/2+s*(BOR_L/2+0.3)
        for y in (BOR_Y-5, BOR_Y+5): b = b.union(bx(*sorted((xe, xe+s*2)), y-1.5, y+1.5, BZ-.5, BZ+3))
    return b.clean()

def traba(x, y0, zb, t, s):
    """Traba flexible en la cara x; s: hacia dónde queda la placa. La cara inclinada aprieta placas de t±0,3."""
    zl = zb+t-0.3
    p = [(0, BZ-.5), (-s*TRABA_E, BZ-.5), (-s*TRABA_E, zl+1.0), (-s*0.4, zl+GANCHO+1.8), (0, zl+GANCHO+1.8), (s*GANCHO, zl+GANCHO+.4), (s*GANCHO, zl+GANCHO), (0, zl)]
    return WP("XZ", origin=(x, y0+TRABA_A, 0)).polyline(p).close().extrude(TRABA_A)

def bandeja_esp():
    b = placa_bandeja(BL, BT_L)
    y0, y1 = ESP_Y0, ESP_Y0+ESP_L; zt = ESP_Z+ESP_PCB+1.0
    for s in (1, -1):
        xe = ESP_X+s*ESP_A/2; ex = xe+s*LUZ
        for sy, ye in ((-1, y0), (1, y1)):
            ey = ye+sy*LUZ
            if sy > 0: b = b.union(bx(*sorted((ex+s*2, ex-s*2.0)), ey, ey+2, BZ-.5, zt))
            else:      b = b.union(bx(*sorted((ex+s*2, ex-s*2.0)), ey-.8, ey, BZ-.5, zt))
            b = b.union(bx(*sorted((ex, ex+s*2)), *sorted((ey, ey-sy*3.5)), BZ-.5, zt))
            b = b.union(bx(*sorted((xe+s*1, xe-s*1.0)), *sorted((ye+sy*1, ye-sy*3)), BZ-.5, ESP_Z))
        b = b.union(traba(ex, (y0+y1)/2-TRABA_A/2, ESP_Z, ESP_PCB, -s))
    for x, y in ((12.0, 17.0), (28.0, 17.0)): b = ranuras(b, x, y, 14)   # regulador o resistencias, si hacen falta
    b = ranuras(b, 21.0, 2.5, 9, "X")                                     # sujeción de los cables del caño
    return b.clean()

# ---- Cuña: lleva la inclinación de la tapa del tanque ------------------------
TAN = CAIDA_10/10.0
ANG = math.degrees(math.atan(TAN))
CUNA_PERNOS = [(x, s*30.0) for x in (40.0, 90.0) for s in (1, -1)]    # M5 a la tapa del tanque
def sup_tapa(dz=0.0, z1=-90.0):
    """Sólido debajo de la superficie de la tapa, en coordenadas de la caja."""
    a, b = DISCO_TAPA_R, 300.0; z = -CUNA_MIN+dz
    return (WP("XZ").moveTo(0, z1).lineTo(b, z1).lineTo(b, z-(b-a)*TAN).lineTo(a, z).lineTo(0, z).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (0, 0, 1), 180).translate((-POS_X, 0, 0)))
def perp(q, x, y):
    """Lleva una pieza hecha en el eje Z, con la tapa en Z=0, al punto (x, y), perpendicular a la tapa."""
    g = math.hypot(x+POS_X, y); az = math.degrees(math.atan2(y, x+POS_X))
    return (q.rotate((0, 0, 0), (0, 1, 0), ANG).rotate((0, 0, 0), (0, 0, 1), az)
            .translate((x, y, -CUNA_MIN-(g-DISCO_TAPA_R)*TAN)))
def cuna():
    c = pie(-45, 45).cut(WP("XY").workplane(offset=-46).center((PIE_X0+PIE_X1)/2, 0)
        .rect(PIE_X1-PIE_X0-20, PIE_Y-36).extrude(47).edges("|Z").fillet(4))
    for x, y in CUNA_PERNOS: c = c.union(cil(x, y, 22, -45, 45))
    for x in (40.0, 90.0): c = c.union(bx(x-5, x+5, -40, 40, -45, 0))
    c = c.cut(sup_tapa())
    for x, y in CUNA_PERNOS:
        c = c.cut(perp(cil(0, 0, 5.5, -10, 60), x, y)).cut(perp(cil(0, 0, 13.0, 5.0, 60), x, y))
    for x, y in FIJ: c = c.cut(cil(x, y, FIJ_PIL, -8.5, 10))
    c = c.cut(bx(PIE_X1-12, PIE_X1+1, -4, 4, -60, -CUNA_MIN-(PIE_X1+POS_X-DISCO_TAPA_R)*TAN+6))   # desagote
    return c.clean()

# ---- Referencias simplificadas --------------------------------------------------
def fuente():
    x0, y0, z = FTE_X, FTE_Y0, FTE_Z; x1 = x0+FTE_L; yc = y0+FTE_CUERPO; zt = z+FTE_PCB
    p = bx(x0, x1, y0, yc, z, zt)
    for a, c in ((x0, x0+4.6), (x1-8.6, x1-6.2), (x1-2.6, x1)): p = p.union(bx(a, c, yc-1, y0+FTE_A, z, zt))
    p = p.union(bx(x0+5.5, x0+16.5, y0+0.8, yc-.8, zt, z+FTE_H)).union(
        WP("XZ", origin=(x1-4, yc-1, zt+3.9)).circle(4).extrude(FTE_CUERPO-2.5))
    return p.union(cil(x0+2.9, yc-4.5, 5, zt, 7))
def bornera():
    b = bx(BOR_X, BOR_X+BOR_L, BOR_Y-BOR_A/2, BOR_Y+BOR_A/2, BZ, BZ+BOR_H)
    for i in (-1, 0, 1): b = b.cut(WP("YZ", origin=(BOR_X-1, BOR_Y+10*i, BZ+6)).circle(1.8).extrude(BOR_L+2))
    return b
def esp01():
    y1 = ESP_Y0+ESP_L; zt = ESP_Z+ESP_PCB; x = ESP_X
    p = bx(x-ESP_A/2, x+ESP_A/2, ESP_Y0, y1, ESP_Z, zt).union(bx(x-3, x+3, ESP_Y0+9, ESP_Y0+15, ESP_Z-1, ESP_Z))
    return p.union(bx(x-5.1, x+5.1, y1-6.0, y1-0.9, zt, zt+2.5))      # pines hacia arriba
def ficha_esp():
    y1 = ESP_Y0+ESP_L; z = ESP_Z+ESP_PCB+2.5
    return bx(ESP_X-5.1, ESP_X+5.1, y1-6.0, y1-0.9, z, z+14)
def prensacables():
    p = cilx(15.2, LX-5, LX+PARED, PRENSA_Y)
    p = p.union(WP("YZ", origin=(LX-5, 0, EJE_Z)).center(PRENSA_Y, 0).polygon(6, 24.0).extrude(5))
    p = p.union(WP("YZ", origin=(LX+PARED, 0, EJE_Z)).center(PRENSA_Y, 0).polygon(6, 24.0).extrude(6))
    return p.union(cilx(18, LX+PARED+6, LX+PARED+20, PRENSA_Y)).cut(cilx(7.2, LX-6, LX+PARED+21, PRENSA_Y))
def tubo(pts, d):
    """Cable que pasa por los puntos dados, con curvas suaves."""
    c = WP("XY").spline([cq.Vector(*p) for p in pts], tangents=None)
    t = c.val().tangentAt(0)
    return WP(cq.Plane(origin=pts[0], normal=t.toTuple())).circle(d/2).sweep(c)
def cables():
    o = {}
    o["Ref_Cable_220"] = cilx(7.0, LX-9, LX+PARED+45, PRENSA_Y)
    zb, xr, xl = BZ+6, BOR_X+BOR_L, BOR_X; ye = FTE_Y0+FTE_A-1.3; zf = FTE_Z+FTE_PCB
    o["Ref_Cable_L"] = tubo([(LX-9, PRENSA_Y+1.8, EJE_Z), (LX-13, 19, EJE_Z-1), (xr+3, 23.6, zb+1), (xr-3, 24, zb)], 2.2)
    o["Ref_Cable_N"] = tubo([(LX-9, PRENSA_Y-1.8, EJE_Z), (LX-13, 9, EJE_Z-1), (xr+3, 4.4, zb+1), (xr-3, 4, zb)], 2.2)
    o["Ref_Fusible"] = tubo([(xl+3, 24, zb), (xl-3, 23, zb), (xl-6, 19, zb), (xl-3, 15, zb), (xl+3, 14, zb)], 3.4)
    o["Ref_Cable_AC1"] = tubo([(xr-3, 14, zb), (xr+3, 12, zb+3), (xr+4, 2, zb+9), (76, -5, zf+7), (FTE_X+FTE_L-1.3, ye, zf)], 2.0)
    o["Ref_Cable_AC2"] = tubo([(xl+3, 4, zb), (xl-3, 2, zb+2), (xl+1, -3.5, zb+7), (66.5, -5.5, zf+6), (FTE_X+FTE_L-7.4, ye, zf)], 2.0)
    for n, x, d in (("GND", FTE_X+3.3, 2.0), ("3V3", FTE_X+1.2, -2.0)):
        o["Ref_Cable_"+n] = tubo([(x, ye, zf), (x-.5, ye-.5, 28), (LV+TABIQUE+4, -17+d, 38), (LV+1.5, -20+d, H-3.6), (35, -18+d, H-6), (30, -10+d, H-5)], 1.5)
    o["Ref_Cable_Sensor"] = tubo([(-20, 0, EJE_Z), (0, 0, EJE_Z), (12, 2, 16), (21, 2.5, 13), (30, 0, 22), (28, -7, 37), (ESP_X, -9.6, ESP_Z+ESP_PCB+16.5)], 3.5)
    return o
def cano(): return cilx(CANO_D, -PARED-BOCA_L-CANO_VISTO-18, -PARED).cut(cilx(CANO_D-3, -99, 0))
CANO_L = CANO_VISTO + 18 + BOCA_L          # 66

def piezas():
    return dict(Base=base(), Tapa=tapa(), Junta=junta(), Bandeja_Fuente=bandeja_fuente(), Bandeja_ESP01=bandeja_esp(), Cuna=cuna())
def refs():
    return dict(Ref_Fuente=fuente(), Ref_Bornera=bornera(), Ref_ESP01=esp01(), Ref_Ficha_ESP=ficha_esp(),
                Ref_Prensacables=prensacables(), Ref_Cano=cano(), **cables())
COLOR = dict(Base="steelblue", Tapa="lightgray", Junta="tomato", Bandeja_Fuente="goldenrod", Bandeja_ESP01="goldenrod", Cuna="gray")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    P = piezas()
    A = cq.Assembly(name="CajaFuente_ver1")
    for n, q in P.items():
        A.add(q, name=n, color=cq.Color(COLOR[n]))
        # la cuña se imprime con la cara plana en la cama, y la tapa con la cara de afuera
        if n in ("Tapa", "Cuna"): q = q.rotate((0, 0, 0), (1, 0, 0), 180)
        q = q.translate((0, 0, -q.val().BoundingBox().zmin))
        cq.exporters.export(q, os.path.join(out, f"CajaFuente_ver1_{n}.stl"), tolerance=0.02, angularTolerance=0.1)
    A.export(os.path.join(out, "CajaFuente_ver1.step"))
