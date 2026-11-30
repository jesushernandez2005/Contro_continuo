"""
Péndulo invertido con rueda de reacción — v3 (materiales reales de Jesús)
  - Motor rueda: iPower GM4108 (con encoder integrado)
  - Encoder pivote: CUI AMT103 con manga de 8 mm
  - Pivote: flecha de acero Ø8 mm sobre 2 baleros 608
  - Rueda: Ø150 mm, con 8 barrenos en el aro para tornillos M5 de ajuste de masa
  - Electrónica: Arduino UNO + shield FOC (IR2104) en caja integrada a la base
Unidades: mm.  Eje de giro = Y.  Péndulo en el plano XZ, apuntando a +Z.
Lado +Y = frente (brazo, motor, rueda).  Lado -Y = atrás (encoder, caja).
"""
import cadquery as cq
import math, os, itertools

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salida")

# ============================ PARÁMETROS ============================
# --- GM4108 (medido) ---
GM_D = 47.1
GM_H_CUERPO = 30.0          # alto SIN cabezas de tornillo (32.6 total medido)  <- VERIFICAR
GM_CABEZA_H = 2.6           # lo que sobresalen las cabezas allen de la base
GM_CENTRO_D, GM_CENTRO_PROF = 7.8, 22.4
GM_PCD_ROTOR = 30.0         # círculo de tornillos de la cara que gira           <- VERIFICAR
GM_PCD_BASE = 30.0          # círculo de barrenos roscados de la base (estator)  <- VERIFICAR
GM_PCD_CABEZAS = 39.0       # círculo de las cabezas allen que sobresalen        (estimado)
M25_PASADO, M25_CABEZA = 2.8, 5.0

# --- 608 ---
B608_D, B608_d, B608_B = 22.0, 8.0, 7.0
B608_ALOJ = 22.15           # alojamiento a presión en impresión (ajusta a tu impresora)

# --- Flecha ---
EJE_D = 8.0
EJE_AJUSTE = 8.15           # barreno para la flecha en piezas impresas

# --- AMT103 (hoja de datos) ---
AMT_W, AMT_L, AMT_H = 28.6, 34.2, 15.3
AMT_TORN_R = (7.6, 10.0)    # ranuras radiales: cubren patrones de 16 mm y 19.05 mm

# --- Geometría general ---
Z_PIV = 50.0
BRAZO_L = 140.0
Z_RUE = Z_PIV + BRAZO_L
RUEDA_D = 150.0
RUEDA_ARO_RAD, RUEDA_ARO_ANCHO = 10.0, 14.0
TORRE_T = 18.0              # dos 608 espalda con espalda + 4 mm de hombro

# Posiciones en Y (derivadas)
Y_BRAZO0 = 1.0                              # brazo empieza 1 mm frente a la torre
Y_MONT = 9.0                                # cara del brazo donde asienta la base del GM4108
Y_ROTOR = Y_MONT + GM_H_CUERPO              # cara del rotor (donde atornilla la rueda)
Y_PLACA_AMT = (-30.0, -26.0)                # placa soporte del encoder
Y_EJE = (-41.0, 15.0)                       # flecha: 56 mm

# Caja electrónica
CAJA_X = (-45.0, 45.0)
CAJA_Y = (-127.0, -55.0)
CAJA_PARED = 2.5
CAJA_ALTO = 48.0
BASE_T = 6.0
UNO_W, UNO_H = 68.6, 53.3
UNO_HOYOS = [(13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56)]
STANDOFF_H = 5.0

# ============================ helpers ============================
def cyl(r, y0, y1, x=0.0, z=0.0):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0)))

def cylz(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1)))

def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def circulo(pcd, z, n=4, a0=45.0):
    return [(pcd / 2 * math.cos(math.radians(a0 + 360 / n * i)),
             z + pcd / 2 * math.sin(math.radians(a0 + 360 / n * i))) for i in range(n)]

def U(*objs):
    s = objs[0]
    for o in objs[1:]:
        s = s.union(o)
    return s

