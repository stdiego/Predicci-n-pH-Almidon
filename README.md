# Predicción de pH en la fermentación de almidón agrio de yuca

Aplicación web que estima el pH de una fermentación de almidón agrio de yuca
(*Manihot esculenta* Crantz) a partir del pH y la temperatura recientes.

Es la **Etapa 1 del despliegue** del proyecto CRISP-DM de control predictivo basado
en modelo (MPC) desarrollado en la Maestría en Automática de la Universidad del Cauca.
Los coeficientes provienen del cuaderno de la Fase 4; la aplicación no entrena nada,
solo evalúa las fórmulas ya ajustadas.

![Simulación de un lote](docs/captura_simulacion.png)

## Qué permite hacer

La aplicación trabaja con un solo modelo, el que seleccionó la Fase 4, y reserva una
vista aparte para ponerlos a todos sobre la misma gráfica.

| Vista | Para qué sirve |
|---|---|
| **Simular un lote** | Recorre un lote con el modelo seleccionado y dibuja el pH predicho junto al medido, la referencia y la banda objetivo 3.5 – 4.0 |
| **Comparar modelos** | Superpone los cuatro modelos en una sola gráfica, con el error de cada uno a los tres horizontes y la diferencia contra el pH medido |
| **Predicción puntual** | Con el estado actual del tanque, estima el pH del siguiente muestreo |
| **Acerca del modelo** | Desempeño en los lotes de prueba, formato del CSV y límites del trabajo |

El lote (de ejemplo o un CSV propio) y el horizonte se eligen una sola vez en la barra
lateral y valen para todas las vistas.

### Los lotes no son modelos

Es la confusión más fácil de tener, porque son dos listas de cuatro. Un **lote** es una
fermentación concreta y su etiqueta dice **cómo se operó el tanque**; un **modelo** es una
forma de **predecir el pH**, y funciona sobre cualquier lote. El lote es el dato de entrada;
el modelo, la herramienta.

| Lote de prueba | Qué se hizo con el tanque | Error del modelo a 15 pasos |
|---|---|---|
| Sin control | La temperatura queda a la ambiente; nadie actúa sobre el tanque | 0.0150 |
| Control PID | Un PID clásico mueve la consigna de temperatura | 0.0135 |
| MPC con rampa | El control predictivo sigue una rampa de pH | 0.0153 |
| MPC con referencia | El control predictivo sigue la trayectoria de referencia | 0.0144 |

Los cuatro lotes traen una condición de operación cada uno a propósito: un modelo de
predicción tiene que servir también cuando el control falla o está apagado, no solo cuando
el MPC está haciendo bien su trabajo. El error es parejo en las cuatro.

### Los modelos

- **NARX polinómico G2** (α = 0.1) — el que usa la aplicación; lo seleccionó la Fase 4 por su error a 15 pasos, que es el horizonte del MPC
- **Ridge** (α = 0.1)
- **MLP** (8 neuronas, tanh, α = 1e-4)
- **Persistencia** — repite el último pH medido; es la referencia mínima contra la que se comparan los demás

![Comparación de modelos](docs/captura_comparacion.png)

A un paso los cuatro modelos quedan pegados al piso del ruido del sensor; las diferencias
aparecen al predecir 15 pasos y, sobre todo, el lote completo.

![Error por modelo y horizonte](docs/captura_errores.png)

Para una medición suelta hay una vista de predicción a un paso, que avisa cuando los
valores de entrada se salen del rango con el que el modelo aprendió:

![Predicción puntual](docs/captura_paso.png)

## Desempeño en los 4 lotes de prueba

RMSE en unidades de pH, promedio de los cuatro lotes que nunca intervinieron en el ajuste.
El ruido del sensor simulado es **0.0099**, que es el piso alcanzable a un paso.

| Modelo | 1 paso | 15 pasos | Lote completo |
|---|---|---|---|
| **NARX polinómico G2** | **0.0122** | **0.0145** | **0.0758** |
| Ridge | 0.0125 | 0.0208 | 0.1509 |
| MLP (tanh) | 0.0127 | 0.0230 | 0.2036 |
| Persistencia | 0.0166 | 0.0730 | 1.6529 |

Estas cifras son algo mejores que las del informe de la Fase 4 (NARX 0.0164 a 15 pasos)
porque el modelo que se publica aquí se reajustó con los 16 lotes de entrenamiento y
validación, no solo con los 12 del entrenamiento. Los 4 lotes de prueba siguen siendo
datos que el modelo nunca vio.

