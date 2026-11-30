"""
Péndulo invertido con rueda de reacción — escala chica (~15 cm)
Genera piezas y ensamble en STEP (abren directo en SolidWorks).
Unidades: mm.  Eje de pivote = Y.  Péndulo en el plano XZ, hacia +Z.
"""
import cadquery as cq
import os

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------- Parámetros ----------------
Z_PIV = 45.0          # altura del eje de pivote
BRAZO_L = 140.0       # distancia pivote -> eje del motor
BRAZO_W = 20.0        # ancho del brazo (X)
BRAZO_T = 6.0         # espesor del brazo (Y)
RUEDA_D = 80.0        # diámetro exterior de la rueda
RUEDA_ANCHO = 8.0     # ancho del aro
MOTOR_D, MOTOR_H = 28.0, 26.0   # motor brushless tipo 2212
BALERO_D, BALERO_d, BALERO_B = 16.0, 5.0, 5.0  # balero 625
EJE_d = 5.0

Z_MOT = Z_PIV + BRAZO_L

# ---------------- Base con torres ----------------
def base():
    placa = (cq.Workplane("XY").box(140, 80, 6, centered=(True, True, False))
             .edges("|Z").fillet(6)
             .faces(">Z").workplane()
             .rect(124, 64, forConstruction=True).vertices().hole(4.5))
    torre_h = Z_PIV + 12 - 6
    for y0 in (22.0, -22.0):
        t = (cq.Workplane("XZ", origin=(0, y0 + 6, 6))
             .center(0, torre_h / 2)
             .rect(32, torre_h).extrude(12)
             .edges("|Y and >Z").fillet(10))
        hueco = (cq.Workplane("XZ", origin=(0, y0 + 6, Z_PIV))
                 .circle(BALERO_D / 2).extrude(12))
        placa = placa.union(t).cut(hueco)
    return placa

# ---------------- Brazo del péndulo ----------------
def brazo():
    z0 = Z_PIV - 10
    perfil = (cq.Workplane("XZ", origin=(0, BRAZO_T / 2, 0))
              .center(0, (z0 + Z_MOT - 20) / 2)
              .rect(BRAZO_W, Z_MOT - 20 - z0).extrude(BRAZO_T))
    soporte = (cq.Workplane("XZ", origin=(0, BRAZO_T / 2, Z_MOT))
               .rect(40, 40).extrude(BRAZO_T)
               .edges("|Y").fillet(5))
    maza = (cq.Workplane("XZ", origin=(0, 10, Z_PIV))
            .circle(8).extrude(20))
    b = perfil.union(soporte).union(maza)
    # ranura de aligeramiento
    ranura = (cq.Workplane("XZ", origin=(0, 10, (Z_PIV + 15 + Z_MOT - 30) / 2))
              .slot2D(Z_MOT - 30 - Z_PIV - 15, 8, angle=90).extrude(20))
    b = b.cut(ranura)
    # barreno del eje
    b = b.cut(cq.Workplane("XZ", origin=(0, 12, Z_PIV)).circle(EJE_d / 2).extrude(24))
    # patrón de montaje 2212 (16 x 19 mm, M3) + centro Ø8
    hoyos = [(8, 0), (-8, 0), (0, 9.5), (0, -9.5)]
    for x, dz in hoyos:
        b = b.cut(cq.Workplane("XZ", origin=(x, 10, Z_MOT + dz)).circle(1.6).extrude(20))
    b = b.cut(cq.Workplane("XZ", origin=(0, 10, Z_MOT)).circle(4).extrude(20))
    # opresor M3 en la maza
    b = b.cut(cq.Workplane("XY", origin=(0, 6, Z_PIV - 9)).circle(1.4).extrude(6))
    return b

# ---------------- Motor (simplificado) ----------------
def motor():
    y0 = BRAZO_T / 2
    cuerpo = (cq.Workplane("XZ", origin=(0, y0, Z_MOT)).circle(MOTOR_D / 2)
              .extrude(-MOTOR_H).faces("<Y").edges().chamfer(1))
    adaptador = (cq.Workplane("XZ", origin=(0, y0 + MOTOR_H, Z_MOT))
                 .circle(2.5).extrude(-14))
    return cuerpo.union(adaptador)

# ---------------- Rueda de reacción ----------------
def rueda():
    yc = BRAZO_T / 2 + MOTOR_H + 2 + RUEDA_ANCHO / 2
    wp = lambda y: cq.Workplane("XZ", origin=(0, y, Z_MOT))
    aro = (wp(yc - RUEDA_ANCHO / 2).circle(RUEDA_D / 2).circle(RUEDA_D / 2 - 6)
           .extrude(-RUEDA_ANCHO))
    alma = wp(yc - 1.25).circle(RUEDA_D / 2 - 5).extrude(-2.5)
    maza = wp(yc - 5).circle(8).extrude(-10)
    r = aro.union(alma).union(maza)
    # aligeramientos (6) en el alma
    hoyos = (wp(yc + 6).polarArray(23, 0, 360, 6).circle(7).extrude(12))
    r = r.cut(hoyos)
    r = r.cut(wp(yc + 6).circle(2.5).extrude(12))
    return r

# ---------------- Eje y baleros ----------------
def eje():
    return (cq.Workplane("XZ", origin=(0, 30, Z_PIV)).circle(EJE_d / 2)
            .extrude(60).faces("<Y or >Y").edges().chamfer(0.4))

def balero(y_ext):
    s = -1 if y_ext > 0 else 1
    return (cq.Workplane("XZ", origin=(0, y_ext, Z_PIV))
            .circle(BALERO_D / 2).circle(BALERO_d / 2)
            .extrude(BALERO_B if y_ext > 0 else -BALERO_B))

# ---------------- Exportar ----------------
piezas = {
    "Base": (base(), cq.Color(0.25, 0.25, 0.28)),
    "Brazo": (brazo(), cq.Color(0.95, 0.55, 0.10)),
    "Motor_2212": (motor(), cq.Color(0.15, 0.15, 0.15)),
    "Rueda_inercia": (rueda(), cq.Color(0.75, 0.75, 0.78)),
    "Eje_5mm": (eje(), cq.Color(0.85, 0.85, 0.85)),
    "Balero_625_A": (balero(28.0), cq.Color(0.6, 0.6, 0.65)),
    "Balero_625_B": (balero(-28.0), cq.Color(0.6, 0.6, 0.65)),
}

asm = cq.Assembly(name="Pendulo_Rueda_Reaccion")
for n, (shape, col) in piezas.items():
    asm.add(shape, name=n, color=col)
    if n != "Balero_625_B":
        cq.exporters.export(shape, os.path.join(OUT, f"{n.replace('_A','')}.step"))
asm.save(os.path.join(OUT, "Pendulo_Rueda_Reaccion_ENSAMBLE.step"))

for n, (s, _) in piezas.items():
    bb = s.val().BoundingBox()
    print(f"{n:15s} vol={s.val().Volume():9.0f} mm3  "
          f"X[{bb.xmin:.0f},{bb.xmax:.0f}] Y[{bb.ymin:.0f},{bb.ymax:.0f}] Z[{bb.zmin:.0f},{bb.zmax:.0f}]")
