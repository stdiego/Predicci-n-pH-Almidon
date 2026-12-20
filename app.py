"""Predicción del pH en la fermentación de almidón agrio de yuca.

Etapa 1 del despliegue del proyecto CRISP-DM
(Maestría en Automática, Universidad del Cauca).
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1  # noqa: F401  (para el diagrama en SVG)
from plotly.subplots import make_subplots

import modelo as M
import proceso as P
from estilos import CSS, COLOR_MEDIDO, COLOR_MODELO, COLOR_REF, COLOR_TEMP, EJES, PLANTILLA

st.set_page_config(page_title="Predicción de pH · almidón agrio de yuca",
                   page_icon="🧪", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(CSS, unsafe_allow_html=True)

PRINCIPAL = M.META["modelo_recomendado"]
ALTERNATIVOS = [m for m in M.nombres_modelos() if m != PRINCIPAL]


# ------------------------------------------------------------------ datos y cálculo
@st.cache_data
def lotes_demo():
    return pd.read_csv(M.RAIZ / "datos" / "lotes_prueba.csv")


@st.cache_data(show_spinner=False)
def simular(nombre, t, T, ref, medido, ph0, horizonte):
    """Envoltura con memoria: evita repetir la recursión al cambiar de pestaña."""
    return M.simular(nombre, np.array(t), np.array(T), np.array(ref),
                     None if medido is None else np.array(medido),
                     ph0=ph0, horizonte=horizonte)


def leer_csv(archivo):
    d = pd.read_csv(archivo)
    d.columns = [c.strip().lower() for c in d.columns]
    faltan = [c for c in ("tiempo_h", "temperatura_c") if c not in d.columns]
    if faltan:
        raise ValueError(f"Al archivo le faltan columnas: {', '.join(faltan)}")
    for c in ("ph_ref", "ph_medido"):
        if c not in d.columns:
            d[c] = np.nan
    return d


def separar_lotes(d):
    """Divide un archivo que puede traer varios lotes apilados.

    Usa la columna `lote` si existe; si no, corta donde el tiempo deja de avanzar.
    """
    if "lote" in d.columns and d["lote"].notna().any():
        trozos = [(str(k), g) for k, g in d.groupby("lote", sort=False)]
    else:
        t = d["tiempo_h"].values
        cortes = [0] + list(np.where(np.diff(t) <= 0)[0] + 1) + [len(d)]
        trozos = [(f"Tramo {i + 1}", d.iloc[a:b])
                  for i, (a, b) in enumerate(zip(cortes[:-1], cortes[1:]))]

    salida = {}
    for nombre, g in trozos:
        if len(g) <= M.K0 + 1:
            continue
        etiqueta = nombre.replace("LOTE_ANON_", "Lote ")
        if "condicion" in g.columns and g["condicion"].notna().any():
            etiqueta += f" · {M.condicion(g['condicion'].iloc[0])[0]}"
        salida[etiqueta] = g.sort_values("tiempo_h").reset_index(drop=True)
    return salida


def aplicar(fig, alto, hover="x unified"):
    fig.update_layout(height=alto, hovermode=hover, **PLANTILLA)
    fig.update_xaxes(**EJES)
    fig.update_yaxes(**EJES)
    return fig


def mostrar(fig, alto, hover="x unified"):
    """Dibuja la figura ocupando el ancho disponible y sin el logotipo de Plotly."""
    st.plotly_chart(aplicar(fig, alto, hover), width="stretch",
                    config={"responsive": True, "displaylogo": False,
                            "modeBarButtonsToRemove": ["lasso2d", "select2d"]})


def banda(fig, **kw):
    fig.add_hrect(y0=M.BANDA[0], y1=M.BANDA[1], fillcolor="#A7BEAE", opacity=0.20,
                  line_width=0, annotation_text="banda objetivo 3.5 – 4.0",
                  annotation_position="top left",
                  annotation_font=dict(size=11, color="#4A6B58"), **kw)


# ----------------------------------------------------------------------- cabecera
st.markdown(
    f"""
    <div class="cabecera">
      <h1>Predicción del pH en la fermentación de almidón agrio de yuca</h1>
      <p>Etapa 1 del despliegue · proyecto CRISP-DM de control predictivo ·
         Maestría en Automática, Universidad del Cauca</p>
      <span class="etiqueta">Modelo en uso: {PRINCIPAL}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------- barra lateral
