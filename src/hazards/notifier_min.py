"""
notifier_min.py
Arma mensajes de alerta y delega el envío a services/message_service.py
"""

from src.services.message_service import send_message

# Construye el texto de alerta con base en localidad y parametros de lluvia.

def build_alert_text(localidad, nivel, detalles=None):
    d = detalles or {}
    p1 = d.get("precip_mm_1h", 0.0)
    p3 = d.get("precip_mm_3h", 0.0)
    p24 = d.get("precip_mm_24h", 0.0)

    # Texto auxiliar por si se requiere un mensaje alternativo mas breve.
    tips = (
        "Evita zonas bajas y riberas. Revisa desagües, eleva equipos y mantén documentos protegidos. "
        "Sigue reportes oficiales."
    )

    texto = (
        f"⚠️ *ALERTA DE LLUVIAS FUERTES* en *{localidad}*\n\n"
        f"Se esperan lluvias importantes en las próximas horas:\n"
        f"Por precaución:\n"
        f"• Mantente atento a los ríos y quebradas cercanas.\n"
        f"• Evita cruzar caminos o puentes si el agua sube.\n"
        f"• Guarda tus pertenencias en lugares altos.\n"
        f"• Avisa a tus vecinos y familiares.\n\n"
        f"🕒 *Tiempo estimado antes de lluvias fuertes:* entre 1 y 3 horas.\n\n"
        f"Este mensaje es una advertencia preventiva para cuidar tu seguridad.\n"
        f"— TerraSmart"
    )
    return texto

# API publica: arma y envia el mensaje de alerta.
def send_alert(number, localidad, nivel="ALTO", detalles=None):
    """
    number: string con código país (ej. '59169788504')
    """
    # Delegamos el envio al servicio centralizado de mensajeria.
    text = build_alert_text(localidad, nivel, detalles)
    # Maneja errores internamente; si tu send_message ya guarda historial, aquí no hace falta más.
    send_message(number, text)
