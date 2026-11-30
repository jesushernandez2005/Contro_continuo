# Control del péndulo con rueda de reacción (diseño v3)

Control **LQR diseñado en tiempo continuo**, verificado en Simulink con el muestreo, la cuantización
del encoder y la saturación reales, e implementado en el Arduino UNO con SimpleFOC.

```
matlab/
  parametros_pendulo.m     <- TODOS los números del sistema (edita aquí)
  modelo_lineal.m          <- espacio de estados linealizado
  planta_no_lineal.m       <- ecuaciones no lineales (con topes de ±23°)
  disenar_lqr.m            <- cálculo de K
  diseno_control.m         <- análisis + LQR + simulaciones + exporta ganancias.h
  crear_modelo_simulink.m  <- construye y simula pendulo_rueda.slx
  identificacion.m         <- ajusta Km, Ke e inercia con datos medidos
firmware/pendulo_rueda/
  pendulo_rueda.ino        <- firmware (SimpleFOC)
  ganancias.h              <- lo genera diseno_control.m
```

---

## 1. El modelo

Estados `x = [θ, θ̇, ψ̇]`: ángulo del péndulo, su velocidad y la velocidad de la rueda **relativa al brazo**.
Entrada `u`: voltaje q del motor (SimpleFOC en modo torque-voltaje; no hay sensado de corriente).

```
Jb·θ̈ = m·g·l·sin θ − τ + bw·ψ̇ − bp·θ̇          (péndulo)
Jw·(θ̈ + ψ̈) = τ − bw·ψ̇                          (rueda)
τ  = Km·(u − Ke·ψ̇)                              (motor en modo voltaje)
```

El par τ que acelera la rueda empuja al péndulo en sentido contrario: así se equilibra.
`Jb` es la inercia del péndulo **sin** el giro propio de la rueda: `Jb = J_tot − Jw`.

Linealizando en θ = 0 sale `ẋ = Ax + Bu` (en `modelo_lineal.m`). Con los valores estimados el
polo inestable está en ≈ +8 rad/s: el péndulo duplica su ángulo en unos 85 ms.

## 2. Parámetros desde SolidWorks

En `parametros_pendulo.m` reemplaza los valores marcados `[SW]`:

1. **Pesa las piezas reales.** Las piezas impresas no son sólidas; en SolidWorks usa
   *Propiedades físicas → Anular propiedades físicas* y pon la masa medida en cada pieza impresa.
2. **Péndulo completo** (brazo + GM4108 completo + rueda + tornillos + flecha/manga): crea un sistema de
   coordenadas con un eje sobre el eje del pivote. En *Propiedades físicas* elige ese sistema de salida y copia:
   masa → `P.m_tot`, distancia pivote–centro de masa → `P.l_cm`, momento de inercia en el eje del pivote → `P.J_tot`.
3. **Rueda** (rueda + 8 tornillos M5; suma ~2.5e-5 kg·m² del rotor del motor): momento de inercia en el eje del
   motor → `P.Jw`.

## 3. Diseño: `diseno_control.m`

Ejecuta desde la carpeta `matlab/`. Imprime y grafica:

- Polos de lazo abierto y controlabilidad (debe ser rango 3).
- **LQR continuo** con pesos de Bryson: `Q = diag(1/θmax², 1/θ̇max², 1/ψ̇max²)`, `R = 1/Umax²`.
  Con los valores por defecto: `K ≈ [−152.8, −13.93, −0.416]`.
- Comparación con asignación de polos (`place`).
- Simulación no lineal con saturación y el **ángulo máximo recuperable**.
- **Verificación digital**: discretiza con ZOH a Ts = 5 ms y comprueba que el K continuo sigue siendo estable
  (|z| < 1) y parecido al diseño discreto `lqrd`.
- Escribe `firmware/pendulo_rueda/ganancias.h`.

**Para ajustar el comportamiento**, cambia los pesos en `parametros_pendulo.m`:
`lqr_th_max` menor → más agresivo con el ángulo; `lqr_dpsi_max` menor → la rueda gira menos pero
el péndulo tolera más inclinación.

## 4. Simulink: `crear_modelo_simulink.m`

Construye `pendulo_rueda.slx` por código y lo simula:

| Bloque | Qué representa |
|---|---|
| `Planta` + `Integrador` | Ecuaciones no lineales continuas, con topes de ±23° |
| `Muestreo` (ZOH, Ts) | El Arduino lee sensores cada 5 ms |
| `Controlador` | **Mismo algoritmo que el firmware**: cuantización del AMT103, derivada filtrada, LQR, saturación, apagado al caer, auto-ajuste del cero |
| `Perturbacion` | Golpe de par sobre el péndulo |

Experimentos sugeridos: cambia `x0`, `d_amp`, `th_bias` (error del cero), `P.Ts` o `P.Umax` y observa cuándo deja de equilibrar.

## 5. Hardware

- **Sensor de la rueda (obligatorio):** FOC necesita el ángulo del rotor. Usa un **AS5600** (I²C: A4/A5) con un
  imán diametral pegado al rotor, leído a través del hueco central del GM4108.
- **AMT103:** DIP switches en **2048 PPR**; canales A/B a los pines 2 y 3 (únicos con interrupción en el UNO).
- **Shield IR2104:** revisa en su esquemático qué pines van a IN y SD de cada medio puente y ajusta `PIN_PWM_*` y
  `PIN_EN` en el `.ino`. No uses el pin 3 para PWM (lo ocupa el encoder).
- **Librería:** Arduino IDE → Administrar bibliotecas → *Simple FOC*. Monitor serie a 115200, "Nueva línea".

## 6. Puesta en marcha (en este orden)

1. **Signos (`p`).** Inclina el péndulo hacia el lado que quieras llamar "+": θ debe crecer. Si no, `DIR_THETA = -1`.
   Gira la rueda a mano **en el mismo sentido de giro**: ψ̇ debe ser positiva. Si no, `DIR_RUEDA = -1`.
   **Este paso es el más importante:** con un signo mal, el control empuja hacia abajo.
2. **Cero (`z`).** Sostén el péndulo en la vertical donde "casi se queda solo" y envía `z`.
3. **Motor (`r`).** Sujeta el brazo con una prensa, envía `r`, copia las líneas numéricas a `matlab/rueda.csv`.
4. **Caída (`c`).** Haz `z`, sostén el péndulo vertical, envía `c` y suéltalo. Copia a `matlab/caida.csv`.
5. Corre `identificacion.m`, pasa `Km`, `Ke` (y `J_tot` si difiere mucho) a `parametros_pendulo.m`,
   vuelve a correr `diseno_control.m` y **sube de nuevo el firmware** con el `ganancias.h` nuevo.
6. **Reacción (`t`).** Sostén el péndulo suelto cerca de la vertical y envía `t`: debe dar un tirón hacia **−θ**.
7. **Equilibrio (`b`).** Lleva el péndulo despacio a la vertical; al pasar |θ| < 2° se activa. Imprime
   `θ[°], u[V], ψ̇[rad/s], δ[°]`. En unos segundos δ converge al error real del cero y ψ̇ baja a casi 0.

**Diagnóstico rápido**

| Síntoma | Causa probable |
|---|---|
| Se cae de inmediato hacia un lado, con u saturado | Un signo mal (paso 1) |
| Vibra rápido / zumba | Ruido en θ̇: sube `TAU_DTH` a 0.015–0.02 o baja `lqr_dth_max` |
| Oscila lento y crece | K_DTH bajo: baja `lqr_th_max` o revisa `Km` |
| La rueda se acelera hasta saturar | `TRIM_GAIN` con signo equivocado o cero muy mal: repite `z` |
| ψ̇ ruidosa | AS5600 lejos del imán o I²C lento; revisa montaje |

## 7. Límites a tener en cuenta

- Con fuente de 12 V (`Umax` = 6 V) el par máximo estimado es ~0.12 N·m: **no puede levantarse solo desde el tope**
  (23°): arranca levantándolo a mano.
- Si el shield acepta más voltaje (el GM4108 está especificado para 20 V), subir `P.Vbus` y `P.Umax` amplía el rango.
  Verifica primero el voltaje máximo del shield y de su regulador.
- `Km` y `Ke` por defecto son estimaciones de la hoja de datos; la identificación del paso 3 es lo que hace que
  la simulación coincida con el péndulo real.