with st.sidebar:
    st.header("Datos")
    origen = st.radio("Origen", ["Lote de ejemplo", "Mi archivo CSV"], label_visibility="collapsed")
    if origen == "Lote de ejemplo":
        demo = lotes_demo()
        etiquetas = {f"{l.replace('LOTE_ANON_', 'Lote ')} · {M.condicion(g.condicion.iloc[0])[0]}": l
                     for l, g in demo.groupby("lote", sort=False)}
        elegido = st.selectbox("Lote", list(etiquetas),
                               help="Cuatro lotes de prueba, cada uno operado de una forma "
                                    "distinta. Ninguno intervino en el ajuste del modelo.")
        d = demo[demo.lote == etiquetas[elegido]].reset_index(drop=True)
        titulo_lote = elegido
        nombre_cond, explica_cond = M.condicion(d.condicion.iloc[0])
        st.markdown(f'<p class="nota"><b>{nombre_cond}.</b> {explica_cond}. Es una forma de '
                    f'operar el tanque, no un modelo de predicción.</p>', unsafe_allow_html=True)
    else:
        subido = st.file_uploader("Archivo CSV", type="csv",
                                  help="Columnas tiempo_h y temperatura_c; "
                                       "opcionales ph_ref y ph_medido.")
        if subido is None:
            st.info("Sube un archivo para continuar.")
            st.markdown('<p class="nota">En la pestaña «Acerca del modelo» puedes '
                        'descargar un ejemplo con el formato exacto.</p>',
                        unsafe_allow_html=True)
            st.stop()
        try:
            partes = separar_lotes(leer_csv(subido))
        except ValueError as e:
            st.error(str(e))
            st.stop()
        if not partes:
            st.error(f"El archivo no tiene suficientes filas seguidas de un mismo lote "
                     f"(hacen falta más de {M.K0 + 1}).")
            st.stop()
        if len(partes) > 1:
            st.info(f"El archivo trae {len(partes)} lotes. Se analiza uno a la vez.")
            cual = st.selectbox("Lote del archivo", list(partes))
        else:
            cual = next(iter(partes))
        d = partes[cual]
        titulo_lote = f"{subido.name} · {cual}" if len(partes) > 1 else subido.name
        saltos = np.diff(d.tiempo_h.values)
        if np.any(saltos <= 0):
            st.warning("Hay instantes repetidos o fuera de orden dentro de este lote; "
                       "el resultado puede no tener sentido.")

    hay_medicion = d["ph_medido"].notna().sum() > M.K0
    paso_min = float(np.median(np.diff(d.tiempo_h))) * 60
    paso_txt = f"{paso_min:.0f} min" if paso_min >= 1 else f"{paso_min * 60:.0f} s"

    st.header("Horizonte")
    opciones = {f"Un paso · {paso_txt}": 1,
                f"Horizonte del MPC · {M.NP_MPC} pasos": M.NP_MPC,
                "Lote completo": None}
    if not hay_medicion:
        opciones = {"Lote completo": None}
        st.warning("Sin pH medido solo se puede recorrer el lote completo.")
    etiqueta_h = st.radio("Horizonte", list(opciones),
                          index=1 if len(opciones) > 1 else 0,
                          label_visibility="collapsed",
                          help="Un paso parte siempre de las dos últimas mediciones. "
                               "El horizonte del MPC vuelve a la medición cada 15 pasos. "
                               "El lote completo solo conoce el arranque.")
    horizonte = opciones[etiqueta_h]
    ph0 = None
    if not hay_medicion:
        ph0 = st.number_input("pH inicial del lote", 3.0, 7.5, 6.20, 0.05)

    cfg = ", ".join(f"{k} = {v}" for k, v in M.META["modelos"][PRINCIPAL].items() if k != "tipo")
    st.header("Modelo")
    st.markdown(
        f"""<div class="ficha"><div class="n">{PRINCIPAL}</div>
        <div class="d">Seleccionado en la Fase 4 por su error a {M.NP_MPC} pasos, que es el
        horizonte del control predictivo.<br>Ajuste: {cfg}.<br>
        Entrenado con {M.META['entrenado_con']['lotes']} lotes
        ({M.META['entrenado_con']['filas']} filas).<br>
        Ruido del sensor ≈ {M.RUIDO} unidades de pH.</div></div>""",
        unsafe_allow_html=True)
    st.markdown('<p class="nota">Los otros modelos están en la pestaña '
                '«Comparar modelos».</p>', unsafe_allow_html=True)

