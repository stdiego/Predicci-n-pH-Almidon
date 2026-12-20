"""Texto, ecuaciones y diagramas de la sección «Cómo se hizo».

Todo lo que se afirma aquí sale del documento maestro del proyecto y de los
cuadernos de las fases 2, 3 y 4; ninguna cifra se escribió de memoria.
"""

DIAGRAMA = """
<svg viewBox="0 0 1180 330" width="100%" xmlns="http://www.w3.org/2000/svg"
     font-family="Inter, Source Sans Pro, system-ui, sans-serif" role="img"
     aria-label="Del proceso simulado a esta aplicación, en seis pasos">
  <defs>
    <marker id="f" markerWidth="9" markerHeight="9" refX="7" refY="3.2" orient="auto">
      <path d="M0,0 L7,3.2 L0,6.4 z" fill="#B0A99F"/>
    </marker>
    <style>
      .t  { font-size: 14px; font-weight: 700; fill: #1F2933; }
      .s  { font-size: 11.5px; fill: #6C757D; }
      .n  { font-size: 10.5px; font-weight: 700; fill: #B85042; letter-spacing: .08em; }
      .c  { fill: #FFFFFF; stroke: #E0D9D0; stroke-width: 1.4; }
      .cd { fill: #FBF7F2; stroke: #DCCFC1; stroke-width: 1.4; }
      .tw { font-size: 14px; font-weight: 700; fill: #FFFFFF; }
      .sw { font-size: 11.5px; fill: #FBE7E3; }
      .nw { font-size: 10.5px; font-weight: 700; fill: #FFD3CB; letter-spacing: .08em; }
    </style>
  </defs>

  <rect class="cd" x="8"   y="30" width="252" height="112" rx="13"/>
  <text class="n" x="28" y="56">PASO 1</text>
  <text class="t" x="28" y="78">Proceso simulado</text>
  <text class="s" x="28" y="99">Ecuaciones del pH y de la</text>
  <text class="s" x="28" y="115">temperatura, nodo sensor_node,</text>
  <text class="s" x="28" y="131">60 veces más rápido que el real</text>

  <rect class="cd" x="296" y="30" width="252" height="112" rx="13"/>
  <text class="n" x="316" y="56">PASO 2</text>
  <text class="t" x="316" y="78">Lazo de control en ROS 2</text>
  <text class="s" x="316" y="99">MPC fija la consigna de</text>
  <text class="s" x="316" y="115">temperatura, un PID la sigue;</text>
  <text class="s" x="316" y="131">4 condiciones × 5 lotes</text>

  <rect class="cd" x="584" y="30" width="252" height="112" rx="13"/>
  <text class="n" x="604" y="56">PASO 3</text>
  <text class="t" x="604" y="78">Grabación en rosbag2</text>
  <text class="s" x="604" y="99">Cada mensaje de cada tópico</text>
  <text class="s" x="604" y="115">queda en un archivo .db3,</text>
  <text class="s" x="604" y="131">20 lotes en total</text>

  <rect class="c"  x="872" y="30" width="252" height="112" rx="13"/>
  <text class="n" x="892" y="56">FASE 2</text>
  <text class="t" x="892" y="78">Lectura y exploración</text>
  <text class="s" x="892" y="99">Se decodifican los bags, se</text>
  <text class="s" x="892" y="115">alinean las señales y se revisa</text>
  <text class="s" x="892" y="131">la calidad de los datos</text>

  <rect class="c"  x="296" y="196" width="252" height="112" rx="13"/>
  <text class="n" x="316" y="222">FASE 3</text>
  <text class="t" x="316" y="244">Preparación de los datos</text>
  <text class="s" x="316" y="265">12 atributos, particiones por</text>
  <text class="s" x="316" y="281">lote y paquete sellado con</text>
  <text class="s" x="316" y="297">huellas SHA-256</text>

  <rect class="c"  x="584" y="196" width="252" height="112" rx="13"/>
  <text class="n" x="604" y="222">FASE 4</text>
  <text class="t" x="604" y="244">Modelado</text>
  <text class="s" x="604" y="265">Modelo dinámico ARX y seis</text>
  <text class="s" x="604" y="281">modelos de predicción, elegidos</text>
  <text class="s" x="604" y="297">por su error a 15 pasos</text>

  <rect x="872" y="196" width="252" height="112" rx="13" fill="#B85042"/>
  <text class="nw" x="892" y="222">AQUÍ</text>
  <text class="tw" x="892" y="244">Esta aplicación</text>
  <text class="sw" x="892" y="265">Carga los coeficientes ya</text>
  <text class="sw" x="892" y="281">ajustados y los evalúa; no</text>
  <text class="sw" x="892" y="297">entrena nada</text>

  <line x1="264" y1="86"  x2="290" y2="86"  stroke="#B0A99F" stroke-width="1.6" marker-end="url(#f)"/>
  <line x1="552" y1="86"  x2="578" y2="86"  stroke="#B0A99F" stroke-width="1.6" marker-end="url(#f)"/>
  <line x1="840" y1="86"  x2="866" y2="86"  stroke="#B0A99F" stroke-width="1.6" marker-end="url(#f)"/>
  <path d="M998,146 L998,170 L422,170 L422,190" fill="none" stroke="#B0A99F"
        stroke-width="1.6" marker-end="url(#f)"/>
  <line x1="552" y1="252" x2="578" y2="252" stroke="#B0A99F" stroke-width="1.6" marker-end="url(#f)"/>
  <line x1="840" y1="252" x2="866" y2="252" stroke="#B0A99F" stroke-width="1.6" marker-end="url(#f)"/>
</svg>
"""

