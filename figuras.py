"""Figuras calculadas de la vista «Cómo se hizo».

Todas se generan a partir de los parámetros reales guardados en metadatos.json
y de los lotes de prueba; ninguna es un dibujo decorativo.
"""
import numpy as np
import plotly.graph_objects as go

import modelo as M
from estilos import COLOR_MEDIDO, COLOR_MODELO, EJES, PLANTILLA

PRINCIPAL = M.META["modelo_recomendado"]
SPLIT = {"train": ("Entrenamiento", "#50808E"), "val": ("Validación", "#D8B26A"),
         "test": ("Prueba", "#B85042")}


def _base(fig, alto, hover="x unified", leyenda=True):
    fig.update_layout(height=alto, hovermode=hover, showlegend=leyenda, **PLANTILLA)
    fig.update_xaxes(**EJES)
    fig.update_yaxes(**EJES)
    return fig


def mu_temperatura():
    """La campana asimétrica que relaciona temperatura y velocidad de acidificación."""
    p = M.META["mock"]
    T = np.linspace(15, 42, 600)
    w = np.where(T <= p["T_opt"], p["w_low"], p["w_high"])
    mu = np.exp(-(((T - p["T_opt"]) / w) ** 2)) * 100

    fig = go.Figure()
    fig.add_vrect(x0=M.META["limite_temperatura"][0], x1=M.META["limite_temperatura"][1],
                  fillcolor="#A7BEAE", opacity=.18, line_width=0,
                  annotation_text="rango que puede pedir el MPC",
                  annotation_position="top left", annotation_font=dict(size=11, color="#4A6B58"))
    fig.add_trace(go.Scatter(x=T, y=mu, mode="lines", name="velocidad relativa",
                             line=dict(color="#B85042", width=3)))
    fig.add_vline(x=p["T_riesgo"], line=dict(color="#B85042", width=1.4, dash="dot"),
                  annotation_text=f"{p['T_riesgo']} °C · riesgo de Clostridium",
                  annotation_position="top right", annotation_font=dict(size=11, color="#B85042"))
    for x, txt, pos in [(22.0, "temperatura ambiente ", "middle right"),
                        (p["T_opt"], " óptimo", "bottom left")]:
        y = float(np.interp(x, T, mu))
        fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text", text=[txt],
                                 textposition=pos, showlegend=False,
                                 textfont=dict(size=11, color="#6C757D"),
                                 marker=dict(size=9, color="#1F2933")))
    fig.update_layout(xaxis_title="temperatura del tanque (°C)",
                      yaxis_title="velocidad de acidificación (% del máximo)")
    return _base(fig, 360, leyenda=False)


def particion_lotes():
    """Los 20 lotes, cada uno entero en entrenamiento, validación o prueba."""
    orden = list(M.CONDICIONES)
    # posición de cada lote dentro de su condición, común a las tres particiones
    por_cond = {c: [] for c in orden}
    for clave in SPLIT:
        for lote, cond in M.META["particion"][clave]:
            por_cond[cond].append((lote, clave))
    columna = {lote: i + 1 for cond in orden
               for i, (lote, _) in enumerate(sorted(por_cond[cond]))}

    fig = go.Figure()
    for clave, (etiqueta, color) in SPLIT.items():
        xs, ys, txt = [], [], []
        for lote, cond in M.META["particion"][clave]:
            xs.append(columna[lote])
            ys.append(M.condicion(cond)[0])
            txt.append(lote.replace("LOTE_ANON_", ""))
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="markers+text", name=etiqueta, text=txt,
            textfont=dict(size=11, color="#FFFFFF"), textposition="middle center",
            marker=dict(symbol="square", size=40, color=color,
                        line=dict(color="#FFFFFF", width=2)),
            hovertemplate="Lote %{text} · " + etiqueta + "<extra></extra>"))
    fig.update_layout(xaxis=dict(visible=False, range=[0.4, 5.6]),
                      yaxis=dict(categoryorder="array", categoryarray=orden[::-1]),
                      legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0))
    return _base(fig, 330, hover="closest")


def identificacion():
    """La señal PRBS y la respuesta del modelo ARX que se estimó con ella."""
    arx, mock = M.META["arx"], M.META["mock"]
    rng = np.random.default_rng(M.META["semilla"])
    n, dur = 520, 26
    u = np.empty(n)
    estado, k = 28.5, 0
    while k < n:
        largo = int(rng.integers(14, 42))
        u[k:k + largo] = estado
        estado = 34.5 if estado == 28.5 else 28.5
        k += largo
    y = np.full(n, mock["ph0"])
    a, b, c = arx["a"][0], arx["b"], arx["c"]
    for k in range(3, n):
        y[k] = -a * y[k - 1] + b[0] * u[k - 1] + b[1] * u[k - 2] + b[2] * u[k - 3] + c
    t = np.linspace(0, dur, n)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=u, mode="lines", name="consigna de temperatura (PRBS)",
                             line=dict(color="#2C5F2D", width=1.8, shape="hv"), yaxis="y2"))
    fig.add_trace(go.Scatter(x=t, y=y, mode="lines", name="pH que responde el modelo ARX",
                             line=dict(color="#B85042", width=2.6)))
    fig.add_vrect(x0=0, x1=dur * 0.7, fillcolor="#50808E", opacity=.09, line_width=0,
                  annotation_text="70 % · se estiman los coeficientes",
                  annotation_position="top left", annotation_font=dict(size=11, color="#3B6471"))
    fig.add_vrect(x0=dur * 0.7, x1=dur, fillcolor="#D8B26A", opacity=.16, line_width=0,
                  annotation_text="30 % · simulación libre",
                  annotation_position="top right", annotation_font=dict(size=11, color="#8A6E2F"))
    fig.update_layout(
        xaxis_title="tiempo (h)", yaxis_title="pH",
        yaxis2=dict(title="consigna (°C)", overlaying="y", side="right", range=[26, 44],
                    showgrid=False, tick0=28, dtick=4,
                    **{k: v for k, v in EJES.items() if k != "gridcolor"}),
        legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0))
    return _base(fig, 380)