# datos comunes a todas las pestañas
t = d.tiempo_h.values
temp = d.temperatura_c.values
medido = d.ph_medido.values if hay_medicion else None
ref = d.ph_ref.values
ref_calc = np.nan_to_num(ref, nan=float(np.nanmin(medido)) if hay_medicion else 3.75)
clave = (tuple(t), tuple(temp), tuple(ref_calc),
         None if medido is None else tuple(medido), ph0, horizonte)

VISTAS = ["Simular un lote", "Comparar modelos", "Predicción puntual",
          "Cómo se hizo", "Acerca del modelo"]
vista = st.segmented_control("Vista", VISTAS, default=VISTAS[0],
                             label_visibility="collapsed") or VISTAS[0]
st.write("")

# ------------------------------------------------------------------ simular un lote
if vista == VISTAS[0]:
    with st.spinner("Recorriendo el lote…"):
        pred = simular(PRINCIPAL, *clave)

    res = M.resumen_lote(t, pred)
    c = st.columns(4)
    c[0].metric("pH final predicho", f"{res['pH final']:.3f}",
                f"{res['pH final'] - medido[-1]:+.3f} frente al medido" if hay_medicion else None,
                delta_color="off")
    horas = res["Horas hasta pH 4.0"]
    c[1].metric("Horas hasta pH 4.0", f"{horas:.1f} h" if np.isfinite(horas) else "no llega")
    c[2].metric("Termina en la banda", "sí" if res["Termina en banda"] else "no")
    if hay_medicion:
        e = M.rmse(pred, medido)
        c[3].metric("Error contra el medido", f"{e:.4f} pH",
                    f"{e / M.RUIDO:.1f}× el ruido del sensor", delta_color="off")
    else:
        c[3].metric("Error contra el medido", "sin medición")

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.7, 0.3],
                        vertical_spacing=0.12,
                        subplot_titles=(f"pH · {titulo_lote}", "Temperatura del tanque"))
    banda(fig, row=1, col=1)
    if not np.all(np.isnan(ref)):
        fig.add_trace(go.Scatter(x=t, y=ref, name="referencia", mode="lines",
                                 line=dict(color=COLOR_REF, dash="dot", width=2)), row=1, col=1)
    if hay_medicion:
        fig.add_trace(go.Scatter(x=t, y=medido, name="pH medido", mode="lines",
                                 line=dict(color=COLOR_MEDIDO, width=2.6)), row=1, col=1)
    fig.add_trace(go.Scatter(x=t, y=pred, name="pH predicho", mode="lines",
                             line=dict(color=COLOR_MODELO[PRINCIPAL], width=2.6, dash="dash")),
                  row=1, col=1)
    fig.add_trace(go.Scatter(x=t, y=temp, name="temperatura", mode="lines",
                             line=dict(color=COLOR_TEMP, width=2.2)), row=2, col=1)
    alto_t = max(float(np.nanmax(temp)) + 1.5, 36.5 if np.nanmax(temp) > 33 else -np.inf)
    fig.update_yaxes(range=[float(np.nanmin(temp)) - 1.5, alto_t], row=2, col=1)
    if np.nanmax(temp) > 33:
        fig.add_hline(y=35.5, line=dict(color="#B85042", width=1, dash="dot"),
                      annotation_text="35.5 °C · riesgo de Clostridium",
                      annotation_font=dict(size=11, color="#B85042"), row=2, col=1)
    fig.update_yaxes(title_text="pH", row=1, col=1)
    fig.update_yaxes(title_text="°C", row=2, col=1)
    fig.update_xaxes(title_text="tiempo (h)", row=2, col=1)
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.08, x=0))
    mostrar(fig, 580)

    if hay_medicion:
        with st.expander("Ver el error paso a paso"):
            err = pred - medido
            fe = go.Figure()
            fe.add_hrect(y0=-M.RUIDO, y1=M.RUIDO, fillcolor="#CADCFC", opacity=.55, line_width=0,
                         annotation_text=f"ruido del sensor ±{M.RUIDO}",
                         annotation_position="top left", annotation_font=dict(size=11))
            fe.add_trace(go.Scatter(x=t, y=err, mode="lines", name="error",
                                    line=dict(color=COLOR_MODELO[PRINCIPAL], width=2)))
            fe.add_hline(y=0, line=dict(color="#B0A99F", width=1))
            fe.update_layout(showlegend=False, yaxis_title="predicho − medido (pH)",
                             xaxis_title="tiempo (h)")
            mostrar(fe, 300)
            dentro = float(np.mean(np.abs(err[M.K0:]) <= M.RUIDO) * 100)
            st.markdown(f'<p class="nota">El {dentro:.0f} % de los instantes cae dentro del '
                        f'ruido del sensor.</p>', unsafe_allow_html=True)

    salida = d.copy()
    salida["ph_predicho"] = np.round(pred, 4)
    st.download_button("Descargar la predicción en CSV",
                       salida.to_csv(index=False).encode("utf-8"),
                       file_name="prediccion_ph.csv", mime="text/csv")