# ============================ BASE ============================
def base():
    placa = (cq.Workplane("XY").box(200, 190, BASE_T, centered=(True, True, False))
             .translate((0, -65, 0)).edges("|Z").fillet(10))
    for x in (-88, 88):
        for y in (-148, 18):
            placa = placa.cut(cylz(2.3, -1, BASE_T + 1, x, y))          # M4 para fijar a la mesa
    # torre de baleros
    torre = caja(-30, 30, -TORRE_T, 0, 0, Z_PIV + 25).edges("|Y and >Z").fillet(14)
    # escuadras laterales
    for s in (1, -1):
        esc = (cq.Workplane("XZ", origin=(0, 0, 0))
               .polyline([(s * 30, BASE_T), (s * 52, BASE_T), (s * 30, Z_PIV - 4)]).close()
               .extrude(TORRE_T))                                          # XZ extruye hacia -Y
        torre = torre.union(esc)
    # topes mecánicos (±~27°) frente a la torre
    topes = U(caja(14, 24, 0, 8, BASE_T, Z_PIV - 12), caja(-24, -14, 0, 8, BASE_T, Z_PIV - 12))
    b = U(placa, torre, topes)
    # alojamientos 608 + paso
    b = b.cut(cyl(B608_ALOJ / 2, -B608_B, 0.5, 0, Z_PIV))
    b = b.cut(cyl(B608_ALOJ / 2, -TORRE_T - 0.5, -TORRE_T + B608_B, 0, Z_PIV))
    b = b.cut(cyl(6.0, -TORRE_T - 1, 1, 0, Z_PIV))
    # barrenos M3 (autorroscante) para el soporte del AMT
    for x in (-22, 22):
        b = b.cut(cyl(1.35, -TORRE_T - 0.5, -TORRE_T + 12, x, Z_PIV))
    # ---- caja de electrónica ----
    x0, x1 = CAJA_X; y0, y1 = CAJA_Y; p = CAJA_PARED
    zt = BASE_T + CAJA_ALTO
    cj = caja(x0, x1, y0, y1, 0, zt).cut(caja(x0 + p, x1 - p, y0 + p, y1 - p, BASE_T, zt + 1))
    # ventanas USB-B y jack DC (lado -X)
    ox, oy = -UNO_W / 2, (y0 + y1) / 2 - UNO_H / 2          # origen del UNO
    zpcb = BASE_T + STANDOFF_H
    cj = cj.cut(caja(x0 - 1, x0 + p + 1, oy + 30.5, oy + 45.0, zpcb, zpcb + 14))
    cj = cj.cut(caja(x0 - 1, x0 + p + 1, oy + 2.0, oy + 13.5, zpcb, zpcb + 14))
    # pasacables: hacia el péndulo (cara +Y) y alimentación (cara +X)
    cj = cj.cut(caja(-15, 15, y1 - p - 1, y1 + 1, zt - 14, zt + 1))
    cj = cj.cut(caja(x1 - p - 1, x1 + 1, y0 + 20, y0 + 38, zt - 14, zt + 1))
    # postes para el Arduino UNO (M3 autorroscante)
    for hx, hy in UNO_HOYOS:
        cj = cj.union(cylz(3.0, BASE_T - 0.1, zpcb, ox + hx, oy + hy).cut(cylz(1.35, BASE_T, zpcb + 1, ox + hx, oy + hy)))
    return b.union(cj)

def tapa_caja():
    x0, x1 = CAJA_X; y0, y1 = CAJA_Y; p = CAJA_PARED
    zt = BASE_T + CAJA_ALTO
    t = caja(x0, x1, y0, y1, zt, zt + 2.5)
    t = t.union(caja(x0 + p + 0.3, x1 - p - 0.3, y0 + p + 0.3, y1 - p - 0.3, zt - 3, zt)
                .cut(caja(x0 + p + 2.1, x1 - p - 2.1, y0 + p + 2.1, y1 - p - 2.1, zt - 4, zt + 1)))
    for i in range(7):                                       # ventilación
        y = y0 + 14 + i * 7.5
        t = t.cut(caja(-28, 28, y, y + 3, zt - 1, zt + 4))
    return t