GRAFO = """
<svg viewBox="0 0 1180 470" width="100%" xmlns="http://www.w3.org/2000/svg"
     font-family="Inter, Source Sans Pro, system-ui, sans-serif" role="img"
     aria-label="Grafo de nodos de ROS 2 y los tópicos que los conectan">
  <defs>
    <marker id="g" markerWidth="8" markerHeight="8" refX="7.2" refY="2.8"
            orient="auto" markerUnits="strokeWidth">
      <path d="M0,0 L7.2,2.8 L0,5.6 z" fill="#8FA3AD"/>
    </marker>
    <style>
      .nt { font-size: 13.5px; font-weight: 700; fill: #1F2933; }
      .nd { font-size: 11px; fill: #6C757D; }
      .tp { font-size: 11px; fill: #065A82; font-family: ui-monospace, Menlo, monospace; }
      .bx { fill: #FFFFFF; stroke: #CBD5DA; stroke-width: 1.5; }
      .bp { fill: #FDF3F1; stroke: #E3B5AD; stroke-width: 1.8; }
      .bg { fill: #F2F6F3; stroke: #B6CCBE; stroke-width: 1.8; }
      .ln { stroke: #8FA3AD; stroke-width: 1.5; fill: none; }
      .lb { font-size: 10.5px; fill: #6C757D; font-style: italic; }
    </style>
  </defs>

  <path class="ln" d="M148,180 L148,88 L419,88" marker-end="url(#g)"/>
  <text class="tp" x="168" y="78">/ferm/ph</text>

  <path class="ln" d="M646,88 L788,88 L788,169" marker-end="url(#g)"/>
  <text class="tp" x="664" y="78">/ferm/temp_setpoint</text>

  <path class="ln" d="M256,228 L669,228" marker-end="url(#g)"/>
  <text class="tp" x="402" y="218">/ferm/temperature</text>

  <path class="ln" d="M896,228 L939,228" marker-end="url(#g)"/>
  <text class="tp" x="866" y="170">/ferm/heater_cmd</text>

  <path class="ln" d="M148,276 L148,309" marker-end="url(#g)"/>
  <text class="tp" x="160" y="302">/ferm/ph</text>

  <path class="ln" d="M646,362 L830,362 L830,287" marker-end="url(#g)" stroke-dasharray="5 4"/>
  <text class="tp" x="662" y="352">/ferm/temp_setpoint</text>

  <path class="ln" d="M1053,276 L1053,440 L300,440 L300,262 L261,262" marker-end="url(#g)"/>
  <text class="lb" x="540" y="434">el calor sube la temperatura del tanque y cierra el lazo</text>

  <rect class="bg" x="40"  y="180" width="216" height="96" rx="12"/>
  <text class="nt" x="60"  y="214">sensor_node</text>
  <text class="nd" x="60"  y="234">Simula el tanque:</text>
  <text class="nd" x="60"  y="252">publica pH y temperatura</text>

  <rect class="bp" x="430" y="40"  width="216" height="96" rx="12"/>
  <text class="nt" x="450" y="74">mpc_node</text>
  <text class="nd" x="450" y="94">Control predictivo:</text>
  <text class="nd" x="450" y="112">decide la consigna de T</text>

  <rect class="bx" x="680" y="180" width="216" height="96" rx="12"/>
  <text class="nt" x="700" y="214">temp_loop_node</text>
  <text class="nd" x="700" y="234">PID de temperatura,</text>
  <text class="nd" x="700" y="252">corte de seguridad 40 °C</text>

  <rect class="bx" x="950" y="180" width="206" height="96" rx="12"/>
  <text class="nt" x="970" y="214">actuator_node</text>
  <text class="nd" x="970" y="234">Enciende y apaga</text>
  <text class="nd" x="970" y="252">el calentador</text>

  <rect class="bx" x="430" y="320" width="216" height="84" rx="12"/>
  <text class="nt" x="450" y="352">prbs_node</text>
  <text class="nd" x="450" y="372">Solo al identificar:</text>
  <text class="nd" x="450" y="390">excita la consigna</text>

  <rect class="bx" x="40"  y="320" width="216" height="84" rx="12"/>
  <text class="nt" x="60"  y="352">batch_monitor</text>
  <text class="nd" x="60"  y="372">Declara el fin del lote</text>
  <text class="nd" x="60"  y="390">cuando el pH se estabiliza</text>
</svg>
"""