# --------------------------------------------------------------- comparar modelos
elif vista == VISTAS[1]:
    st.markdown('<p class="nota">Todos los modelos sobre el mismo lote y el mismo horizonte, '
                'para ver dónde se separan entre sí y del pH medido.</p>',
                unsafe_allow_html=True)
    visibles = st.multiselect("Modelos en la gráfica", M.nombres_modelos(),
                              default=M.nombres_modelos())
    if not visibles:
        st.info("Elige al menos un modelo para ver la comparación.")
        curvas = {}
    else:
        with st.spinner("Comparando modelos…"):
            curvas = {n: simular(n, *clave) for n in visibles}

        fig = go.Figure()
        banda(fig)
        if not np.all(np.isnan(ref)):
            fig.add_trace(go.Scatter(x=t, y=ref, name="referencia", mode="lines",
                                     line=dict(color=COLOR_REF, dash="dot", width=1.8)))
        if hay_medicion:
            fig.add_trace(go.Scatter(x=t, y=medido, name="pH medido", mode="lines",
                                     line=dict(color=COLOR_MEDIDO, width=3)))
        for n, y in curvas.items():
            fig.add_trace(go.Scatter(x=t, y=y, name=n, mode="lines",
                                     line=dict(color=COLOR_MODELO[n], width=2.2,
                                               dash="solid" if n == PRINCIPAL else "dash")))
        st.markdown(f"**{titulo_lote} · {etiqueta_h.lower()}**")
        fig.update_layout(yaxis_title="pH", xaxis_title="tiempo (h)",
                          legend=dict(orientation="h", yanchor="bottom", y=1.03, x=0))
        mostrar(fig, 520)

        if hay_medicion:
            izq, der = st.columns([1.15, 1])
            with izq:
                st.markdown("**Error en este lote**")
                fb = go.Figure()
                for etiqueta, h in [("1 paso", 1), (f"{M.NP_MPC} pasos", M.NP_MPC),
                                    ("lote completo", None)]:
                    clave_h = clave[:-1] + (h,)
                    fb.add_trace(go.Bar(
                        name=etiqueta, x=visibles,
                        y=[M.rmse(simular(n, *clave_h), medido) for n in visibles],
                        marker_line_width=0))
                tope = max(max(tr.y) for tr in fb.data)
                fb.add_hline(y=M.RUIDO, line=dict(color="#B85042", width=1.2, dash="dot"),
                             annotation_text=f"ruido del sensor · {M.RUIDO}",
                             annotation_position="bottom right",
                             annotation_font=dict(size=11, color="#B85042"))
                fb.update_layout(barmode="group", colorway=["#B85042", "#50808E", "#D8B26A"],
                                 yaxis_title="RMSE (pH, escala logarítmica)",
                                 legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0))
                fb.update_yaxes(type="log", dtick=1, tickformat=".3~g",
                                range=[float(np.log10(M.RUIDO * 0.5)),
                                       float(np.log10(tope * 2.2))])
                mostrar(fb, 400, hover="closest")
            with der:
                st.markdown("**Diferencia contra el pH medido**")
                fd = go.Figure()
                fd.add_hrect(y0=-M.RUIDO, y1=M.RUIDO, fillcolor="#CADCFC", opacity=.5, line_width=0)
                for n, y in curvas.items():
                    fd.add_trace(go.Scatter(x=t, y=y - medido, name=n, mode="lines",
                                            line=dict(color=COLOR_MODELO[n], width=1.9)))
                fd.add_hline(y=0, line=dict(color="#B0A99F", width=1))
                fd.update_layout(yaxis_title="predicho − medido (pH)", xaxis_title="tiempo (h)",
                                 showlegend=False)
                mostrar(fd, 400)

            tabla = pd.DataFrame({
                "Modelo": visibles,
                "RMSE en este lote": [round(M.rmse(curvas[n], medido), 4) for n in visibles],
                "Veces el ruido del sensor": [round(M.rmse(curvas[n], medido) / M.RUIDO, 1)
                                              for n in visibles],
                "pH final": [round(float(curvas[n][-1]), 3) for n in visibles],
            }).sort_values("RMSE en este lote")
            st.dataframe(tabla, hide_index=True, width="stretch", column_config={
                "RMSE en este lote": st.column_config.NumberColumn(format="%.4f"),
                "Veces el ruido del sensor": st.column_config.NumberColumn(format="%.1f×"),
                "pH final": st.column_config.NumberColumn(format="%.3f")})

