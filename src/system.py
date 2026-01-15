from src.services.response_service import generar_respuesta
from src.services.intention_router import preparar_historial_con_inyeccion
from src.config import USAR_FIRESTORE
from src.services.FSM.flujo_creacion_campana import ejecutar_flujo_creacion_campana
from src.data.firestore_storage import guardar_mensaje
from src.data.chatbot_sheet_connector import get_user_field, update_user_field

if not USAR_FIRESTORE:
    from src.data.conversation_storage import guardar_en_historial


def get_response(text, numero_usuario):
    """
    Procesa el mensaje del usuario y genera una respuesta para WhatsApp.
    Flujo FSM: Nombre y luego Localidad. Usa exclusivamente la columna "Estado".
    """
    texto = text.strip()

    # 🔴 SALIR — exactamente "SALIR"
    if texto == "SALIR":
        respuesta = "Listo, saliste del proceso. Si quieres retomarlo, escribe: CREAR CAMPAÑA 😊"

        if USAR_FIRESTORE:
            guardar_mensaje(numero_usuario, "assistant", respuesta)

        # Limpiar solo lo que usamos en este flujo
        campos_a_borrar = ["User Name", "Localidad"]
        for campo in campos_a_borrar:
            update_user_field(numero_usuario, campo, "")

        # Reiniciar estado único
        update_user_field(numero_usuario, "Estado", "no iniciada")
        return respuesta

    # 🟢 INICIAR flujo — exactamente "CREAR CAMPAÑA"
    if texto == "CREAR CAMPAÑA":
        # Si no tiene estado, o está finalizado, arrancar desde cero
        estado_actual = get_user_field(numero_usuario, "Estado")
        if not estado_actual or estado_actual in ["", "Finalizado"]:
            update_user_field(numero_usuario, "Estado", "no iniciada")
        return ejecutar_flujo_creacion_campana(numero_usuario)

    # 🔁 FSM activo si el "Estado" indica que estamos en medio del proceso
    estado = get_user_field(numero_usuario, "Estado")
    if estado in ["Esperando Nombre", "Nombre Registrado", "Esperando Localidad"]:
        return ejecutar_flujo_creacion_campana(numero_usuario, texto)

    # ⚪️ Proceso normal: intenciones + GPT
    resultado = preparar_historial_con_inyeccion(texto, numero_usuario)

    if resultado.get("respuesta_directa"):
        respuesta = resultado["respuesta_directa"]
        if not USAR_FIRESTORE:
            guardar_en_historial(numero_usuario, {"role": "user", "content": text})
            guardar_en_historial(numero_usuario, {"role": "assistant", "content": respuesta})
        return respuesta

    return generar_respuesta(text, numero_usuario, resultado["historial"])