# ============================ BRAZO ============================
def brazo():
    y0, y1 = Y_BRAZO0, 7.0
    maza = cyl(12, y0, 15, 0, Z_PIV)
    anillo = cyl(6.3, 0.0, y0 + 0.01, 0, Z_PIV)              # solo toca la pista interior del 608
    barra = caja(-9, 9, y0, y1, Z_PIV, Z_RUE)
    cola = caja(-5, 5, y0, y1, Z_PIV - 24, Z_PIV)            # pega con los topes
    disco = cyl(26, y0, Y_MONT, 0, Z_RUE)
    nervio = caja(-2, 2, y1, y1 + 6, Z_PIV + 12, Z_RUE - 27)
    b = U(maza, anillo, barra, cola, disco, nervio)
    b = b.cut(cyl(EJE_AJUSTE / 2, -1, 16, 0, Z_PIV))
    # opresor M3 radial (autorroscante en plástico) — haz un plano en la flecha
    b = b.cut(cylz(1.35, Z_PIV, Z_PIV + 13, 0, 11.0))
    # ranura anular para las cabezas allen del GM4108 + canal de cables hacia el pivote
    b = b.cut(cyl(23.0, Y_MONT - 3, Y_MONT + 1, 0, Z_RUE).cut(cyl(16.5, Y_MONT - 4, Y_MONT + 2, 0, Z_RUE)))
    b = b.cut(caja(-5.5, 5.5, Y_MONT - 3, Y_MONT + 1, Z_RUE - 27, Z_RUE - 15))
    b = b.cut(cyl(5, y0 - 1, Y_MONT + 1, 0, Z_RUE))
    # tornillos M2.5 a la base del motor, con caja para la cabeza por atrás
    for x, z in circulo(GM_PCD_BASE, Z_RUE):
        b = b.cut(cyl(M25_PASADO / 2, y0 - 1, Y_MONT + 1, x, z))
        b = b.cut(cyl(M25_CABEZA / 2 + 0.3, y0 - 1, y0 + 2.5, x, z))
    # ranuras para cinchos (cable del motor)
    for z in (Z_PIV + 45, Z_PIV + 90):
        for x in (-7.0, 5.0):
            b = b.cut(caja(x, x + 2, y0 - 1, y1 + 1, z, z + 4))
    return b

# ============================ RUEDA Ø150 ============================
def rueda():
    R = RUEDA_D / 2
    y0 = Y_ROTOR
    aro = cyl(R, y0, y0 + RUEDA_ARO_ANCHO, 0, Z_RUE).cut(cyl(R - RUEDA_ARO_RAD, y0 - 1, y0 + 20, 0, Z_RUE))
    alma = cyl(R - RUEDA_ARO_RAD + 1, y0, y0 + 3, 0, Z_RUE)
    maza = cyl(20, y0, y0 + 6, 0, Z_RUE)
    piloto = cyl(GM_CENTRO_D / 2 - 0.15, y0 - 3, y0 + 0.01, 0, Z_RUE)   # centra en el hueco del rotor
    r = U(aro, alma, maza, piloto)
    for x, z in circulo(43 * 2, Z_RUE, n=5, a0=90):          # 5 aligeramientos
        r = r.cut(cyl(13, y0 - 1, y0 + 7, x, z))
    for x, z in circulo(GM_PCD_ROTOR, Z_RUE):                 # 4× M2.5 al rotor
        r = r.cut(cyl(M25_PASADO / 2, y0 - 1, y0 + 7, x, z))
        r = r.cut(cyl(M25_CABEZA / 2 + 0.3, y0 + 4, y0 + 7, x, z))
    for x, z in circulo(2 * (R - RUEDA_ARO_RAD / 2), Z_RUE, n=8, a0=22.5):   # masas M5
        r = r.cut(cyl(2.7, y0 - 1, y0 + RUEDA_ARO_ANCHO + 1, x, z))
    return r