# ------------------------------------------------------------------ predicción puntual
elif vista == VISTAS[2]:
    st.markdown('<p class="nota">Para una medición suelta: con el estado actual del tanque, '
                '¿cuál será el pH en el siguiente muestreo?</p>', unsafe_allow_html=True)
    ej = M.META["ejemplo_paso"]
    a, b, c = st.columns(3)
    with a:
        with st.container(border=True):
            st.markdown("**pH**")
            ph1 = st.number_input("pH actual", 2.5, 7.5, ej["ph_lag1"], 0.01)
            ph2 = st.number_input("pH del muestreo anterior", 2.5, 7.5, ej["ph_lag2"], 0.01)
            ph_ini = st.number_input("pH al inicio del lote", 3.0, 7.5, ej["ph0"], 0.05)
    with b:
        with st.container(border=True):
            st.markdown("**Temperatura (°C)**")
            T0 = st.number_input("Ahora", 15.0, 45.0, ej["T"][0], 0.1)
            T1 = st.number_input("Un muestreo antes", 15.0, 45.0, ej["T"][1], 0.1)
            T2 = st.number_input("Dos muestreos antes", 15.0, 45.0, ej["T"][2], 0.1)
            T3 = st.number_input("Tres muestreos antes", 15.0, 45.0, ej["T"][3], 0.1)
    with c:
        with st.container(border=True):
            st.markdown("**Tiempo y referencia**")
            th = st.number_input("Horas desde el inicio", 0.0, 120.0, ej["tiempo_h"], 0.5)
            ph_ref = st.number_input("pH de referencia", 3.0, 7.0, ej["ph_ref"], 0.05)
            st.markdown(f'<p class="nota">El modelo predice el siguiente muestreo al ritmo con '
                        f'el que aprendió: uno cada {M.PASO_H * 60:.0f} minutos de proceso. '
                        f'Para mirar más lejos, usa «Simular un lote».</p>',
                        unsafe_allow_html=True)

    dt = M.PASO_H
    tt = np.array([th - 3 * dt, th - 2 * dt, th - dt, th])
    TT = np.array([T3, T2, T1, T0])
    X = M.construir_atributos(tt, TT, np.full(4, ph_ref), ph_ini, np.array([3]), ph1, ph2)
    y = float(M.predecir(PRINCIPAL, X)[0])

    st.write("")
    m = st.columns(3)
    m[0].metric(f"pH previsto dentro de {dt * 60:.0f} min", f"{y:.3f}", f"{y - ph1:+.3f}",
                delta_color="off")
    if M.BANDA[0] <= y <= M.BANDA[1]:
        sitio = "dentro"
    elif abs(y - M.BANDA[1]) <= M.RUIDO or abs(y - M.BANDA[0]) <= M.RUIDO:
        sitio = "en el borde"
    else:
        sitio = "por encima" if y > M.BANDA[1] else "por debajo"
    m[1].metric("Respecto a la banda", sitio)
    m[2].metric("Respecto a la referencia", f"{y - ph_ref:+.3f}")

    fuera = M.fuera_de_rango(X[0])
    if fuera:
        st.warning(f"Hay valores fuera de lo que el modelo vio al entrenarse "
                   f"({', '.join(fuera)}). La predicción es una extrapolación.")
    if y > ph1 + M.RUIDO:
        st.info("El modelo predice que el pH sube. En una fermentación sana el pH solo baja, "
                "así que esto casi siempre significa que la combinación de valores no se "
                "parece a ningún tramo de los lotes con los que aprendió.")
    if T0 > 35.5:
        st.error("Temperatura por encima de 35.5 °C: riesgo de Clostridium. "
                 "El modelo lo registra, pero la decisión es del operario.")

    with st.expander("Comparar con los otros modelos y ver los atributos"):
        otros = pd.DataFrame({
            "Modelo": M.nombres_modelos(),
            "pH previsto": [round(float(M.predecir(n, X)[0]), 3) for n in M.nombres_modelos()],
        })
        izq, der = st.columns(2)
        izq.dataframe(otros, hide_index=True, width="stretch")
        der.dataframe(pd.DataFrame({"atributo": M.ATRIBUTOS, "valor": np.round(X[0], 4)}),
                      hide_index=True, width="stretch")

