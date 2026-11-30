# Péndulo invertido con rueda de reacción

Péndulo que se equilibra en vertical acelerando una rueda de inercia con un motor brushless gimbal,
controlado con LQR desde un Arduino UNO con SimpleFOC.

![Ensamble v3](docs/img/ensamble_v3.png)

**Simulación 3D interactiva:** [`simulacion-web/`](simulacion-web/) (ver *GitHub Pages* abajo).

## Hardware

| Componente | Uso |
|---|---|
| iPower GM4108 | Motor de la rueda de reacción |
| AS5600 + imán diametral | Ángulo del rotor para FOC |
| CUI AMT103 (manga 8 mm, 2048 PPR) | Ángulo del péndulo en el pivote |
| Flecha Ø8 × 56 mm + 2× balero 608 | Pivote |
| Arduino UNO + shield FOC IR2104 | Control |
| Piezas impresas | PETG (brazo en PLA), infill 10–20 % |

Tornillería: 4× M2.5×10 (motor → brazo), 4× M2.5×8 (rueda → rotor), 8× M5×16 + tuerca (masas de la rueda),
2× M3×20 (soporte del AMT103), 2× opresor M3.

## Estructura

```
cad/
  generar_pendulo_v3.py        Modelo paramétrico (CadQuery) → STEP/STL
  salida/                      Ensamble y piezas generadas (abren en SolidWorks)
    Pendulo_Rueda_Reaccion_v3_ENSAMBLE.step
    piezas_imprimibles/        .step + .stl para imprimir
    componentes_referencia/    Motor, encoder, baleros, flecha, Arduino
  versiones_anteriores/        v1 y v2 del diseño
simulacion-web/                Simulación 3D (three.js) con el controlador del firmware
docs/
  diseno-v3.md                 Geometría, medidas por verificar, masas
  control-lqr.md               Modelo, LQR, Simulink, firmware y puesta en marcha
  simulacion-3d.md             Simulación web y propiedades de masa del CAD
```

## CAD

Requiere Python 3.10+ y CadQuery:

```bash
pip install -r requirements.txt
python cad/generar_pendulo_v3.py
```

Regenera `cad/salida/`, revisa interferencias entre piezas e imprime masa e inercia de la rueda.
Todas las medidas están en la sección **PARÁMETROS** al inicio del script; las marcadas `<- VERIFICAR`
son supuestas y conviene medirlas con vernier antes de imprimir (ver [`docs/diseno-v3.md`](docs/diseno-v3.md)).

Para editar en SolidWorks: *Archivo → Abrir → STEP* sobre el ensamble. Con FeatureWorks se pueden
reconocer las operaciones de cada pieza.

## Simulación web

Localmente (el `fetch` de `modelo.json` necesita servidor):

```bash
cd simulacion-web
python -m http.server 8000
# abrir http://localhost:8000
```

**GitHub Pages:** *Settings → Pages → Deploy from a branch → `main` / `/ (root)`*. Queda en
`https://<usuario>.github.io/<repo>/simulacion-web/`.

## Control

Ver [`docs/control-lqr.md`](docs/control-lqr.md). Estados `[θ, θ̇, ψ̇]`, entrada voltaje q del motor,
LQR continuo con pesos de Bryson verificado con ZOH a Ts = 5 ms. K ≈ [−152.8, −13.93, −0.416] con
parámetros estimados; repetir el diseño después de la identificación del motor.

## Autor

Jesús León Hernández Martínez — Universidad Iberoamericana Puebla
