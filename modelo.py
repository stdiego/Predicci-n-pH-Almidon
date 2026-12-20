"""Carga de los modelos entrenados en la Fase 4 y predicción del pH.

Los coeficientes vienen de modelos/modelos.npz: aquí no se entrena nada, solo se
evalúan las mismas fórmulas del cuaderno CRISP_DM_Phase_4_Modeling_v2.ipynb.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

RAIZ = Path(__file__).parent
BANDA = (3.5, 4.0)


def _cargar():
    meta = json.loads((RAIZ / "modelos" / "metadatos.json").read_text(encoding="utf-8"))
    arr = dict(np.load(RAIZ / "modelos" / "modelos.npz"))
    return meta, arr


META, COEF = _cargar()
ATRIBUTOS = META["atributos"]
K0 = META["K0"]          # primer instante con T_lag3 disponible
NP_MPC = META["horizonte_mpc"]
RUIDO = META["ruido_sensor"]
PASO_H = META["paso_h"]   # separación entre muestreos con la que se entrenó


def poly2(X):
    """Expansión polinómica de grado 2, en el mismo orden que en el entrenamiento."""
    d = X.shape[1]
    return np.hstack([X] + [(X[:, i] * X[:, j])[:, None] for i in range(d) for j in range(i, d)])


def _escalar(X):
    return (X - COEF["mu"]) / COEF["sd"]


def predecir(nombre, X):
    """pH predicho para una matriz de atributos X (n filas x 12 columnas)."""
    X = np.atleast_2d(np.asarray(X, dtype=float))
    tipo = META["modelos"][nombre]["tipo"]
    if tipo == "persistencia":
        return X[:, ATRIBUTOS.index("ph_lag1")]
    Z = _escalar(X)
    if tipo == "ridge":
        return np.column_stack([np.ones(len(Z)), Z]) @ COEF["ridge_w"]
    if tipo == "narx2":
        P = (poly2(Z) - COEF["narx_mp"]) / COEF["narx_sp"]
        return np.column_stack([np.ones(len(P)), P]) @ COEF["narx_w"]
    if tipo == "mlp":
        H = np.tanh(Z @ COEF["mlp_W1"] + COEF["mlp_b1"])
        return H @ COEF["mlp_W2"] + COEF["mlp_b2"][0]
    raise ValueError(f"Modelo desconocido: {nombre}")


def construir_atributos(t, T, ref, ph0, k, ph1, ph2):
    """Los 12 atributos en los instantes k, con pH pasados ph1 = pH(k-1) y ph2 = pH(k-2).

    Es la misma función build_features de la Fase 3, verificada contra test.csv.
    """
    k = np.atleast_1d(np.asarray(k))
    ph1 = np.atleast_1d(np.asarray(ph1, dtype=float))
    ph2 = np.atleast_1d(np.asarray(ph2, dtype=float))
    cols = {
        "tiempo_h": t[k], "temperatura_c": T[k], "ph_lag1": ph1, "ph_lag2": ph2,
        "T_lag1": T[k - 1], "T_lag2": T[k - 2], "T_lag3": T[k - 3],
        "dph_dt_lag1": (ph1 - ph2) / (t[k] - t[k - 1]),
        "acidez_est_lag1": META["acidez"]["intercepto"]
                           + META["acidez"]["pendiente"] * np.maximum(0.0, ph0 - ph1),
        "error_seguimiento_lag1": ph1 - ref[k - 1],
        "alerta_clostridium": (T[k] > 35.5).astype(float),
        "en_banda_lag1": ((ph1 >= BANDA[0]) & (ph1 <= BANDA[1])).astype(float),
    }
    return np.column_stack([np.broadcast_to(np.asarray(cols[c], dtype=float), k.shape)
                            for c in ATRIBUTOS])


def simular(nombre, t, T, ref, ph_medido=None, ph0=None, horizonte=None):
    """Recorre un lote prediciendo el pH paso a paso.

    horizonte=1       -> cada predicción parte de los dos pH medidos anteriores
    horizonte=h       -> la predicción se reengancha a la medición cada h pasos
    horizonte=None    -> lote completo: solo se usan los pH medidos iniciales
    """
    t, T, ref = (np.asarray(v, dtype=float) for v in (t, T, ref))
    n = len(t)
    medido = None if ph_medido is None else np.asarray(ph_medido, dtype=float)
    if medido is None and ph0 is None:
        raise ValueError("Se necesita el pH medido o al menos el pH inicial del lote.")
    ph_ini = float(medido[0]) if medido is not None else float(ph0)

    pred = np.full(n, np.nan)       # lo que el modelo predice en cada instante
    estado = np.full(n, np.nan)     # el pH que se usa como retardo en el paso siguiente
    if medido is not None:
        pred[:K0] = estado[:K0] = medido[:K0]
    else:
        pred[:K0] = estado[:K0] = ph_ini

    desde_ancla = 0
    for k in range(K0, n):
        if horizonte is not None and medido is not None and desde_ancla >= horizonte:
            estado[k - 1], estado[k - 2] = medido[k - 1], medido[k - 2]
            desde_ancla = 0
        X = construir_atributos(t, T, ref, ph_ini, np.array([k]), estado[k - 1], estado[k - 2])
        pred[k] = estado[k] = float(predecir(nombre, X)[0])
        desde_ancla += 1
    return pred


def fuera_de_rango(x):
    """Atributos de x que caen fuera del rango visto en el entrenamiento."""
    r = META.get("rangos", {})
    return [a for a, v in zip(ATRIBUTOS, np.asarray(x, dtype=float))
            if a in r and not (r[a][0] <= v <= r[a][1])]


def rmse(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    m = ~(np.isnan(a) | np.isnan(b))
    return float(np.sqrt(np.mean((a[m] - b[m]) ** 2))) if m.any() else float("nan")


def resumen_lote(t, ph, ref=None):
    """Indicadores de proceso que lee el productor, no el modelo."""
    ph = np.asarray(ph, dtype=float)
    t = np.asarray(t, dtype=float)
    dentro = (ph >= BANDA[0]) & (ph <= BANDA[1])
    cruce = np.where(ph <= BANDA[1])[0]
    r = {
        "pH final": float(ph[-1]),
        "Horas hasta pH 4.0": float(t[cruce[0]]) if len(cruce) else float("nan"),
        "Horas dentro de la banda": float(np.sum(dentro) * np.median(np.diff(t))),
        "Termina en banda": bool(dentro[-1]),
    }
    if ref is not None:
        r["RMSE contra la referencia"] = rmse(ph, ref)
    return r


# Las cuatro formas de operar el tanque en el experimento. No son modelos: son
# condiciones de control del proceso, y los lotes de prueba traen una de cada una.
CONDICIONES = {
    "sin": ("Sin control", "La temperatura queda a la ambiente; nadie actúa sobre el tanque"),
    "pid": ("Control PID", "Un PID clásico mueve la consigna de temperatura"),
    "mpc_rampa": ("MPC con rampa", "El control predictivo sigue una rampa de pH"),
    "mpc_ref": ("MPC con referencia", "El control predictivo sigue la trayectoria de referencia"),
}


def condicion(clave):
    """Nombre y explicación de una condición de control."""
    return CONDICIONES.get(clave, (str(clave), ""))


def nombres_modelos():
    """Modelos disponibles, con el recomendado de primero."""
    rec = META["modelo_recomendado"]
    otros = [m for m in META["modelos"] if m != rec]
    return [rec] + otros
