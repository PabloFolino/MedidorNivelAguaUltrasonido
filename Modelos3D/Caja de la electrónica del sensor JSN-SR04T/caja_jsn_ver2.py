"""Caja estanca para la placa JSN-SR04T, versión 2: tanque chico. Medidas en mm.
Incluye el suplemento de 8 mm y lugar para la ficha del sensor debajo de la placa.
La tapa y la junta son las de la versión 1, sin cambios.
Uso: pip install cadquery ; python caja_jsn_ver2.py carpeta_de_salida
Eje X: de la entrada del sensor (-X) a la salida al ESP (+X). Z=0: cara de apoyo."""
import sys, math, os
import cadquery as cq

# ---- Medidas a confirmar con calibre -------------------------------------
PLACA_X, PLACA_Y, PLACA_E = 28.5, 41.0, 1.6
AGUJ_DX, AGUJ_DY = 24.3, 36.0      # entre centros de los agujeros de la placa
CANO_D = 16.5                      # diámetro exterior del caño
COMP_H = 13.0                      # componente más alto (la bobina), desde la placa
FICHA_L = 27.0                     # de la placa al final del refuerzo de la ficha del sensor
CABLE_D, CABLE_R = 3.0, 10.5       # diámetro y radio de curva mínimo del cable (foto del usuario)
# ---- Caja ----------------------------------------------------------------
JUEGO_CANO = 0.3
PARED, PISO, TAPA_E = 3.0, 3.0, 4.0
SUPLEMENTO = 8.0                   # incluido en la base: sube el caño, y el hueco queda libre adentro
POSTE_H = FICHA_L + CABLE_R + CABLE_D/2 + 2.0      # 41
INT_X, INT_Y, R_INT = 66.0, 50.0, 4.0
INT_Z = POSTE_H + PLACA_E + COMP_H + 3.4           # 59; deja 3,4 mm hasta la tapa
H = PISO + INT_Z
EJE_Z = 20.0 + SUPLEMENTO                       # altura del centro de los caños
BOCA_L, BOCA_D, PASO_D = 18.0, 24.0, 14.0
POSTE_D, POSTE_PILOTO = 5.0, 1.6
PLACA_CX = -1.5                   # deja lugar a la curva del cable de un lado y a la ficha de 4 pines del otro
RAN_IN, RAN_A, RAN_P, REBORDE = 1.8, 3.6, 2.2, 7.2
JUNTA_A, JUNTA_H = 2.6, 2.9
TORN_PILOTO, TORN_PASO, LOBULO_R = 2.5, 3.4, 5.0
PIE_X, PIE_Y, PIE_E, FIJ_D, FIJ_X, FIJ_Y = 110.0, 94.0, 5.0, 5.5, 19.0, 38.2   # pie: contorno del suplemento

def rr(off, z0, h):
    """Rectángulo redondeado: contorno interior desplazado 'off'."""
    return (cq.Workplane("XY").workplane(offset=z0)
            .rect(INT_X + 2*off, INT_Y + 2*off).extrude(h).edges("|Z").fillet(R_INT + off))
def cil(x, y, d, z0, h): return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d/2).extrude(h)
def cilx(d, x0, l): return cq.Workplane("YZ", origin=(x0, 0, EJE_Z)).circle(d/2).extrude(l)

k = 13.3*math.sqrt(.5)
TORN = [(sx*(INT_X/2-R_INT+k), sy*(INT_Y/2-R_INT+k)) for sx in (1, -1) for sy in (1, -1)] \
     + [(0, INT_Y/2+9.2), (0, -INT_Y/2-9.2)]
def lobulos(z0, h, cartela=False):
    out = None
    for x, y in TORN:
        # nervio: del tornillo hacia la pared
        if x: ix, iy = math.copysign(INT_X/2-R_INT+3.5, x), math.copysign(INT_Y/2-R_INT+3.5, y)
        else: ix, iy = 0, math.copysign(INT_Y/2+1.5, y)
        L = math.hypot(x-ix, y-iy); a = math.degrees(math.atan2(y-iy, x-ix))
        s = (cq.Workplane("XY").workplane(offset=z0).center((x+ix)/2, (y+iy)/2)
             .transformed(rotate=(0, 0, a)).slot2D(L+2*LOBULO_R, 2*LOBULO_R).extrude(h))
        if cartela:                # debajo de los 16 mm del tornillo, pendiente a 45 grados hasta la pared
            p = (cq.Workplane("XZ").polyline([(-20, z0), (L+LOBULO_R-h+16, z0), (L+LOBULO_R+.01, z0+h-16),
                 (L+LOBULO_R+.01, z0+h), (-20, z0+h)]).close().extrude(8, both=True))
            s = s.intersect(p.rotate((0, 0, 0), (0, 0, 1), a).translate((ix, iy, 0)))
        out = s if out is None else out.union(s)
    return out
AGUJ = [(PLACA_CX+sx*AGUJ_DX/2, sy*AGUJ_DY/2) for sx in (1, -1) for sy in (1, -1)]