# ============================ SOPORTE AMT103 y COLLARÍN ============================
def soporte_amt():
    ya, yb = Y_PLACA_AMT
    placa = caja(-28, 28, ya, yb, Z_PIV - 22, Z_PIV + 22).edges("|Y").fillet(5)
    torres = U(*[cyl(5, yb - 0.01, -TORRE_T, x, Z_PIV) for x in (-22, 22)])
    s = placa.union(torres)
    s = s.cut(cyl(7.5, ya - 1, yb + 1, 0, Z_PIV))
    for x in (-22, 22):
        s = s.cut(cyl(1.7, ya - 1, -TORRE_T + 1, x, Z_PIV))
        s = s.cut(cyl(3.0, ya - 1, ya + 3, x, Z_PIV))          # cabeza M3
    r0, r1 = AMT_TORN_R
    for ang in (0, 90, 180, 270):                              # ranuras: sirven para 16 y 19.05 mm
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        sl = (cq.Workplane("XZ", origin=(0, yb + 1, 0)).center(c * (r0 + r1) / 2, Z_PIV + sn * (r0 + r1) / 2)
              .slot2D(r1 - r0 + 2.7, 2.7, angle=ang).extrude((yb + 1) - (ya - 1)))
        s = s.cut(sl)
    return s

def collarin():
    y0, y1 = -25.0, -19.0
    c = cyl(8, y0, y1, 0, Z_PIV).cut(cyl(EJE_AJUSTE / 2, y0 - 1, y1 + 1, 0, Z_PIV))
    return c.cut(cylz(1.35, Z_PIV, Z_PIV + 9, 0, (y0 + y1) / 2))

# ============================ COMPONENTES COMPRADOS (referencia) ============================
def gm4108():
    m = cyl(GM_D / 2, Y_MONT, Y_ROTOR, 0, Z_RUE)
    m = m.cut(cyl(GM_D / 2 + 1, Y_MONT + 13.5, Y_MONT + 14.0, 0, Z_RUE).cut(cyl(GM_D / 2 - 0.4, Y_MONT, Y_ROTOR, 0, Z_RUE)))
    m = m.cut(caja(-4, 4, Y_MONT - 1, Y_MONT + 6, Z_RUE - GM_D / 2 - 1, Z_RUE - GM_D / 2 + 4))   # muesca cables
    m = m.cut(cyl(GM_CENTRO_D / 2, Y_ROTOR - GM_CENTRO_PROF, Y_ROTOR + 1, 0, Z_RUE))
    for x, z in circulo(GM_PCD_ROTOR, Z_RUE):
        m = m.cut(cyl(1.1, Y_ROTOR - 4, Y_ROTOR + 1, x, z))
    for x, z in circulo(GM_PCD_CABEZAS, Z_RUE):
        m = m.union(cyl(2.1, Y_MONT - GM_CABEZA_H, Y_MONT + 0.01, x, z))
    return m

def b608(y0):
    return cyl(B608_D / 2, y0, y0 + B608_B, 0, Z_PIV).cut(cyl(B608_d / 2, y0 - 1, y0 + B608_B + 1, 0, Z_PIV))

def flecha():
    return cyl(EJE_D / 2, *Y_EJE, 0, Z_PIV)

def amt103():
    ya = Y_PLACA_AMT[0]
    a = caja(-AMT_W / 2, AMT_W / 2, ya - AMT_H, ya, Z_PIV - AMT_L / 2, Z_PIV + AMT_L / 2).edges("|Y").fillet(5)
    return a.cut(cyl(EJE_D / 2 + 0.01, ya - AMT_H - 1, ya + 1, 0, Z_PIV))

def arduino_shield():
    ox, oy = -UNO_W / 2, (CAJA_Y[0] + CAJA_Y[1]) / 2 - UNO_H / 2
    z = BASE_T + STANDOFF_H
    pcb = caja(ox, ox + UNO_W, oy, oy + UNO_H, z, z + 1.6)
    usb = caja(ox - 6, ox + 10, oy + 32, oy + 44, z + 1.6, z + 12.6)
    dc = caja(ox - 2, ox + 12, oy + 3.3, oy + 12.3, z + 1.6, z + 12.6)
    shield = caja(ox, ox + UNO_W, oy, oy + UNO_H, z + 13, z + 14.6)
    comp = caja(ox + 5, ox + UNO_W - 3, oy + 5, oy + UNO_H - 5, z + 14.6, z + 27)
    return U(pcb, usb, dc, shield, comp)

