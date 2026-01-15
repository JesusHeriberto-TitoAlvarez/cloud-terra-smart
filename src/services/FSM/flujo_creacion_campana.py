from src.config import GPT_MODEL_AVANZADO, TEMPERATURA_CONVERSACION, openai_client
from src.data.chatbot_sheet_connector import get_user_field, update_user_field
from src.data.firestore_storage import leer_historial
from src.services.FSM.get_empresa import procesar_nombre_empresa  # reusamos nombre para Localidad
from src.services.FSM.get_nombre import procesar_nombre_usuario

# Flujo FSM minimo para registro de usuario (nombre y localidad).

def ejecutar_flujo_creacion_campana(numero_usuario, mensaje_usuario=None):
    """
    Flujo minimal basado en una sola columna 'Estado':
      no iniciada -> (pide Nombre) -> Esperando Nombre
      Esperando Nombre -> get_nombre -> Nombre Registrado
      Nombre Registrado -> (pide Localidad) -> Esperando Localidad
      Esperando Localidad -> get_empresa (reusado) -> Localidad Registrada
      Localidad Registrada -> (felicita) -> Finalizado
    """

    estado = get_user_field(numero_usuario, "Estado")

    # 1) Inicio: pedir nombre.
    if estado == "no iniciada":
        historial = leer_historial(numero_usuario, max_user=3, max_bot=3)
        mensajes = [{"role": h["role"], "content": h["content"]} for h in historial]
        mensajes.insert(0, {
            "role": "system",
            "content": (
                "Eres un chatbot profesional y amable por WhatsApp. "
                "Di en un solo mensaje (máx. 5 líneas) que estás conectado a Google Ads para ayudar a crear anuncios "
                "y que necesitas el nombre del usuario para registrar el avance. No saludes con frases largas."
            )
        })

        r = openai_client.chat.completions.create(
            model=GPT_MODEL_AVANZADO,
            messages=mensajes,
            temperature=TEMPERATURA_CONVERSACION,
            max_tokens=180
        )

        update_user_field(numero_usuario, "Estado", "Esperando Nombre")

        txt = r.choices[0].message.content.strip()
        if ("google ads" not in txt.lower()) or ("nombre" not in txt.lower()):
            return "Estoy conectado a Google Ads para ayudarte. ¿Me dices tu nombre por favor?"
        return txt

    # 2) Captura de nombre.
    if estado == "Esperando Nombre":
        return procesar_nombre_usuario(numero_usuario, mensaje_usuario)

    # 3) Ya hay nombre: pedir localidad.
    if estado == "Nombre Registrado":
        historial = leer_historial(numero_usuario, max_user=3, max_bot=3)
        mensajes = [{"role": h["role"], "content": h["content"]} for h in historial]
        mensajes.insert(0, {
            "role": "system",
            "content": (
                "Eres un chatbot amable. Pide ahora, con naturalidad y en un solo mensaje (máx. 5 líneas), "
                "la localidad o ciudad donde se ubica el negocio del usuario. No repitas el historial."
            )
        })

        r = openai_client.chat.completions.create(
            model=GPT_MODEL_AVANZADO,
            messages=mensajes,
            temperature=TEMPERATURA_CONVERSACION,
            max_tokens=160
        )

        update_user_field(numero_usuario, "Estado", "Esperando Localidad")

        txt = r.choices[0].message.content.strip()
        if ("localidad" not in txt.lower()) and ("ciudad" not in txt.lower()):
            return "Gracias. Ahora, ¿en qué ciudad o localidad atiendes?"
        return txt

    # 4) Captura de localidad.
    if estado == "Esperando Localidad":
        return procesar_nombre_empresa(numero_usuario, mensaje_usuario)  # reuso: ahora extrae localidad

    # 5) Finalizar.
    if estado == "Localidad Registrada":
        update_user_field(numero_usuario, "Estado", "Finalizado")

        historial = leer_historial(numero_usuario, max_user=3, max_bot=3)
        mensajes = [{"role": h["role"], "content": h["content"]} for h in historial]
        mensajes.insert(0, {
            "role": "system",
            "content": (
                "El usuario ya registró su nombre y su localidad. "
                "Escribe un único mensaje breve (máx. 5 líneas) que FELICITE por completar el registro y se despida amablemente."
            )
        })

        r = openai_client.chat.completions.create(
            model=GPT_MODEL_AVANZADO,
            messages=mensajes,
            temperature=TEMPERATURA_CONVERSACION,
            max_tokens=150
        )

        return r.choices[0].message.content.strip()

    # Estado desconocido → re-inicializar suavemente
    return "Sigamos. ¿Me confirmas tu nombre por favor?"
