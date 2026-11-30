# Péndulo con rueda de reacción — diseño v3

**Componentes:** iPower GM4108 (rueda), CUI AMT103 con manga de 8 mm (pivote), flecha de acero Ø8×56 mm, 2× balero 608, Arduino UNO + shield FOC IR2104, rueda impresa de Ø150.

**Geometría:** pivote a 50 mm de altura; 140 mm del pivote al eje de la rueda; topes mecánicos a ±23°.
Frente (+Y): brazo → GM4108 → rueda. Atrás (−Y): soporte del AMT103 → caja de electrónica.

**Medidas de entrada:** GM4108 Ø47.1, alto total 32.6 con cabezas allen, 4× M2.5, hueco central Ø7.8 × 22.4 de profundidad.

**Por verificar antes de imprimir:**
- Círculo de tornillos del rotor (supuesto 30 mm)
- Círculo de barrenos de la base (supuesto 30 mm)
- Alto del cuerpo sin cabezas (supuesto 30 mm)
- Patrón de barrenos del AMT103 (las ranuras cubren 16 y 19.05 mm)

## Materiales y masas

Piezas impresas: **PETG** en todas, **excepto el brazo (PLA)**. Infill declarado 10–20% (se usa 25% de densidad efectiva: 15% + ~10% de paredes/tapas, como regla práctica). Valores analíticos: sustituir por mediciones reales de las piezas impresas.

| Pieza | Material | Masa |
| --- | --- | --- |
| Rueda (disco Ø150) | PETG, infill | 30.0 g |
| 8× tornillo M5×16 (rueda, r = 70 mm) | Acero (DIN 912) | 28.0 g |
| 4× tornillo M2.5×8 (motor → brazo) | Acero (DIN 912) | 1.86 g |
| Motor GM4108H-120T | — | 124.0 g |
| Flecha Ø8×56 + manga AMT103 | Acero + estimado | 25.1 g |
| Brazo (aprox. 140×18×10 mm, mayor incertidumbre) | PLA, infill | 7.8 g |
| **Total péndulo (m_tot)** | | **216.7 g** |

Para `parametros_pendulo.m`: `m_tot` = 0.21673 kg, `l_cm` = 0.12126 m, `k = m_tot·g·l_cm` = 0.2578 N·m, `J_tot` = 3.9287e-3 kg·m², `Jw` (disco + 8 tornillos + rotor del motor) = 2.7742e-4 kg·m², `Jb = J_tot − Jw` = 3.6513e-3 kg·m². Polo inestable ≈ ±8.40 rad/s.

Referencia: la rueda en PLA sólido pesaría 117 g, con J ≈ 4.5e-4 kg·m² (6.6e-4 con los 8 M5). Con PETG + infill el disco solo queda en J ≈ 1.15e-4 kg·m².