CASCADA = """
<svg viewBox="0 0 1180 340" width="100%" xmlns="http://www.w3.org/2000/svg"
     font-family="Inter, Source Sans Pro, system-ui, sans-serif" role="img"
     aria-label="Diagrama de bloques del control en cascada">
  <defs>
    <marker id="c" markerWidth="8" markerHeight="8" refX="7.2" refY="2.8"
            orient="auto" markerUnits="strokeWidth">
      <path d="M0,0 L7.2,2.8 L0,5.6 z" fill="#8FA3AD"/>
    </marker>
    <style>
      .ct { font-size: 13px; font-weight: 700; fill: #1F2933; }
      .cs { font-size: 10.5px; fill: #6C757D; }
      .cl { font-size: 11px; fill: #065A82; }
      .cb { fill: #FFFFFF; stroke: #CBD5DA; stroke-width: 1.5; }
      .cm { fill: #FDF3F1; stroke: #E3B5AD; stroke-width: 1.8; }
      .cn { stroke: #8FA3AD; stroke-width: 1.5; fill: none; }
      .ce { font-size: 11.5px; font-weight: 700; fill: #B85042; }
      .ci { font-size: 11.5px; font-weight: 700; fill: #50808E; }
      .sg { font-size: 13px; font-weight: 700; fill: #6C757D; }
    </style>
  </defs>

  <rect x="110" y="16"  width="840" height="120" rx="14" fill="#FDFAF8" stroke="#EBDDD8"
        stroke-dasharray="6 4"/>
  <text class="ce" x="128" y="38">LAZO EXTERNO · horas · decide qué temperatura conviene</text>

  <rect x="110" y="152" width="840" height="120" rx="14" fill="#F5F9FA" stroke="#D5E4E8"
        stroke-dasharray="6 4"/>
  <text class="ci" x="128" y="174">LAZO INTERNO · minutos · mantiene esa temperatura</text>

  <text class="cl" x="8" y="92">referencia</text>
  <text class="cl" x="8" y="108">de pH</text>
  <path class="cn" d="M78,96 L148,96" marker-end="url(#c)"/>

  <circle cx="170" cy="96" r="16" fill="#FFFFFF" stroke="#8FA3AD" stroke-width="1.5"/>
  <path class="cn" d="M158,96 L182,96 M170,84 L170,108"/>
  <text class="sg" x="150" y="80">+</text>
  <text class="sg" x="150" y="124">−</text>

  <path class="cn" d="M186,96 L224,96" marker-end="url(#c)"/>
  <rect class="cm" x="230" y="66" width="180" height="60" rx="11"/>
  <text class="ct" x="250" y="92">MPC</text>
  <text class="cs" x="250" y="111">modelo ARX, Np = 15</text>

  <path class="cn" d="M410,96 L470,96 L470,212 L498,212" marker-end="url(#c)"/>
  <text class="cl" x="482" y="92">consigna 28–35 °C</text>

  <circle cx="520" cy="212" r="16" fill="#FFFFFF" stroke="#8FA3AD" stroke-width="1.5"/>
  <path class="cn" d="M508,212 L532,212 M520,200 L520,224"/>
  <text class="sg" x="500" y="196">+</text>
  <text class="sg" x="500" y="240">−</text>

  <path class="cn" d="M536,212 L574,212" marker-end="url(#c)"/>
  <rect class="cb" x="580" y="186" width="140" height="52" rx="11"/>
  <text class="ct" x="600" y="208">PID</text>
  <text class="cs" x="600" y="226">cada 5 s</text>

  <path class="cn" d="M720,212 L764,212" marker-end="url(#c)"/>
  <rect class="cb" x="770" y="186" width="140" height="52" rx="11"/>
  <text class="ct" x="790" y="208">Calentador</text>
  <text class="cs" x="790" y="226">0 a 100 %</text>

  <path class="cn" d="M910,212 L994,212" marker-end="url(#c)"/>
  <rect class="cb" x="1000" y="162" width="152" height="92" rx="12"/>
  <text class="ct" x="1020" y="192">Tanque</text>
  <text class="cs" x="1020" y="212">temperatura</text>
  <text class="cs" x="1020" y="229">y pH</text>

  <path class="cn" d="M1040,254 L1040,286 L520,286 L520,234" marker-end="url(#c)"/>
  <text class="cl" x="560" y="281">temperatura medida</text>

  <path class="cn" d="M1100,254 L1100,318 L170,318 L170,118" marker-end="url(#c)"/>
  <text class="cl" x="560" y="313">pH medido</text>
</svg>
"""


