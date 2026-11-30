"""
Péndulo invertido con rueda de reacción — v2 con 2 motores gimbal + AS5600
  Motor 1 (pivote): atornillado a la torre de la base; su rotor carga el brazo
                    y su AS5600 mide el ángulo del péndulo.
  Motor 2 (rueda):  atornillado al extremo del brazo; mueve la rueda de inercia.
Unidades: mm.  Eje de giro = Y.  Péndulo en el plano XZ, apuntando a +Z.
Genera STEP (piezas + ensamble) que abren directo en SolidWorks.
"""
import cadquery as cq
import os

OUT = os.path.dirname(os.path.abspath(__file__))

# ======================= PARÁMETROS (ajusta y vuelve a correr) =======================
# Motor (parte negra) — medido
MOT_D, MOT_H = 34.6, 15.0
# Placa encoder + standoffs — ESTIMADO DE LA FOTO, verifícalo con vernier
PCB_W, PCB_H, PCB_T = 34.0, 30.0, 1.6
GAP_PCB_MOTOR = 6.0        # separador central entre motor y PCB
PATA_L = 8.0               # largo de los 4 standoffs "patas" de latón
PATA_X, PATA_Z = 25.0, 25.0   # separación entre centros de las patas
PATA_TORN = 2.7            # barreno pasado para M2.5 (usa 3.4 si son M3)
# Rotor (cara superior del motor) — VERIFICA el patrón de tornillos
ROTOR_PCD = 12.0           # diámetro del círculo de tornillos del rotor
ROTOR_TORN = 2.2           # pasado para M2 (2.7 si son M2.5)
ROTOR_CENTRO = 6.5         # libramiento central

# Péndulo
Z_PIV = 45.0               # altura del eje de pivote
BRAZO_L = 140.0            # pivote -> eje de la rueda
BRAZO_W = 20.0
BRAZO_T = 5.0
RUEDA_D = 90.0
RUEDA_ANCHO = 8.0

PACK = PATA_L + PCB_T + GAP_PCB_MOTOR + MOT_H   # cara de montaje -> cara del rotor
Z_RUE = Z_PIV + BRAZO_L
TORRE_T = 6.0

# ======================= helpers =======================
def cyl(r, y0, y1, x=0.0, z=0.0):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0)))

def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def patas(z, y0, y1, r):
    s = None
    for dx in (-PATA_X / 2, PATA_X / 2):
        for dz in (-PATA_Z / 2, PATA_Z / 2):
            c = cyl(r, y0, y1, dx, z + dz)
            s = c if s is None else s.union(c)
    return s

def tornillos_rotor(z, y0, y1):
    s = cyl(ROTOR_CENTRO / 2, y0, y1, 0, z)
    for i in range(4):
        import math
        a = math.radians(45 + 90 * i)
        s = s.union(cyl(ROTOR_TORN / 2, y0, y1, ROTOR_PCD / 2 * math.cos(a), z + ROTOR_PCD / 2 * math.sin(a)))
    return s

# ======================= Motor + encoder (modelo de referencia) =======================
def motor_pack(z, y_mont, sentido):
    """y_mont = cara donde se atornillan las patas; sentido=+1 crece hacia +Y, -1 hacia -Y."""
    def Y(a, b):
        p, q = y_mont + sentido * a, y_mont + sentido * b
        return min(p, q), max(p, q)
    pat = patas(z, *Y(0, PATA_L), r=2.5)
    y0, y1 = Y(PATA_L, PATA_L + PCB_T)
    pcb = caja(-PCB_W / 2, PCB_W / 2, y0, y1, z - PCB_H / 2, z + PCB_H / 2)
    sep = cyl(2.5, *Y(PATA_L + PCB_T, PATA_L + PCB_T + GAP_PCB_MOTOR), 0, z)
    mot = cyl(MOT_D / 2, *Y(PATA_L + PCB_T + GAP_PCB_MOTOR, PACK), 0, z)
    mot = mot.cut(tornillos_rotor(z, *Y(PACK - 3, PACK + 1)))
    return pat.union(pcb), sep.union(mot)   # (encoder, motor)

# ======================= Base con torre =======================
def base():
    placa = (cq.Workplane("XY").box(150, 100, 6, centered=(True, True, False))
             .translate((0, -15, 0)).edges("|Z").fillet(8))
    for x in (-65, 65):
        for y in (-55, 25):
            placa = placa.cut(cyl(2.25, -100, 100).rotate((0, 0, 0), (1, 0, 0), 90).translate((x, y, 0)) if False else
                              cq.Workplane().add(cq.Solid.makeCylinder(2.25, 20, cq.Vector(x, y, -5))))
    torre_h = Z_PIV + 26
    torre = caja(-27, 27, -TORRE_T, 0, 0, torre_h).edges("|Y and >Z").fillet(12)
    # escuadras traseras
    for x in (-24, 21):
        esc = (cq.Workplane("YZ", origin=(x, 0, 0))
               .polyline([(-TORRE_T, 6), (-TORRE_T - 30, 6), (-TORRE_T, Z_PIV - 5)]).close().extrude(3))
        torre = torre.union(esc)
    b = placa.union(torre)
    # barrenos de las patas del motor pivote + ventana para conectores/cables
    b = b.cut(patas(Z_PIV, -TORRE_T - 1, 1, PATA_TORN / 2))
    b = b.cut(caja(-9, 9, -TORRE_T - 1, 1, Z_PIV - 7, Z_PIV + 7))
    return b

