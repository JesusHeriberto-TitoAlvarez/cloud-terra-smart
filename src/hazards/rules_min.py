# src/hazards/rules_min.py
import os

# Reglas minimas para determinar riesgo de inundacion segun precipitacion.

# Umbrales por defecto (modo producción)

# DEF_1H = 5.0
# DEF_3H = 15.0
# DEF_24H = 40.0

DEF_1H = 1.0
DEF_3H = 3.0
DEF_24H = 8.0


# Permite override por variables de entorno
UMBRAL_PRECIP_1H = float(os.getenv("HAZARDS_UMBRAL_1H", DEF_1H))
UMBRAL_PRECIP_3H = float(os.getenv("HAZARDS_UMBRAL_3H", DEF_3H))
UMBRAL_PRECIP_24H = float(os.getenv("HAZARDS_UMBRAL_24H", DEF_24H))

# Modo test (actívalo exportando HAZARDS_TEST_MODE=1)
# Overrides mas bajos para pruebas controladas.
if os.getenv("HAZARDS_TEST_MODE", "0") == "1":
    UMBRAL_PRECIP_1H = 0.1
    UMBRAL_PRECIP_3H = 0.3
    UMBRAL_PRECIP_24H = 1.0

def is_flood_risk(forecast: dict) -> bool:
    """Evalua el pronostico y devuelve True si supera algun umbral."""
    if not isinstance(forecast, dict):
        return False
    p1 = float(forecast.get("precip_mm_1h", 0.0) or 0.0)
    p3 = float(forecast.get("precip_mm_3h", 0.0) or 0.0)
    p24 = float(forecast.get("precip_mm_24h", 0.0) or 0.0)
    return (p1 >= UMBRAL_PRECIP_1H) or (p3 >= UMBRAL_PRECIP_3H) or (p24 >= UMBRAL_PRECIP_24H)