INTRO = """
Esta página explica de dónde sale cada número de la aplicación: qué se simuló, con qué
ecuaciones, cómo se grabó, cómo se convirtió en una tabla y cómo se ajustaron los modelos.
Nada de lo que verás aquí viene de una fermentación real: **todo procede de una simulación
Software-in-the-Loop**, y esa es la limitación más importante del trabajo.
"""

PROBLEMA = """
En una rallandería del Cauca el almidón agrio fermenta en tanques abiertos, sin controlar
nada, durante semanas. El pH final cambia mucho de un lote a otro y es justamente ese pH
el que decide el poder de panificación del almidón, así que la variabilidad se traduce en
producto desigual. El pH no se puede manipular directamente: lo único que se puede tocar es
la **temperatura**, y a través de ella la velocidad a la que trabajan las bacterias lácticas.

Para probar el software y el método antes de tocar un tanque real se escribió un proceso
simulado (`mock`) con una dinámica tomada de la literatura del Cauca (Alonso-Gómez et al.,
2016; Figueroa et al., 2018; Oliveira et al., 2021). Son tres ecuaciones.
"""

EC_PH = r"\frac{d\,\mathrm{pH}}{dt} \;=\; -\,\mu(T)\;\bigl(\mathrm{pH} - \mathrm{pH}_{\infty}\bigr)"

EC_MU = (r"\mu(T) \;=\; \mu_{0}\,\exp\left[-\left(\frac{T - T_{\mathrm{opt}}}"
         r"{w(T)}\right)^{\!2}\right], \qquad "
         r"w(T)=\begin{cases} w_{\mathrm{low}} & T \le T_{\mathrm{opt}} \\[2pt] "
         r"w_{\mathrm{high}} & T > T_{\mathrm{opt}}\end{cases}")