def base():
    t = REBORDE-PARED                 # reborde con pendiente a 45 grados: no necesita soportes
    b = rr(PARED, 0, H).union(rr(REBORDE, H-5-t, 5+t).faces("<Z").chamfer(t))
    b = b.union(lobulos(H-30, 30, cartela=True))
    b = b.union(cq.Workplane("XY").rect(PIE_X, PIE_Y).extrude(PIE_E).edges("|Z").fillet(10))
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
        z1 = PISO+POSTE_H; w = math.copysign(INT_Y/2+1, y)
        # separador de 5 mm arriba y 8 abajo, unido a la pared por un nervio para que no se quiebre
        p = cil(x, y, POSTE_D, PISO-0.5, POSTE_H+0.5).union(cil(x, y, 8, PISO-0.5, POSTE_H-9.5)).union(
            cq.Workplane(cq.Solid.makeCone(4, POSTE_D/2, 3, cq.Vector(x, y, z1-10), cq.Vector(0, 0, 1))))
        p = p.union(cq.Workplane("XY").box(3, abs(w-y), POSTE_H-0.5, centered=(True, True, False))
                    .translate((x, (w+y)/2, PISO-0.5)))
        b = b.union(p).cut(cil(x, y, POSTE_PILOTO, z1-8, 9))
    for x, y in TORN: b = b.cut(cil(x, y, TORN_PILOTO, H-12, 13))
    for x in (FIJ_X, -FIJ_X):
        for y in (FIJ_Y, -FIJ_Y): b = b.cut(cil(x, y, FIJ_D, -1, PIE_E+2))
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
    """Referencia simplificada; alturas estimadas de las fotos."""
    z = PISO+POSTE_H; x1 = PLACA_CX+PLACA_X/2; y0 = -PLACA_Y/2; zt = z+PLACA_E
    p = cq.Workplane("XY").box(PLACA_X, PLACA_Y, PLACA_E, centered=(True, True, False)).translate((PLACA_CX, 0, z))
    for x, y in AGUJ: p = p.cut(cil(x, y, 2.8, z-1, 4))
    bx = lambda u, v, a, b, zz, h: cq.Workplane("XY").box(a, b, h, centered=(True, True, False)).translate((x1-u, y0+v, zz))
    p = p.union(cil(x1-8, y0+5, 7, zt, 10)).union(cil(x1-4.5, y0+10.5, 5, zt, 9))
    p = p.union(bx(19.7, 5, 9, 9, zt, COMP_H)).union(bx(22, 21.5, 4, 10, zt, 1.8))
    p = p.union(bx(1.8, 21, 2.5, 10.2, zt, 2.5))
    for i in range(4): p = p.union(bx(-4, 21+(i-1.5)*2.54, 9.5, .64, zt+1, .64))
    return p.union(bx(28.5-13.4, 41-19.06, 7.4, 9, z-7, 7))   # conector del sensor, cara de atrás

CON_X, CON_Y = PLACA_CX+PLACA_X/2-13.4, 1.4      # centro del conector del sensor
def ficha():
    """Ficha moldeada del sensor, y el cable doblado hasta la boca con radio CABLE_R."""
    z = PISO+POSTE_H
    f = cq.Workplane("XY").box(7, 9, 11.6, centered=(True, True, False)).translate((CON_X, CON_Y, z-19.6))
    f = f.union(cq.Workplane("XY", origin=(CON_X, CON_Y, z-23.2)).rect(5, 5).workplane(offset=3.6).rect(7, 9).loft(ruled=True))
    f = f.union(cil(CON_X, CON_Y, 5, z-FICHA_L, 4.5))
    R, x, zz = CABLE_R, CON_X, z-FICHA_L
    q = math.sqrt(.5)*R
    ruta = (cq.Workplane("XZ", origin=(0, CON_Y, 0)).moveTo(x, zz)
            .threePointArc((x-R+q, zz-q), (x-R, zz-R)).threePointArc((x-R-q, zz-R+R-q), (x-2*R, zz))
            .lineTo(x-2*R, EJE_Z-R).threePointArc((x-2*R-R+q, EJE_Z-R+q), (x-3*R, EJE_Z)).lineTo(-INT_X/2-20, EJE_Z))
    return f, cq.Workplane("XY", origin=(x, CON_Y, zz)).circle(CABLE_D/2).sweep(ruta)

def ficha_esp():
    return (cq.Workplane("XY").box(14, 10.2, 2.5, centered=(False, True, False))
            .translate((PLACA_CX+PLACA_X/2+0.1, .5, PISO+POSTE_H+PLACA_E)))

def canos():
    f = lambda s: cilx(CANO_D, s*(INT_X/2+PARED), s*50).cut(cilx(CANO_D-3, s*(INT_X/2), s*60))
    return f(-1), f(1)

def piezas():
    a, b = canos(); f, k = ficha()
    return dict(Base=base(), Tapa=tapa(), Junta=junta(), Ref_Placa=placa(), Ref_Ficha=f, Ref_Cable=k, Ref_Ficha_ESP=ficha_esp(), Ref_Cano_Sensor=a, Ref_Cano_ESP=b)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    P = piezas()
    # solo cambia la base: la tapa y la junta ya impresas de la versión 1 sirven
    cq.exporters.export(P["Base"], os.path.join(out, "CajaJSN_ver2_Base.stl"), tolerance=0.02, angularTolerance=0.1)
    A = cq.Assembly(name="CajaJSN_ver2")
    for n, c in (("Base", "steelblue"), ("Tapa", "lightgray"), ("Junta", "tomato")): A.add(P[n], name=n, color=cq.Color(c))
    A.export(os.path.join(out, "CajaJSN_ver2.step"))