# ------------------------------------------------------------------- acerca del modelo
elif vista == VISTAS[3]:
    import figuras as F

    st.subheader("De la simulación a esta aplicación")
    st.markdown(P.INTRO)
    st.components.v1.html(
        '<div style="margin:0;background:transparent">' + P.DIAGRAMA + '</div>', height=330)
    st.write("")

    st.subheader("1. El proceso que se simula")
    st.markdown(P.PROBLEMA)
    st.latex(P.EC_PH)
    st.markdown(P.PH_TXT)
    st.latex(P.EC_MU)
    st.plotly_chart(F.mu_temperatura(), width="stretch",
                    config={"responsive": True, "displaylogo": False})
    st.markdown(P.MU_TXT)
    st.latex(P.EC_T)
    st.markdown(P.T_TXT)

    st.subheader("2. El lazo de control en ROS 2")
    st.markdown(P.LAZO)
    st.components.v1.html(
        '<div style="margin:0;background:transparent">' + P.GRAFO + '</div>', height=470)
    st.markdown(P.CASCADA_TXT)
    st.components.v1.html(
        '<div style="margin:0;background:transparent">' + P.CASCADA + '</div>', height=350)

    st.markdown("##### ¿Y por qué un PID adentro, si lo que se evalúa es el MPC?")
    st.markdown(P.POR_QUE_CASCADA)
    st.plotly_chart(F.escalas(), width="stretch",
                    config={"responsive": True, "displaylogo": False})
    st.markdown(P.CASCADA_RAZONES)

    izq, der = st.columns([1.25, 1])
    izq.markdown("**Qué hace cada nodo**")
    izq.dataframe(pd.DataFrame([
        ("sensor_node", "Simula el tanque y publica temperatura y pH"),
        ("mpc_node", "Resuelve el control predictivo y fija la consigna de temperatura"),
        ("temp_loop_node", "PID que sigue esa consigna, con anti-windup y corte a 40 °C"),
        ("actuator_node", "Convierte la orden en tiempo de encendido del calentador"),
        ("prbs_node", "Excita la consigna para identificar el modelo"),
        ("batch_monitor", "Declara terminado el lote según el pH"),
    ], columns=["Nodo", "Función"]), hide_index=True, width="stretch")
    der.markdown("**Cada cosa a su ritmo**")
    der.dataframe(pd.DataFrame([
        ("PID de temperatura", "5 s"),
        ("Lectura del sensor", "5 s"),
        ("MPC", "5 s"),
        ("Avance del simulador", "60 s de proceso por segundo real"),
    ], columns=["Tarea", "Periodo"]), hide_index=True, width="stretch")

    st.subheader("3. El experimento: cuatro condiciones, veinte lotes")
    st.dataframe(pd.DataFrame([
        (n, e) for n, e in (M.condicion(c) for c in M.CONDICIONES)
    ], columns=["Condición", "Qué se hace con la temperatura del tanque"]),
        hide_index=True, width="stretch")
    st.markdown('<p class="nota">Las dos condiciones con MPC se diferencian en la '
                'referencia que persiguen: una rampa lineal hacia el pH objetivo, o una '
                'trayectoria factible calculada de antemano. Sin control y con PID son las '
                'dos comparaciones obligadas: la primera muestra cuánto varía el proceso '
                'artesanal y la segunda separa el efecto de tener temperatura controlada '
                'del efecto de predecir.</p>', unsafe_allow_html=True)
    st.plotly_chart(F.particion_lotes(), width="stretch",
                    config={"responsive": True, "displaylogo": False})
    st.markdown(P.PARTICION_TXT)

    st.subheader("4. Cómo se identificó el modelo dinámico")
    st.markdown(P.IDENT_TXT)
    st.latex(P.EC_ARX)
    st.markdown(P.VALID_TXT)
    st.latex(P.EC_NRMSE)
    st.plotly_chart(F.identificacion(), width="stretch",
                    config={"responsive": True, "displaylogo": False})
    st.markdown('<p class="nota">La figura reproduce el ensayo con los coeficientes que '
                'salieron de él: la consigna salta en escalones impredecibles y el pH '
                'responde con su propia inercia.</p>', unsafe_allow_html=True)
    st.markdown(P.ARX_RES)
    a0 = M.META["arx"]["a"][0]
    b0, b1, b2 = M.META["arx"]["b"]
    st.latex(rf"y(k) = {-a0:.6f}\,y(k-1) {b0:+.6f}\,u(k-1) {b1:+.6f}\,u(k-2) "
             rf"{b2:+.6f}\,u(k-3) {M.META['arx']['c']:+.6f}")
    st.markdown(P.ARX_FIN)

    st.subheader("5. Cómo decide el control predictivo")
    st.markdown(P.MPC_TXT)
    st.latex(P.EC_MPC)
    st.latex(P.EC_MPC_R)
    st.markdown(P.MPC_DET)
    st.plotly_chart(F.deslizante(lotes_demo().query("lote == 'LOTE_ANON_17'")),
                    width="stretch", config={"responsive": True, "displaylogo": False})
    st.markdown('<p class="nota">Cada tramo punteado es una predicción a 15 pasos hecha en '
                'un instante distinto. El punto marca lo único que se ejecuta de cada una: '
                'el primer paso.</p>', unsafe_allow_html=True)
    st.markdown(P.MPC_CIERRE)

    st.subheader("6. De los archivos grabados a la tabla de datos")
    st.markdown(P.DATOS)
    st.latex(P.EC_RUIDO)
    st.markdown(P.RUIDO_TXT)
    st.markdown(P.MODELADO)
    st.latex(P.EC_NARX)
    st.markdown(P.HORIZ_TXT)
    st.plotly_chart(F.horizontes(lotes_demo().query("lote == 'LOTE_ANON_17'")),
                    width="stretch", config={"responsive": True, "displaylogo": False})

    st.subheader("7. Qué hace esta aplicación, y qué no")
    st.markdown(P.CIERRE)