def horizontes(lote):
    """Las tres formas de evaluar: un paso, el horizonte del MPC y el lote completo."""
    t, T = lote.tiempo_h.values, lote.temperatura_c.values
    ref, med = lote.ph_ref.values, lote.ph_medido.values
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=med, mode="lines", name="pH medido",
                             line=dict(color=COLOR_MEDIDO, width=3)))
    estilos = [(1, "1 paso", "#50808E", "solid"),
               (M.NP_MPC, f"{M.NP_MPC} pasos (horizonte del MPC)", "#D8B26A", "dash"),
               (None, "lote completo", "#B85042", "dot")]
    for h, etiqueta, color, trazo in estilos:
        y = M.simular(PRINCIPAL, t, T, ref, med, horizonte=h)
        e = M.rmse(y, med)
        fig.add_trace(go.Scatter(x=t, y=y, mode="lines", line=dict(color=color, width=2.2,
                                                                   dash=trazo),
                                 name=f"{etiqueta} · RMSE {e:.4f}"))
    fig.update_layout(xaxis_title="tiempo (h)", yaxis_title="pH",
                      legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0))
    return _base(fig, 420)


def deslizante(lote):
    """El horizonte deslizante: se predicen 15 pasos pero solo se usa el primero."""
    t, T = lote.tiempo_h.values, lote.temperatura_c.values
    ref, med = lote.ph_ref.values, lote.ph_medido.values
    fig = go.Figure()
    k0 = int(len(t) * 0.33)
    ventana = slice(k0 - 20, k0 + 60)
    fig.add_trace(go.Scatter(x=t[ventana], y=med[ventana], mode="lines", name="pH medido",
                             line=dict(color=COLOR_MEDIDO, width=3)))
    for i, inicio in enumerate([k0, k0 + 15, k0 + 30]):
        fin = inicio + M.NP_MPC + 1
        y = M.simular(PRINCIPAL, t[:fin], T[:fin], ref[:fin], med[:inicio], ph0=med[0],
                      horizonte=None)
        fig.add_trace(go.Scatter(
            x=t[inicio - 1:fin], y=np.concatenate([[med[inicio - 1]], y[inicio:fin]]),
            mode="lines", line=dict(color=COLOR_MODELO[PRINCIPAL], width=2,
                                    dash="dash"),
            opacity=1 - 0.28 * i,
            name=f"predicción desde la hora {t[inicio]:.1f}" if i == 0 else None,
            showlegend=(i == 0)))
        fig.add_trace(go.Scatter(x=[t[inicio]], y=[med[inicio]], mode="markers",
                                 marker=dict(size=10, color=COLOR_MODELO[PRINCIPAL],
                                             line=dict(color="#FFFFFF", width=2)),
                                 showlegend=False,
                                 hovertemplate="se aplica solo este primer paso<extra></extra>"))
    fig.update_layout(xaxis_title="tiempo (h)", yaxis_title="pH",
                      legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0))
    return _base(fig, 360)


def escalas():
    """Por qué hacen falta dos lazos: el pH es 27 veces más lento que la temperatura."""
    tau_T = M.META["mock"]["tau_s"] / 3600
    polo = -M.META["arx"]["a"][0]
    ts_proc = M.META["arx"]["ts_s"] * M.META["mock"]["escala_tiempo"]
    tau_ph = -ts_proc / np.log(polo) / 3600

    t = np.linspace(0, 24, 800)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=100 * (1 - np.exp(-t / tau_T)), mode="lines",
                             name=f"temperatura · τ = {tau_T * 60:.0f} min",
                             line=dict(color="#2C5F2D", width=3)))
    fig.add_trace(go.Scatter(x=t, y=100 * (1 - np.exp(-t / tau_ph)), mode="lines",
                             name=f"pH · τ = {tau_ph:.1f} h",
                             line=dict(color="#B85042", width=3)))
    for x, color, texto in [(tau_T, "#2C5F2D", "el PID ya terminó"),
                            (tau_ph, "#B85042", "el pH apenas va por el 63 %")]:
        fig.add_vline(x=x, line=dict(color=color, width=1.2, dash="dot"),
                      annotation_text=texto, annotation_position="top right",
                      annotation_font=dict(size=11, color=color))
    fig.add_hline(y=63.2, line=dict(color="#B0A99F", width=1, dash="dash"))
    fig.update_layout(xaxis_title="tiempo desde el cambio (h)",
                      yaxis_title="respuesta alcanzada (%)",
                      legend=dict(orientation="h", yanchor="bottom", y=1.04, x=0))
    return _base(fig, 340)
