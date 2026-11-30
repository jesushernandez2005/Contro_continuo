# Simulación 3D del péndulo (ensamble v3)

Geometría tomada de `Pendulo_Rueda_Reaccion_v3_ENSAMBLE.SLDASM` y sus piezas, todas en coordenadas del ensamble.

Ejes del ensamble: X lateral, Y eje del pivote (+Y = frente, donde va la rueda), Z arriba. Pivote en (0, 0, 50) mm;
eje del GM4108 / rueda en (0, 44.1, 190) mm → L = 140 mm. Tornillos M5 a r = 70.2 mm, a 22.5° + k·45°.

## Web interactiva (`simulacion-web/`)

`index.html` + `modelo.json` (mallas del CAD). Usa three.js desde CDN.

- Planta no lineal con las ecuaciones de [`control-lqr.md`](control-lqr.md); controlador como el firmware
  (ZOH a Ts, cuantización AMT103 8192 y AS5600 4096, derivada filtrada, saturación, apagado a 20°, re-armado a 2°).
- Recalcula LQR discreto (Bryson), ángulo máximo recuperable, copia CSV.

Para correrla localmente hace falta un servidor (por el `fetch` de `modelo.json`):
`python -m http.server` dentro de `simulacion-web/` y abrir http://localhost:8000.

## Propiedades de masa desde el CAD

Rotor del GM4108 supuesto en 45 g, 2.5e-5 kg·m².

| | CAD | parametros_pendulo (analítico) |
|---|---|---|
| m_tot | 0.21676 kg | 0.21673 kg |
| l_cm | 0.12243 m | 0.12126 m |
| J_tot | 3.9941e-3 kg·m² | 3.9287e-3 kg·m² |
| Jw | 2.7493e-4 kg·m² | 2.7742e-4 kg·m² |
| polo inestable | 8.37 rad/s | 8.40 rad/s |

Desbalance lateral del CM: 0.045 mm (≈ 0.02°), despreciable.

## Hallazgos

- Con Km = 0.02, Ke = 0.26 (estimados), el K de `ganancias.h` [−152.8, −13.93, −0.416] da polos −47.2, −14.4, −1.17 rad/s (estable).
- Bryson θmax = 3°, θ̇max = 1 rad/s, ψ̇max = 60 rad/s reproducen casi el mismo K.
- Ángulo máximo recuperable con 6 V y Ts = 5 ms: ≈ 8°. Depende de Km/Ke: repetir tras `identificacion.m`.