EC_T = r"\frac{dT}{dt} \;=\; \frac{T_{\mathrm{amb}} - T}{\tau} \;+\; k\,u"

PH_TXT = """
El pH cae hacia una asíntota: empieza en 6.61 y tiende a 3.55, que está dentro de la banda
objetivo. Lo que decide **qué tan rápido** cae es la temperatura, a través de μ(T).
"""

MU_TXT = """
Esta campana es asimétrica a propósito, y es la clave de todo el problema de control:
el ancho por debajo del óptimo es de 9.5 °C y por encima de solo 3.0 °C. Es decir, las
bacterias lácticas siguen trabajando razonablemente a temperatura ambiente, pero se
castigan muy rápido si la temperatura se pasa, con riesgo butírico (*Clostridium*) por
encima de 35.5 °C.

Por eso el MPC no puede simplemente subir la temperatura al máximo: el óptimo está en
35.0 °C, pegado al borde peligroso. Tiene que acercarse sin pasarse, y por eso la consigna
está acotada entre 28 y 35 °C.
"""

T_TXT = """
La temperatura responde al calentador con una constante de tiempo de 1800 s. Además, cada
lote simulado es distinto: μ₀, el pH inicial y la temperatura ambiente varían un 10 % de un
lote a otro, para que la condición sin control acidifique con alta dispersión, como ocurre
de verdad en las rallanderías. El simulador avanza 60 segundos de proceso por cada segundo
real, así que un lote de 30 horas se corre en media hora.
"""

LAZO = """
Todos los componentes son nodos de **ROS 2 Humble** escritos en Python con `rclpy`, que se
hablan por mensajes `std_msgs/Float32` bajo el espacio de nombres `/ferm`. Es el mismo
código que correría en la Raspberry Pi del banco real: lo único que cambia es que
`sensor_node` simula el tanque en vez de leer la sonda de pH y el DS18B20.
"""

CASCADA_TXT = """
El control es **en cascada** porque las dos partes del proceso van a velocidades muy
distintas. El lazo interno regula la temperatura del recipiente en minutos; el lazo externo
decide qué temperatura conviene para que el pH siga su referencia, en horas. Separarlos deja
que cada uno corra al ritmo que le toca y que el MPC razone sobre pH sin preocuparse por el
calentador.
"""

PARTICION_TXT = """
Los 20 lotes se repartieron **enteros**, nunca partidos por la mitad, y cuidando que cada
partición tuviera lotes de las cuatro condiciones. La razón es importante: si un lote se
partiera entre entrenamiento y prueba, el modelo vería en entrenamiento instantes casi
idénticos a los de prueba (separados por 5 minutos) y el error saldría mentirosamente bajo.
"""

IDENT_TXT = """
El MPC necesita un modelo que le diga cómo responde el pH a la consigna de temperatura.
Se excitó la consigna con una **secuencia binaria pseudoaleatoria** (PRBS, registro LFSR de
7 bits) entre 28.5 y 34.5 °C, para que el pH se moviera en todo el rango útil, y se estimó
un modelo **ARX** por mínimos cuadrados:
"""

EC_ARX = (r"y(k) \;=\; -\sum_{j=1}^{n_a} a_j\,y(k-j) \;+\; "
          r"\sum_{m=0}^{n_b-1} b_m\,u(k-n_k-m) \;+\; c")

VALID_TXT = """
Los coeficientes se estiman con el **70 % inicial** de los datos y se validan con el 30 %
restante en **simulación libre**: el modelo predice toda la trayectoria usando solo sus
propias salidas, sin volver a mirar el pH medido ni una sola vez. Es la prueba dura, mucho
más exigente que predecir un paso. El índice es el NRMSE:
"""

EC_NRMSE = (r"\mathrm{NRMSE} \;=\; 100\left(1 - \frac{\lVert y - \hat{y}\rVert}"
            r"{\lVert y - \bar{y}\rVert}\right)")

ARX_RES = """
El criterio era NRMSE ≥ 80 %, y entre las estructuras que lo cumplían se escogió la de
menor AIC. Ganó **ARX(1,3,1)**:
"""

