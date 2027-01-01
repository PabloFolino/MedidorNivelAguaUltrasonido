"""Caja estanca para la placa JSN-SR04T (RCWL-1655). Medidas en mm.
Uso: pip install cadquery ; python caja_jsn_ver1.py carpeta_de_salida
Eje X: de la entrada del sensor (-X) a la salida al ESP (+X). Z=0: cara de apoyo."""
import sys, math, os
import cadquery as cq

# ---- Medidas a confirmar con calibre -------------------------------------
PLACA_X, PLACA_Y, PLACA_E = 28.5, 41.0, 1.6
AGUJ_DX, AGUJ_DY = 24.3, 36.0      # entre centros de los agujeros de la placa
CANO_D = 16.5                      # diámetro exterior del caño
# ---- Caja ----------------------------------------------------------------
JUEGO_CANO = 0.3
INT_X, INT_Y, INT_Z, R_INT = 66.0, 50.0, 34.0, 4.0
PARED, PISO, TAPA_E = 3.0, 3.0, 4.0
H = PISO + INT_Z
EJE_Z = 20.0                       # altura del centro de los caños
BOCA_L, BOCA_D, PASO_D = 18.0, 24.0, 13.0
POSTE_H, POSTE_D, POSTE_PILOTO = 15.0, 5.0, 1.6
PLACA_CX = -10.0                   # corrida hacia la entrada: deja lugar a la ficha de 4 pines
RAN_IN, RAN_A, RAN_P, REBORDE = 1.8, 3.6, 2.2, 7.2
JUNTA_A, JUNTA_H = 2.6, 2.9
TORN_PILOTO, TORN_PASO, LOBULO_R = 2.5, 3.4, 5.0
OREJA_X, OREJA_Y, OREJA_E, FIJ_D, FIJ_X, FIJ_Y = 54.0, 45.0, 5.0, 5.0, 19.0, 38.2

def rr(off, z0, h):
    """Rectángulo redondeado: contorno interior desplazado 'off'."""
    return (cq.Workplane("XY").workplane(offset=z0)
            .rect(INT_X + 2*off, INT_Y + 2*off).extrude(h).edges("|Z").fillet(R_INT + off))
def cil(x, y, d, z0, h): return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d/2).extrude(h)
def cilx(d, x0, l): return cq.Workplane("YZ", origin=(x0, 0, EJE_Z)).circle(d/2).extrude(l)

k = 13.3*math.sqrt(.5)
TORN = [(sx*(INT_X/2-R_INT+k), sy*(INT_Y/2-R_INT+k)) for sx in (1, -1) for sy in (1, -1)] \
     + [(0, INT_Y/2+9.2), (0, -INT_Y/2-9.2)]
def lobulos(z0, h):
    out = None
    for x, y in TORN:
        # nervio: del tornillo hacia la pared
        if x: ix, iy = math.copysign(INT_X/2-R_INT+3.5, x), math.copysign(INT_Y/2-R_INT+3.5, y)
        else: ix, iy = 0, math.copysign(INT_Y/2+1.5, y)
        L = math.hypot(x-ix, y-iy); a = math.degrees(math.atan2(y-iy, x-ix))
        s = (cq.Workplane("XY").workplane(offset=z0).center((x+ix)/2, (y+iy)/2)
             .transformed(rotate=(0, 0, a)).slot2D(L+2*LOBULO_R, 2*LOBULO_R).extrude(h))
        out = s if out is None else out.union(s)
    return out
AGUJ = [(PLACA_CX+sx*AGUJ_DX/2, sy*AGUJ_DY/2) for sx in (1, -1) for sy in (1, -1)]