# ============================ ENSAMBLE ============================
P = lambda *c: cq.Color(*c)
piezas = {
    "Base_con_caja":    (base(),          P(0.55, 0.57, 0.60), True),
    "Tapa_caja":        (tapa_caja(),     P(0.45, 0.47, 0.50), True),
    "Brazo":            (brazo(),         P(0.15, 0.70, 0.55), True),
    "Rueda_150":        (rueda(),         P(0.93, 0.93, 0.93), True),
    "Soporte_AMT103":   (soporte_amt(),   P(0.15, 0.70, 0.55), True),
    "Collarin_8mm":     (collarin(),      P(0.15, 0.70, 0.55), True),
    "GM4108":           (gm4108(),        P(0.08, 0.08, 0.08), False),
    "Balero_608_frente":(b608(-B608_B),   P(0.70, 0.70, 0.75), False),
    "Balero_608_atras": (b608(-TORRE_T),  P(0.70, 0.70, 0.75), False),
    "Flecha_8x56":      (flecha(),        P(0.85, 0.85, 0.88), False),
    "AMT103":           (amt103(),        P(0.20, 0.35, 0.20), False),
    "Arduino_UNO_shield":(arduino_shield(),P(0.10, 0.30, 0.60), False),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "piezas_imprimibles"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "componentes_referencia"), exist_ok=True)
    asm = cq.Assembly(name="Pendulo_Rueda_Reaccion_v3")
    for n, (s, c, imp) in piezas.items():
        asm.add(s, name=n, color=c)
        sub = "piezas_imprimibles" if imp else "componentes_referencia"
        cq.exporters.export(s, os.path.join(OUT, sub, f"{n}.step"))
        if imp:
            cq.exporters.export(s, os.path.join(OUT, sub, f"{n}.stl"), tolerance=0.05, angularTolerance=0.2)
    asm.export(os.path.join(OUT, "Pendulo_Rueda_Reaccion_v3_ENSAMBLE.step"))

    print("== Interferencias ==")
    for a, b in itertools.combinations(piezas, 2):
        inter = piezas[a][0].intersect(piezas[b][0])
        v = sum(x.Volume() for x in inter.vals()) if inter.vals() else 0
        if v > 0.5:
            print(f"  {a} x {b}: {v:.1f} mm3")
    print("== Piezas ==")
    for n, (s, _, _) in piezas.items():
        bb = s.val().BoundingBox()
        print(f"  {n:20s} vol={s.val().Volume():9.0f} mm3  X[{bb.xmin:.0f},{bb.xmax:.0f}] "
              f"Y[{bb.ymin:.0f},{bb.ymax:.0f}] Z[{bb.zmin:.0f},{bb.zmax:.0f}]")
    # Inercia de la rueda (PLA sólido 1.24 g/cm3) respecto a su eje
    rr = piezas["Rueda_150"][0].val()
    rho = 1.24e-6  # kg/mm3
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    from OCP.gp import gp_Ax1, gp_Pnt, gp_Dir
    pr = GProp_GProps(); BRepGProp.VolumeProperties_s(rr.wrapped, pr)
    Iy = pr.MomentOfInertia(gp_Ax1(gp_Pnt(0, 0, Z_RUE), gp_Dir(0, 1, 0))) * rho * 1e-6  # kg m2
    print(f"Rueda: masa {pr.Mass()*rho*1000:.1f} g (100% relleno)  J = {Iy:.3e} kg·m²")
    m5 = 8 * 0.0055   # 8 tornillos M5x16 + tuerca ≈ 5.5 g c/u
    print(f"  + 8 M5 en r=70 mm: +{m5*1000:.0f} g, J_total ≈ {Iy + m5*0.070**2:.3e} kg·m²")