ARX_FIN = """
La ganancia estática es de **−0.157 unidades de pH por °C**: más temperatura, menos pH, que
es lo que se esperaba. Y la prueba de que la temperatura sirve de verdad como entrada está
en el contraste: el mismo modelo **sin** la consigna de temperatura cae de 80.57 % a
**21.01 %** en validación.
"""

MPC_TXT = """
Con ese modelo, en cada instante el MPC resuelve un problema de mínimos cuadrados acotado:
"""

EC_MPC = (r"\min_{u}\; J \;=\; q \sum_{i=1}^{N_p}\bigl(\hat{y}(k+i) - r(k+i)\bigr)^{2}"
          r"\;+\; \lambda \sum_{j=0}^{N_c-1} \Delta u(k+j)^{2}")

EC_MPC_R = r"\text{sujeto a}\quad 28\,^\circ\mathrm{C} \;\le\; u(k+j) \;\le\; 35\,^\circ\mathrm{C}"

MPC_DET = """
El primer término pide que el pH siga la referencia; el segundo penaliza los cambios
bruscos de consigna, para no castigar el cultivo con saltos de temperatura. Con
**Np = 15**, **Nc = 5**, q = 1, λ = 0.001 y pH objetivo 3.75.

De las 15 predicciones y las 5 acciones que calcula, **solo se aplica la primera**; en el
siguiente instante se vuelve a resolver todo con la medición nueva. Eso es el horizonte
deslizante, y es lo que permite corregir el rumbo cuando el proceso se desvía.
"""

MPC_CIERRE = """
Un observador de perturbación de salida (`disturbance_gain = 0.05`) corrige el sesgo que
deja la microbiota propia de cada lote, que es distinta y desconocida. El problema se
resuelve con mínimos cuadrados acotados (BVLS) de SciPy: en los 20 lotes tardó
**1.08 ± 0.21 ms** por iteración, con un máximo de 2.84 ms, muy por debajo del periodo de
muestreo. El control cabe de sobra en el tiempo disponible.
"""

DATOS = """
Cada lote se grabó completo con **rosbag2**, que guarda todos los mensajes de todos los
tópicos en un archivo SQLite (`.db3`). De ahí en adelante empieza el trabajo de CRISP-DM.

**Fase 2 — Comprensión de los datos.** Se decodificaron los mensajes (formato CDR), se
alinearon las señales de cada tópico en una sola línea de tiempo por lote y se revisó la
calidad: valores faltantes, saltos, deriva. Aquí se midió también el **ruido del sensor
simulado**, a partir de la desviación de las segundas diferencias del pH, que para ruido
independiente vale σ·√6:
"""

EC_RUIDO = (r"\sigma \;=\; \frac{\mathrm{sd}\bigl(\Delta^{2} \mathrm{pH}\bigr)}"
            r"{\sqrt{6}} \;=\; 0.0099 \;\text{unidades de pH}")

RUIDO_TXT = """
Ese número es el piso de todo lo que viene después: ningún modelo puede predecir mejor que
el ruido de la propia medición, y por eso a un paso los cuatro modelos empatan.

**Fase 3 — Preparación.** Se construyeron **12 atributos** por instante, todos calculados
solo con información pasada para que no haya fuga: el pH de los dos muestreos anteriores,
la temperatura actual y la de los tres anteriores, la pendiente del pH, una estimación de
acidez titulable, el error de seguimiento, una alerta de temperatura y el tiempo
transcurrido. El paquete resultante se selló con **huellas SHA-256**, que la Fase 4
verifica antes de usarlo: si alguien edita un archivo a mano, el cuaderno se niega a correr.
"""

MODELADO = """
**Fase 4 — Modelado.** Además del ARX se entrenaron seis familias de modelos de predicción.
El que usa esta aplicación, el NARX polinómico de grado 2, expande los 12 atributos
escalados a sus 90 términos de grado ≤ 2 (los 12 originales, sus cuadrados y todos los
productos cruzados) y resuelve una regresión de cresta:
"""