elif vista == VISTAS[4]:
    st.subheader("Qué hace esta aplicación")
    st.markdown(
        f"""
Estima el pH del siguiente muestreo a partir del pH y la temperatura recientes.
Los coeficientes salen del cuaderno de la Fase 4 del proyecto
(**{M.META['origen']}**); aquí no se entrena nada, solo se evalúan las fórmulas.

El modelo que usa la aplicación es **{PRINCIPAL}**, elegido por su error a {M.NP_MPC} pasos,
que es el horizonte con el que trabaja el control predictivo. Los otros tres
({', '.join(ALTERNATIVOS)}) están en la pestaña «Comparar modelos».

**Límites que conviene tener presentes.** Todo se ajustó con datos de una simulación de
20 lotes; ninguna cifra es evidencia del comportamiento de una fermentación real.
A un paso el error ya está en el piso del ruido del sensor ({M.RUIDO} unidades de pH),
así que las diferencias entre modelos solo se notan a varios pasos.
        """
    )

    st.subheader("Los lotes no son modelos")
    st.markdown(
        """
Es la confusión más fácil de tener, porque en pantalla aparecen dos listas de cuatro.

Un **lote** es una fermentación concreta y su etiqueta dice **cómo se operó el tanque**
durante esa fermentación. Un **modelo** es una forma de **predecir el pH**, y funciona
sobre cualquier lote. El lote es el dato de entrada; el modelo, la herramienta.

Los cuatro lotes de prueba traen una condición de operación cada uno, a propósito: un
modelo de predicción tiene que servir también cuando el control falla o está apagado,
no solo cuando el MPC está haciendo bien su trabajo.
        """
    )
    demo = lotes_demo()

    @st.cache_data(show_spinner=False)
    def tabla_condiciones():
        filas = []
        for _, g in demo.groupby("lote", sort=False):
            nombre, explica = M.condicion(g.condicion.iloc[0])
            e = M.rmse(M.simular(PRINCIPAL, g.tiempo_h, g.temperatura_c, g.ph_ref,
                                 g.ph_medido, horizonte=M.NP_MPC), g.ph_medido)
            filas.append({"Condición del lote": nombre, "Qué se hizo con el tanque": explica,
                          f"Error del modelo a {M.NP_MPC} pasos": round(e, 4)})
        return pd.DataFrame(filas)

    tcond = tabla_condiciones()
    st.dataframe(tcond, hide_index=True, width="stretch", column_config={
        f"Error del modelo a {M.NP_MPC} pasos": st.column_config.NumberColumn(format="%.4f")})
    st.markdown('<p class="nota">El error del modelo es parejo en las cuatro condiciones: '
                'predice igual de bien un lote sin control que uno con control predictivo.</p>',
                unsafe_allow_html=True)

    st.subheader("Desempeño de los cuatro modelos")

    @st.cache_data(show_spinner="Evaluando los modelos…")
    def tabla_comparacion():
        filas = []
        for n in M.nombres_modelos():
            fila = {"Modelo": n}
            for h, etiqueta in [(1, "1 paso"), (M.NP_MPC, f"{M.NP_MPC} pasos"),
                                (None, "lote completo")]:
                errores = [M.rmse(M.simular(n, g.tiempo_h, g.temperatura_c, g.ph_ref,
                                            g.ph_medido, horizonte=h), g.ph_medido)
                           for _, g in demo.groupby("lote", sort=False)]
                fila[f"RMSE a {etiqueta}"] = round(float(np.mean(errores)), 4)
            filas.append(fila)
        return pd.DataFrame(filas)

    tc = tabla_comparacion()
    st.dataframe(tc, hide_index=True, width="stretch",
                 column_config={c: st.column_config.NumberColumn(c, format="%.4f")
                                for c in tc.columns if c != "Modelo"})
    st.markdown(
        f'<p class="nota">RMSE en unidades de pH, promedio de los 4 lotes de prueba. El ruido '
        f'del sensor ({M.RUIDO}) es el piso alcanzable a un paso. Estos valores son algo menores '
        f'que los del informe de la Fase 4 porque el modelo que se publica aquí se reajustó con '
        f'los {M.META["entrenado_con"]["lotes"]} lotes de entrenamiento y validación, no solo '
        f'con los 12 del entrenamiento.</p>', unsafe_allow_html=True)

    st.subheader("Formato del archivo CSV")
    st.markdown(
        "Una fila por muestreo, ordenadas por tiempo. `tiempo_h` y `temperatura_c` son "
        "obligatorias; `ph_ref` y `ph_medido` son opcionales, pero sin `ph_medido` solo se "
        "puede recorrer el lote completo a partir del pH inicial.\n\n"
        "Un archivo puede traer **varios lotes apilados**: si tiene una columna `lote` se "
        "separan por ella, y si no, se corta donde el tiempo vuelve a empezar. "
        "Siempre se analiza un lote a la vez."
    )
    ejemplo = demo[demo.lote == demo.lote.iloc[0]][
        ["tiempo_h", "temperatura_c", "ph_ref", "ph_medido"]].reset_index(drop=True)
    izq, der = st.columns([1.3, 1])
    izq.dataframe(ejemplo.head(6), hide_index=True, width="stretch")
    der.download_button("Descargar un lote de ejemplo en CSV",
                        ejemplo.to_csv(index=False).encode("utf-8"),
                        file_name="lote_ejemplo.csv", mime="text/csv")
    der.dataframe(pd.DataFrame({"atributo del modelo": M.ATRIBUTOS}),
                  hide_index=True, width="stretch", height=240)