# ======================= Brazo =======================
def brazo():
    y0, y1 = PACK, PACK + BRAZO_T
    hub_piv = cyl(20, y0, y1, 0, Z_PIV)
    hub_rue = caja(-21, 21, y0, y1, Z_RUE - 21, Z_RUE + 21).edges("|Y").fillet(6)
    barra = caja(-BRAZO_W / 2, BRAZO_W / 2, y0, y1, Z_PIV, Z_RUE)
    b = hub_piv.union(hub_rue).union(barra)
    # nervio de rigidez sobre la barra
    b = b.union(caja(-2, 2, y1, y1 + 6, Z_PIV + 22, Z_RUE - 24))
    # aligeramiento
    b = b.cut(caja(-5, -2.5, y0 - 1, y1 + 1, Z_PIV + 28, Z_RUE - 30))
    b = b.cut(caja(2.5, 5, y0 - 1, y1 + 1, Z_PIV + 28, Z_RUE - 30))
    # pivote: se atornilla al rotor del motor 1
    b = b.cut(tornillos_rotor(Z_PIV, y0 - 1, y1 + 10))
    # rueda: patas del motor 2 + ventana para conectores
    b = b.cut(patas(Z_RUE, y0 - 1, y1 + 10, PATA_TORN / 2))
    b = b.cut(caja(-9, 9, y0 - 1, y1 + 10, Z_RUE - 7, Z_RUE + 7))
    return b

# ======================= Rueda de inercia =======================
def rueda(y_rotor):
    yA, yB = y_rotor - RUEDA_ANCHO, y_rotor          # la rueda queda del lado -Y del rotor
    R = RUEDA_D / 2
    aro = cyl(R, yA, yB, 0, Z_RUE).cut(cyl(R - 7, yA - 1, yB + 1, 0, Z_RUE))
    alma = cyl(R - 6, yB - 2.5, yB, 0, Z_RUE)
    maza = cyl(11, yB - 4, yB, 0, Z_RUE)
    r = aro.union(alma).union(maza)
    import math
    for i in range(6):
        a = math.radians(60 * i)
        r = r.cut(cyl(8, yA - 1, yB + 1, 26 * math.cos(a), Z_RUE + 26 * math.sin(a)))
    r = r.cut(tornillos_rotor(Z_RUE, yA - 1, yB + 1))
    # barrenos para tornillos de balanceo / masas extra en el aro
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        r = r.cut(cyl(1.6, yA - 1, yA + 5, (R - 3.5) * math.cos(a), Z_RUE + (R - 3.5) * math.sin(a)))
    return r

# ======================= Ensamble =======================
enc1, mot1 = motor_pack(Z_PIV, 0.0, +1)          # pivote: patas en la torre, rotor hacia +Y
enc2, mot2 = motor_pack(Z_RUE, PACK, -1)         # rueda: patas en la cara trasera del brazo
y_rotor2 = PACK - PACK                            # = 0
piezas = {
    "Base":            (base(),          cq.Color(0.22, 0.24, 0.28)),
    "Brazo":           (brazo(),         cq.Color(0.95, 0.55, 0.10)),
    "Rueda_inercia":   (rueda(y_rotor2), cq.Color(0.78, 0.78, 0.80)),
    "Motor_pivote":    (mot1,            cq.Color(0.08, 0.08, 0.08)),
    "Encoder_pivote":  (enc1,            cq.Color(0.10, 0.18, 0.55)),
    "Motor_rueda":     (mot2,            cq.Color(0.08, 0.08, 0.08)),
    "Encoder_rueda":   (enc2,            cq.Color(0.10, 0.18, 0.55)),
}

asm = cq.Assembly(name="Pendulo_Rueda_Reaccion_v2")
for n, (s, c) in piezas.items():
    asm.add(s, name=n, color=c)
for n in ("Base", "Brazo", "Rueda_inercia"):
    cq.exporters.export(piezas[n][0], os.path.join(OUT, f"{n}.step"))
cq.exporters.export(cq.Workplane().add(mot1.val()).add(enc1.val()).combine() if False else mot1.union(enc1),
                    os.path.join(OUT, "Motor_gimbal_AS5600_referencia.step"))
asm.export(os.path.join(OUT, "Pendulo_Rueda_Reaccion_v2_ENSAMBLE.step"))

# Chequeo de interferencias
import itertools
names = list(piezas)
for a, b in itertools.combinations(names, 2):
    v = piezas[a][0].intersect(piezas[b][0]).val().Volume() if piezas[a][0].intersect(piezas[b][0]).vals() else 0
    if v > 0.5:
        print(f"INTERFERENCIA {a} x {b}: {v:.1f} mm3")
for n, (s, _) in piezas.items():
    bb = s.val().BoundingBox()
    print(f"{n:16s} vol={s.val().Volume():8.0f}  X[{bb.xmin:.0f},{bb.xmax:.0f}] Y[{bb.ymin:.1f},{bb.ymax:.1f}] Z[{bb.zmin:.0f},{bb.zmax:.0f}]")
print("PACK =", PACK)