EC_NARX = (r"\hat{y} \;=\; w_0 + \sum_{i=1}^{90} w_i\,\varphi_i(z), \qquad "
           r"\varphi \in \{z_i,\; z_i z_j\}, \qquad "
           r"\min_{w}\;\lVert \Phi w - y \rVert^{2} + \alpha \lVert w \rVert^{2}")

HORIZ_TXT = """
Lo que de verdad cambió el resultado del proyecto fue **cómo se evalúa**. La primera versión
medía solo un paso adelante, y así todos los modelos parecían perfectos. Se añadieron tres
formas de medir:

- **1 paso** — cada predicción parte de las dos mediciones anteriores. Mide poco: el error
  ya está en el piso del ruido.
- **15 pasos** — el modelo encadena sus propias predicciones durante el horizonte del MPC y
  solo entonces vuelve a mirar la medición. Es el número que importa, porque es exactamente
  lo que el MPC le pide al modelo.
- **Lote completo** — el modelo solo conoce el arranque y predice las 30 horas por su
  cuenta. Es la prueba más dura y la que más separa a unos modelos de otros.
"""

CIERRE = """
Esta aplicación es la **Etapa 1 del despliegue**: carga los coeficientes ya ajustados
(5 KB en total) y los evalúa. No entrena, no vuelve a leer los bags y no se conecta a
ningún tanque.

Lo que **no** se puede concluir de todo esto:

- Nada sobre el comportamiento de una fermentación real. El simulador reproduce una
  dinámica tomada de la literatura, no mediciones propias de un tanque.
- Nada sobre el producto. El criterio que de verdad le importa al productor es el poder de
  panificación del almidón, y eso no se puede medir en una simulación.
- Poco sobre la ventaja estadística del MPC. Con 5 lotes por condición, la prueba robusta
  de dispersión no alcanza a ser concluyente; haría falta llegar a 10 o 15 lotes.
"""


POR_QUE_CASCADA = """
Es la pregunta correcta, y la respuesta es que **el PID no compite con el MPC: lo hace
posible**. Hay cuatro razones.

**1. El pH no tiene actuador.** Lo único que existe físicamente en el tanque es un
calentador que se enciende y se apaga. El MPC no puede «mandar un pH»; ni siquiera puede
mandar una temperatura. Lo que decide es una **consigna** de temperatura, y hace falta algo
que la convierta en encendidos y apagados del relé. Ese algo es el PID.

**2. Las dos dinámicas van a velocidades incompatibles.** La temperatura del recipiente
responde con una constante de tiempo de 30 minutos; el pH, con una de 13.3 horas, 27 veces
más lenta. Un solo controlador que mandara directo al calentador tendría que muestrear cada
pocos segundos para no quemar el cultivo y, a la vez, mirar 30 horas adelante para que el pH
llegue a la banda. Serían decenas de miles de pasos de horizonte: computacionalmente
absurdo y numéricamente inestable.
"""

CASCADA_RAZONES = """
**3. Sin el lazo interno, el modelo ARX no tendría sentido.** El modelo que identificamos
relaciona la **consigna** de temperatura con el pH. Esa relación solo es estable si alguien
garantiza que la temperatura de verdad alcanza la consigna, pase lo que pase con la
temperatura ambiente, con la tapa del tanque o con la potencia del calentador. El PID es lo
que convierte la consigna en una entrada confiable; si no estuviera, el mismo valor de
consigna daría temperaturas distintas según el día y el modelo no serviría.

**4. La seguridad vive en el lazo rápido.** El corte a 40 °C, el anti-windup y el apagado
por pérdida del sensor tienen que actuar en segundos. Un lazo que decide cada varios minutos
no puede encargarse de eso.

**Y lo más importante para el experimento:** el PID **no es** lo que se está evaluando,
porque está presente en las dos condiciones que se comparan. En la condición «Control PID»
la consigna es fija en 32 °C y no hay MPC; en las condiciones con MPC, la misma
infraestructura recibe una consigna que alguien decide con el modelo, entre 28 y 35 °C. La
única diferencia entre las dos es **quién decide la consigna**, así que la comparación aísla
exactamente lo que aporta predecir. Si una condición no tuviera PID y la otra sí, la
comparación mediría dos cosas a la vez y no diría nada sobre el MPC.
"""
