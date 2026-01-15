"""
provider_open_meteo.py
Consulta la API de Open-Meteo para obtener precipitaciones por coordenadas.
"""

from datetime import datetime, timezone

import requests

# Endpoint base de Open-Meteo.
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

def _safe_float(x, default=0.0):
    """Convierte a float sin romper el flujo si hay valores invalidos."""
    try:
        return float(x)
    except Exception:
        return default

def get_precip_forecast(lat, lon):
    """
    Devuelve un dict con precipitación (mm) agregada para las próximas horas.
    return: {
        "localidad": (se completa en el monitor),
        "precip_mm_1h": float,
        "precip_mm_3h": float,
        "precip_mm_24h": float,
        "timestamp_fuente": "YYYY-MM-DDTHH:MM:SSZ"
    }
    """
    # Parametros para la API de Open-Meteo.
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "precipitation",
        "forecast_days": 2,       # suficiente para cubrir 24h hacia adelante
        "timezone": "UTC",
    }

    try:
        r = requests.get(OPEN_METEO_URL, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        # En caso de error, devolvemos 0s para no romper el flujo
        return {
            "precip_mm_1h": 0.0,
            "precip_mm_3h": 0.0,
            "precip_mm_24h": 0.0,
            "timestamp_fuente": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "error": f"{type(e).__name__}: {e}",
        }

    hours = data.get("hourly", {}).get("time", []) or []
    precip = data.get("hourly", {}).get("precipitation", []) or []
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if not hours or not precip:
        return {
            "precip_mm_1h": 0.0,
            "precip_mm_3h": 0.0,
            "precip_mm_24h": 0.0,
            "timestamp_fuente": now_iso,
            "error": "Sin datos horarios en Open-Meteo",
        }

    # Tomamos desde la "siguiente hora" en adelante (índice 0 ya es la hora actual/futura)
    # y sumamos las primeras 1, 3 y 24 entradas si existen.
    # Sumamos las primeras 1, 3 y 24 horas desde el primer punto disponible.
    p1 = _safe_float(precip[0]) if len(precip) >= 1 else 0.0
    p3 = sum(_safe_float(x) for x in precip[:3]) if len(precip) >= 3 else sum(_safe_float(x) for x in precip)
    p24 = sum(_safe_float(x) for x in precip[:24]) if len(precip) >= 24 else sum(_safe_float(x) for x in precip)

    return {
        "precip_mm_1h": round(p1, 2),
        "precip_mm_3h": round(p3, 2),
        "precip_mm_24h": round(p24, 2),
        "timestamp_fuente": now_iso,
    }
