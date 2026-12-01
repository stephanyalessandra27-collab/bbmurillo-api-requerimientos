import csv
import os
from datetime import datetime

from flask import Flask, jsonify

app = Flask(__name__)

FORMATO = "%Y-%m-%d %H:%M"
RUTA_CSV = os.path.join(os.path.dirname(__file__), "despachos.csv")


def plazo_horas():
    """Lee el plazo desde la variable de entorno (por defecto, 48 horas)."""
    return float(os.environ.get("PLAZO_HORAS", "48"))


def leer_despachos():
    with open(RUTA_CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@app.route("/salud")
def salud():
    return jsonify({"estado": "ok"})


@app.route("/indicadores")
def indicadores():
    plazo = plazo_horas()
    evaluados = 0
    a_tiempo = 0
    for fila in leer_despachos():
        if fila["estado"] != "despachado":
            continue  # los pendientes aún no tienen fecha de salida
        aprobado = datetime.strptime(fila["fecha_aprobacion"], FORMATO)
        salida = datetime.strptime(fila["fecha_salida"], FORMATO)
        horas = (salida - aprobado).total_seconds() / 3600
        evaluados += 1
        if horas <= plazo:
            a_tiempo += 1
    cumplimiento = round(a_tiempo / evaluados * 100, 1) if evaluados else 0.0
    return jsonify({
        "plazo_horas": plazo,
        "evaluados": evaluados,
        "a_tiempo": a_tiempo,
        "cumplimiento_pct": cumplimiento,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