def base():
    t = REBORDE-PARED                 # reborde con pendiente a 45 grados: no necesita soportes
    b = rr(PARED, 0, H).union(rr(REBORDE, H-5-t, 5+t).faces("<Z").chamfer(t))
    b = b.union(lobulos(0, H))
    b = b.union(cq.Workplane("XY").rect(OREJA_X, 2*OREJA_Y).extrude(OREJA_E).edges("|Z").fillet(6))
    for s in (1, -1):
        x0 = s*(INT_X/2+0.5); l = s*(PARED-0.5+BOCA_L)
        boca = cilx(BOCA_D, x0, l).union(
            cq.Workplane("XY").box(abs(l), BOCA_D, EJE_Z, centered=(True, True, False)).translate((x0+l/2, 0, 0)))
        b = b.union(boca)
    b = b.cut(rr(0, PISO, INT_Z+1))
    for s in (1, -1):
        xp = INT_X/2
        b = b.cut(cilx(PASO_D, s*(xp-1), s*(PARED+2)))
        b = b.cut(cilx(CANO_D+JUEGO_CANO, s*(xp+PARED), s*(BOCA_L+1)))
        ext = xp+PARED+BOCA_L     # chaflán para el cordón de sellador
        c = cq.Solid.makeCone((CANO_D+JUEGO_CANO)/2, (CANO_D+JUEGO_CANO)/2+1.5, 1.5,
                              cq.Vector(s*(ext-1.5), 0, EJE_Z), cq.Vector(s, 0, 0))
        b = b.cut(cq.Workplane(c))
    b = b.cut(rr(RAN_IN+RAN_A, H-RAN_P, RAN_P+1).cut(rr(RAN_IN, H-RAN_P-1, RAN_P+3)))
    for x, y in AGUJ:
        p = cil(x, y, POSTE_D, PISO-0.5, POSTE_H+0.5).union(
            cq.Workplane(cq.Solid.makeCone(4.5, POSTE_D/2, 6, cq.Vector(x, y, PISO), cq.Vector(0, 0, 1))))
        b = b.union(p).cut(cil(x, y, POSTE_PILOTO, PISO+POSTE_H-8, 9))
    for x, y in TORN: b = b.cut(cil(x, y, TORN_PILOTO, H-12, 13))
    for x in (FIJ_X, -FIJ_X):
        for y in (FIJ_Y, -FIJ_Y): b = b.cut(cil(x, y, FIJ_D, -1, OREJA_E+2))
    return b.clean()

def tapa():
    t = rr(REBORDE, H, TAPA_E).union(lobulos(H, TAPA_E))
    t = t.union(rr(-0.3, H-2, 2.5).cut(rr(-2.3, H-3, 3)))
    for x, y in TORN: t = t.cut(cil(x, y, TORN_PASO, H-1, TAPA_E+2))
    return t.clean()

def junta():
    m = RAN_IN+RAN_A/2
    return rr(m+JUNTA_A/2, H-RAN_P, JUNTA_H).cut(rr(m-JUNTA_A/2, H-RAN_P-1, JUNTA_H+2))

def placa():
    """Referencia simplificada; la altura de los componentes es estimada."""
    z = PISO+POSTE_H; x1 = PLACA_CX+PLACA_X/2; y0 = -PLACA_Y/2; zt = z+PLACA_E
    p = cq.Workplane("XY").box(PLACA_X, PLACA_Y, PLACA_E, centered=(True, True, False)).translate((PLACA_CX, 0, z))
    for x, y in AGUJ: p = p.cut(cil(x, y, 2.8, z-1, 4))
    bx = lambda u, v, a, b, zz, h: cq.Workplane("XY").box(a, b, h, centered=(True, True, False)).translate((x1-u, y0+v, zz))
    p = p.union(cil(x1-8, y0+5, 7, zt, 12)).union(cil(x1-4.5, y0+10.5, 5, zt, 11))
    p = p.union(bx(19.7, 5, 8, 8, zt, 10)).union(bx(22, 21.5, 4, 10, zt, 1.8))
    p = p.union(bx(1.8, 21, 2.5, 10.2, zt, 2.5))
    for i in range(4): p = p.union(bx(-4, 21+(i-1.5)*2.54, 9.5, .64, zt+1, .64))
    return p.union(bx(28.5-13.4, 41-19.06, 7.4, 9, z-7, 7))   # conector del sensor, cara de atrás

def canos():
    f = lambda s: cilx(CANO_D, s*(INT_X/2+PARED), s*50).cut(cilx(CANO_D-3, s*(INT_X/2), s*60))
    return f(-1), f(1)

def piezas():
    a, b = canos()
    return dict(Base=base(), Tapa=tapa(), Junta=junta(), Ref_Placa=placa(), Ref_Cano_Sensor=a, Ref_Cano_ESP=b)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    P = piezas()
    for n in ("Base", "Tapa", "Junta"):
        q = P[n]
        if n == "Tapa": q = q.rotate((0, 0, 0), (1, 0, 0), 180)      # cara exterior sobre la cama
        q = q.translate((0, 0, -q.val().BoundingBox().zmin))
        cq.exporters.export(q, os.path.join(out, f"CajaJSN_ver1_{n}.stl"), tolerance=0.02, angularTolerance=0.1)
    A = cq.Assembly(name="CajaJSN_ver1")
    for n, c in (("Base", "steelblue"), ("Tapa", "lightgray"), ("Junta", "tomato")): A.add(P[n], name=n, color=cq.Color(c))
    A.export(os.path.join(out, "CajaJSN_ver1.step"))