## Límites que conviene tener presentes

- Todo se ajustó con datos de una **simulación** Software-in-the-Loop de 20 lotes en ROS 2.
  Ninguna cifra es evidencia del comportamiento de una fermentación real.
- A un paso el error ya está en el piso del ruido del sensor, así que las diferencias
  entre modelos solo se notan al predecir varios pasos por delante.
- El modelo predice el **siguiente muestreo** al ritmo con el que aprendió: uno cada
  5 minutos de proceso. Para horizontes mayores, la simulación encadena predicciones.
- Con combinaciones de entrada que no se parecen a ningún tramo de los lotes de
  entrenamiento, la expansión polinómica extrapola mal. La aplicación avisa cuando algún
  valor se sale del rango aprendido o cuando predice que el pH sube, lo que en una
  fermentación sana no ocurre.

## Cómo se hizo todo el proceso

La aplicación trae esta misma explicación en la vista **«Cómo se hizo»**, con los diagramas,
las ecuaciones y las figuras que siguen.

![De la simulación a esta aplicación](docs/captura_proceso.png)

### 1. El proceso que se simula

En una rallandería del Cauca el almidón agrio fermenta en tanques abiertos, sin controlar
nada, durante semanas. El pH final cambia mucho de un lote a otro y es ese pH el que decide
el poder de panificación del almidón, así que la variabilidad se traduce en producto
desigual. El pH no se puede manipular directamente: lo único que se puede tocar es la
**temperatura**, y a través de ella la velocidad a la que trabajan las bacterias lácticas.

Para probar el software antes de tocar un tanque real se escribió un proceso simulado
(`mock`) con dinámica tomada de la literatura del Cauca (Alonso-Gómez et al., 2016;
Figueroa et al., 2018; Oliveira et al., 2021). Son tres ecuaciones.

$$\frac{d\,\mathrm{pH}}{dt} = -\,\mu(T)\,\bigl(\mathrm{pH} - \mathrm{pH}_{\infty}\bigr)$$

El pH empieza en 6.61 y tiende a 3.55. Lo que decide **qué tan rápido** cae es la
temperatura, a través de μ(T):

$$\mu(T) = \mu_{0}\,\exp\left[-\left(\frac{T - T_{\mathrm{opt}}}{w(T)}\right)^{2}\right],
\qquad w(T) = \begin{cases} w_{\mathrm{low}} & T \le T_{\mathrm{opt}} \\ w_{\mathrm{high}} & T > T_{\mathrm{opt}} \end{cases}$$

![Velocidad de acidificación según la temperatura](docs/fig_mu.png)

Esta campana es asimétrica a propósito, y es la clave del problema de control: el ancho por
debajo del óptimo es de 9.5 °C y por encima de solo 3.0 °C. Las bacterias lácticas siguen
trabajando a temperatura ambiente, pero se castigan muy rápido si la temperatura se pasa,
con riesgo butírico (*Clostridium*) sobre 35.5 °C. Por eso el MPC no puede subir la
temperatura al máximo: el óptimo está en 35.0 °C, pegado al borde peligroso, y la consigna
va acotada entre 28 y 35 °C.

$$\frac{dT}{dt} = \frac{T_{\mathrm{amb}} - T}{\tau} + k\,u$$

La constante de tiempo es de 1800 s. Cada lote simulado es distinto: μ₀, el pH inicial y la
temperatura ambiente varían un 10 %. El simulador avanza 60 segundos de proceso por segundo
real.

### 2. El lazo de control en ROS 2

Nodos de **ROS 2 Humble** en Python (`rclpy`) comunicados por `std_msgs/Float32` bajo
`/ferm`. Es el mismo código que correría en la Raspberry Pi del banco real; lo único que
cambia es que `sensor_node` simula el tanque en vez de leer la sonda.

![Grafo de nodos y tópicos](docs/fig_nodos.png)

El control es **en cascada** porque las dos partes del proceso van a velocidades muy
distintas: el lazo interno regula la temperatura en minutos y el externo decide qué
temperatura conviene para que el pH siga su referencia, en horas.

![Control en cascada](docs/fig_cascada.png)

PID, lectura del sensor y MPC corren cada 5 s.

#### ¿Y por qué un PID adentro, si lo que se evalúa es el MPC?

El PID no compite con el MPC: lo hace posible.

1. **El pH no tiene actuador.** Lo único que existe en el tanque es un calentador que se
   enciende y se apaga. El MPC no puede «mandar un pH» ni siquiera una temperatura: decide
   una **consigna**, y hace falta algo que la convierta en encendidos del relé.
