"""Hoja de estilos y paleta de la aplicación."""

PALETA = {
    "terracota": "#B85042",
    "arena": "#E7E8D1",
    "salvia": "#A7BEAE",
    "pizarra": "#50808E",
    "azul": "#065A82",
    "tinta": "#1F2933",
    "grafito": "#6C757D",
    "niebla": "#E8E2DA",
    "crema": "#F7F4EF",
}

# un color por modelo, para que se reconozcan igual en todas las gráficas
COLOR_MODELO = {
    "NARX polinómico G2": "#B85042",
    "Ridge": "#065A82",
    "MLP (tanh)": "#50808E",
    "Persistencia": "#A6A29B",
}
COLOR_MEDIDO = "#1F2933"
COLOR_REF = "#B0A99F"
COLOR_TEMP = "#2C5F2D"

CSS = """
<style>
@keyframes aparecer {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: none; }
}

.block-container { padding-top: 2.2rem; max-width: 1400px; }

/* ---------- cabecera ---------- */
.cabecera {
  background: linear-gradient(110deg, #FBF9F6 0%, #F2EDE6 55%, #E9E2D8 100%);
  border: 1px solid #E8E2DA;
  border-left: 5px solid #B85042;
  border-radius: 16px;
  padding: 1.35rem 1.6rem 1.2rem;
  margin-bottom: 1.4rem;
  animation: aparecer .45s ease both;
}
.cabecera h1 {
  font-size: 1.85rem; line-height: 1.22; margin: 0 0 .35rem;
  color: #1F2933; font-weight: 700; letter-spacing: -.015em;
}
.cabecera p { margin: 0; color: #6C757D; font-size: .92rem; }
.etiqueta {
  display: inline-block; margin-top: .75rem; padding: .22rem .7rem;
  background: #B85042; color: #fff; border-radius: 999px;
  font-size: .76rem; font-weight: 600; letter-spacing: .01em;
}

/* ---------- selector de vista ---------- */
[data-testid="stSegmentedControl"] { margin-bottom: .2rem; }
[data-testid="stSegmentedControl"] button {
  border-radius: 10px !important; font-weight: 600; padding: .45rem 1.05rem;
  transition: background .18s ease, color .18s ease, transform .15s ease;
}
[data-testid="stSegmentedControl"] button:hover { transform: translateY(-1px); color: #B85042; }

/* ---------- pestañas ---------- */
.stTabs [data-baseweb="tab-list"] { gap: .25rem; border-bottom: 1px solid #E8E2DA; }
.stTabs [data-baseweb="tab"] {
  border-radius: 10px 10px 0 0; padding: .6rem 1.1rem; font-weight: 500;
  transition: background .18s ease, color .18s ease;
}
.stTabs [data-baseweb="tab"]:hover { background: #F4F1EC; color: #B85042; }
.stTabs [data-baseweb="tab-panel"] { animation: aparecer .35s ease both; padding-top: 1.1rem; }
[data-testid="stMain"] [data-testid="stVerticalBlock"] > div:nth-child(n+3) { animation: aparecer .32s ease both; }

/* ---------- indicadores ---------- */
[data-testid="stMetric"] {
  background: #fff; border: 1px solid #E8E2DA; border-radius: 14px;
  padding: .9rem 1.05rem;
  transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}
[data-testid="stMetric"]:hover {
  transform: translateY(-3px); border-color: #D6CCC0;
  box-shadow: 0 8px 20px rgba(31,41,51,.09);
}
[data-testid="stMetricLabel"] { color: #6C757D; font-size: .82rem; }
[data-testid="stMetricValue"] { font-size: 1.75rem; letter-spacing: -.02em; }

/* ---------- barra lateral ---------- */
[data-testid="stSidebar"] { background: #FBF9F6; border-right: 1px solid #E8E2DA; }
[data-testid="stSidebar"] h2 {
  font-size: 1rem; text-transform: uppercase; letter-spacing: .07em;
  color: #6C757D; font-weight: 700;
}
.ficha {
  background: #fff; border: 1px solid #E8E2DA; border-left: 3px solid #B85042;
  border-radius: 12px; padding: .8rem .9rem; margin: .2rem 0 .6rem;
}
.ficha .n { font-weight: 700; color: #1F2933; font-size: .95rem; }
.ficha .d { color: #6C757D; font-size: .8rem; margin-top: .25rem; line-height: 1.45; }

/* ---------- contenedores y controles ---------- */
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 14px; }
.stButton button, .stDownloadButton button {
  border-radius: 10px; font-weight: 600;
  transition: transform .15s ease, box-shadow .15s ease;
}
.stButton button:hover, .stDownloadButton button:hover {
  transform: translateY(-2px); box-shadow: 0 6px 14px rgba(184,80,66,.22);
}
[data-testid="stExpander"] { border-radius: 12px; border-color: #E8E2DA; }
.js-plotly-plot { animation: aparecer .4s ease both; }
hr { border-color: #E8E2DA; }
.nota { color: #6C757D; font-size: .83rem; line-height: 1.5; }
</style>
"""

PLANTILLA = dict(
    font=dict(family="Inter, Source Sans Pro, system-ui, sans-serif", size=13, color="#1F2933"),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#E8E2DA",
                    font=dict(color="#1F2933", size=12)),
    margin=dict(t=56, b=44, l=62, r=20),
    transition=dict(duration=350, easing="cubic-in-out"),
)

EJES = dict(gridcolor="#EDE8E1", zerolinecolor="#E0D9D0", linecolor="#E0D9D0",
            title_font=dict(size=12, color="#6C757D"), tickfont=dict(size=11, color="#6C757D"))
