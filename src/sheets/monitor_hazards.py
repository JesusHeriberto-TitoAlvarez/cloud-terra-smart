"""
monitor_hazards.py
Monitorea posibles inundaciones por localidad y envía alertas a usuarios registrados.
"""

import csv
import time
import unicodedata

from src.data.chatbot_sheet_connector import get_all_users
from src.hazards.notifier_min import send_alert
from src.hazards.provider_open_meteo import get_precip_forecast
from src.hazards.rules_min import is_flood_risk

# Ruta del CSV con localidades y coordenadas.
CSV_PATH = "src/hazards/locality_map_la_paz.csv"

def _norm(s: str) -> str:
    """normaliza: quita tildes, baja a minúsculas y trimea."""
    if not isinstance(s, str):
        return ""
    s = s.strip().lower()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return s

def _resolver_localidad_norm(user_loc_norm: str, localidades_norm_set):
    # 1) exacto
    if user_loc_norm in localidades_norm_set:
        return user_loc_norm
    # 2) substring en ambos sentidos (ej. "comunidad sorata" ↔ "sorata")
    for loc in localidades_norm_set:
        if loc in user_loc_norm or user_loc_norm in loc:
            return loc
    # 3) contiene todas las palabras (robusto para "sorata larecaja", "prov. sorata")
    user_tokens = user_loc_norm.split()
    for loc in localidades_norm_set:
        if all(t in user_tokens for t in loc.split()):
            return loc
    return None


def cargar_usuarios():
    """Lee los datos de Google Sheets (Number, Localidad) vía conector."""
    usuarios = get_all_users()  # Debe devolver una lista de dicts con keys 'Number' y 'Localidad'
    # Normalizamos Localidad para el match
    out = []
    for u in usuarios:
        loc = _norm(u.get("Localidad", ""))
        num = str(u.get("Number", "")).strip()
        if loc and num:
            out.append({"Number": num, "Localidad": loc})
    return out

def cargar_localidades():
    """Carga el CSV con las coordenadas de cada localidad."""
    localidades = []
    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            localidades.append({
                "localidad": row["localidad"].strip(),
                "localidad_norm": _norm(row["localidad"]),
                "lat": float(row["lat"]),
                "lon": float(row["lon"]),
            })
    return localidades

def _build_localidades_norm_set(localidades):
    return {l["localidad_norm"] for l in localidades}


def obtener_datos_precipitacion(localidades):
    """Consulta la API gratuita para cada localidad."""
    datos = {}
    for loc in localidades:
        forecast = get_precip_forecast(loc["lat"], loc["lon"])
        forecast["localidad"] = loc["localidad"]          # para mostrar bonito
        datos[loc["localidad_norm"]] = forecast           # para match rápido
        time.sleep(0.2)  # pequeña pausa para no saturar
    return datos

def evaluar_riesgos(datos_por_localidad_norm):
    """Filtra solo las localidades con riesgo."""
    riesgos = {}
    for loc_norm, forecast in datos_por_localidad_norm.items():
        if is_flood_risk(forecast):
            riesgos[loc_norm] = forecast
    return riesgos



# Envia alertas a usuarios con coincidencia de localidad.
def notificar_usuarios(usuarios, riesgos, localidades_norm_set=None):
    enviados = 0
    localidades_norm_set = localidades_norm_set or set(riesgos.keys())
    for u in usuarios:
        user_loc_norm = u["Localidad"]
        loc_norm_match = _resolver_localidad_norm(user_loc_norm, localidades_norm_set)
        if not loc_norm_match:
            continue  # no hay match tolerante
        if loc_norm_match in riesgos:
            det = riesgos[loc_norm_match]
            send_alert(u["Number"], det["localidad"], nivel="ALTO", detalles=det)
            enviados += 1
    return enviados




def ejecutar_monitor():
    print("Iniciando monitor de inundaciones...")
    usuarios = cargar_usuarios()
    if not usuarios:
        print("No hay usuarios con Localidad registrada.")
        return

    localidades = cargar_localidades()
    if not localidades:
        print("No hay localidades cargadas en el CSV.")
        return

    datos = obtener_datos_precipitacion(localidades)
    riesgos = evaluar_riesgos(datos)
    loc_set = _build_localidades_norm_set(localidades)

    if riesgos:
        print("Localidades CON riesgo:", [datos[k]["localidad"] for k in riesgos.keys()])
    else:
        print("No se detectó riesgo con los umbrales actuales.")

    enviados = notificar_usuarios(usuarios, riesgos, localidades_norm_set=loc_set)
    print(f"Localidades consultadas: {len(localidades)} | Con riesgo: {len(riesgos)} | Alertas enviadas: {enviados}")
    print("Ejecución finalizada.")


if __name__ == "__main__":
    ejecutar_monitor()