2. **Las dinámicas son incompatibles.** La temperatura responde con τ = 30 min; el pH, con
   τ = 13.3 h, 27 veces más lenta. Un solo controlador mandando directo al calentador
   tendría que muestrear cada segundos y mirar 30 horas adelante: decenas de miles de pasos
   de horizonte.

   ![Las dos escalas de tiempo](docs/fig_escalas.png)

3. **Sin el lazo interno el modelo ARX no tendría sentido.** El modelo relaciona la
   *consigna* con el pH, y esa relación solo es estable si alguien garantiza que la
   temperatura de verdad alcanza la consigna, pase lo que pase con el ambiente o la tapa.
4. **La seguridad vive en el lazo rápido.** El corte a 40 °C y el anti-windup actúan en
   segundos; un lazo que decide cada varios minutos no puede encargarse de eso.

Y lo más importante para el experimento: el PID **no es** lo que se evalúa, porque está en
las dos condiciones que se comparan. En «Control PID» la consigna es fija en 32 °C y no hay
MPC; en las condiciones con MPC la misma infraestructura recibe una consigna calculada con
el modelo. La única diferencia es **quién decide la consigna**, así que la comparación aísla
exactamente lo que aporta predecir.

### 3. El experimento: cuatro condiciones, veinte lotes

![Partición de los 20 lotes](docs/fig_particion.png)

Los 20 lotes se repartieron **enteros**, nunca partidos por la mitad, y cuidando que cada
partición tuviera lotes de las cuatro condiciones. Si un lote se partiera entre
entrenamiento y prueba, el modelo vería en entrenamiento instantes casi idénticos a los de
prueba (separados por 5 minutos) y el error saldría mentirosamente bajo.

### 4. Identificación del modelo dinámico

Se excitó la consigna con una **PRBS** (registro LFSR de 7 bits) entre 28.5 y 34.5 °C y se
estimó un modelo **ARX** por mínimos cuadrados:

$$y(k) = -\sum_{j=1}^{n_a} a_j\,y(k-j) + \sum_{m=0}^{n_b-1} b_m\,u(k-n_k-m) + c$$

Los coeficientes se estiman con el **70 % inicial** y se validan con el 30 % restante en
**simulación libre**: el modelo predice toda la trayectoria usando solo sus propias salidas,
sin volver a mirar el pH medido.

$$\mathrm{NRMSE} = 100\left(1 - \frac{\lVert y - \hat{y}\rVert}{\lVert y - \bar{y}\rVert}\right)$$

![Ensayo de identificación](docs/fig_identificacion.png)

El criterio era NRMSE ≥ 80 % y, entre las estructuras que lo cumplían, la de menor AIC.
Ganó **ARX(1,3,1)**:

$$y(k) = 0.993771\,y(k-1) - 0.000941\,u(k-1) + 0.000531\,u(k-2) - 0.000568\,u(k-3) + 0.051104$$

Ganancia estática **−0.157 pH/°C**, 95.15 % en entrenamiento y **80.57 % en validación**.
El mismo modelo **sin** la entrada de temperatura cae a **21.01 %**.

### 5. El control predictivo

$$\min_{u}\; J = q \sum_{i=1}^{N_p}\bigl(\hat{y}(k+i) - r(k+i)\bigr)^{2} + \lambda \sum_{j=0}^{N_c-1} \Delta u(k+j)^{2}$$

$$\text{sujeto a}\quad 28\,^\circ\mathrm{C} \le u(k+j) \le 35\,^\circ\mathrm{C}$$

Con Np = 15, Nc = 5, q = 1, λ = 0.001 y pH objetivo 3.75. De las 15 predicciones y las 5
acciones que calcula, **solo se aplica la primera**; en el siguiente instante se vuelve a
resolver con la medición nueva.

![Horizonte deslizante](docs/fig_deslizante.png)

Un observador de perturbación (`disturbance_gain = 0.05`) corrige el sesgo de la microbiota
de cada lote. Se resuelve con BVLS de SciPy en **1.08 ± 0.21 ms**, máximo 2.84 ms.

### 6. De los archivos grabados a la tabla

Cada lote se grabó con **rosbag2** en un archivo SQLite (`.db3`).

**Fase 2** — se decodificaron los mensajes (CDR), se alinearon las señales en una línea de
tiempo por lote y se revisó la calidad. Aquí se midió el ruido del sensor a partir de las
segundas diferencias del pH, que para ruido independiente vale σ·√6:

$$\sigma = \frac{\mathrm{sd}\bigl(\Delta^{2}\mathrm{pH}\bigr)}{\sqrt{6}} = 0.0099 \;\text{unidades de pH}$$

Ese número es el piso: ningún modelo puede predecir mejor que el ruido de la propia
medición, y por eso a un paso los cuatro modelos empatan.

**Fase 3** — se construyeron los **12 atributos**, todos con información pasada para evitar
fuga, y el paquete se selló con **SHA-256**, que la Fase 4 verifica antes de usarlo.

**Fase 4** — el NARX polinómico de grado 2 expande los 12 atributos escalados a sus 90
términos de grado ≤ 2 y resuelve una regresión de cresta:

$$\hat{y} = w_0 + \sum_{i=1}^{90} w_i\,\varphi_i(z), \qquad \varphi \in \{z_i,\; z_i z_j\},
\qquad \min_{w}\;\lVert \Phi w - y \rVert^{2} + \alpha \lVert w \rVert^{2}$$

Lo que de verdad cambió el resultado fue **cómo se evalúa**. La primera versión medía solo
un paso adelante y todos los modelos parecían perfectos:

![Los tres horizontes de evaluación](docs/fig_horizontes.png)

### 7. Qué no se puede concluir

- Nada sobre una fermentación real: el simulador reproduce literatura, no mediciones propias.
- Nada sobre el producto: el poder de panificación no se puede medir en una simulación.
- Poco sobre la ventaja estadística del MPC: con 5 lotes por condición la prueba robusta de
  dispersión no es concluyente; harían falta 10 o 15.

## Formato del archivo CSV

Una fila por muestreo, ordenadas por tiempo:

| Columna | Obligatoria | Descripción |
|---|---|---|
| `tiempo_h` | sí | Horas desde el inicio del lote |
| `temperatura_c` | sí | Temperatura del tanque en °C |
| `ph_ref` | no | pH de referencia del controlador |
| `ph_medido` | no | pH medido; sin él solo se puede simular el lote completo desde el pH inicial |
| `lote` | no | Identificador del lote, si el archivo trae varios apilados |
| `condicion` | no | Cómo se operó el tanque (`sin`, `pid`, `mpc_rampa`, `mpc_ref`) |

Un archivo puede traer **varios lotes apilados**: si tiene columna `lote` se separan por
ella y, si no, se corta donde el tiempo vuelve a empezar. Siempre se analiza un lote a la
vez, porque mezclar lotes en una sola serie no tiene sentido físico.

`datos/lotes_prueba.csv` es justamente un archivo de ese tipo: trae los cuatro lotes de
prueba, uno por condición.

## Ejecutar en el computador

```bash
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
pip install -r requirements.txt
streamlit run app.py
```

Se abre en `http://localhost:8501`.

## Publicar en GitHub

Desde la carpeta del proyecto:

```bash
git init -b main
git add .
git commit -m "Aplicación de predicción de pH, Etapa 1 del despliegue"
git remote add origin https://github.com/<usuario>/<repositorio>.git
git push -u origin main
```

## Publicar en Streamlit Community Cloud

1. Entra a [share.streamlit.io](https://share.streamlit.io) e inicia sesión con la cuenta de GitHub.
2. **Create app → Deploy a public app from GitHub**.
3. Repositorio: el que acabas de subir · Rama: `main` · Archivo principal: `app.py`.
4. **Deploy**. La primera construcción instala las dependencias y tarda unos minutos.

No hace falta configurar nada más: no hay claves ni secretos, y los modelos van dentro
del repositorio (5 KB).

## Estructura

```
.
├── app.py                      interfaz de Streamlit
├── modelo.py                   carga de coeficientes, atributos y simulación recursiva
├── estilos.py                  paleta, hoja de estilos y plantilla de las gráficas
├── requirements.txt
├── modelos/
│   ├── modelos.npz             escalador, expansión polinómica y pesos de cada modelo
│   └── metadatos.json          atributos, rangos de entrenamiento y desempeño
├── datos/
│   └── lotes_prueba.csv        los 4 lotes de prueba, uno por condición
└── docs/                       capturas para este archivo
```

## Procedencia

Proyecto CRISP-DM de la asignatura de Bioinformática, Maestría en Automática,
Facultad de Ingeniería Electrónica y Telecomunicaciones, Universidad del Cauca.
Autor: Diego Fernando Tulcán Silva. Uso académico.
