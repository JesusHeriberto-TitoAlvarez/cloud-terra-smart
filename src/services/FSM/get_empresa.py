from src.config import openai_client, GPT_MODEL_AVANZADO, TEMPERATURA_DATOS_PERSONALES, TEMPERATURA_CONVERSACION
from src.data.chatbot_sheet_connector import update_user_field
from src.data.firestore_storage import guardar_mensaje, leer_historial
import re

def procesar_nombre_empresa(numero_usuario, mensaje_usuario):
    """
    (REUSO DE NOMBRE) Extrae la LOCALIDAD/CIUDAD desde el mensaje y la guarda en Google Sheets.
    Escribe en columna 'Localidad' y actualiza 'Estado' a 'Localidad Registrada'.
    """

    prompt = [
        {"role": "system", "content": (
            "Eres un chatbot profesional. Tu tarea es extraer únicamente la LOCALIDAD o CIUDAD "
            "donde se ubica el negocio del usuario a partir de mensajes informales de WhatsApp.\n"
            "Devuelve solo el nombre de la localidad/ciudad (ej.: 'La Paz', 'Cochabamba', 'Santa Cruz de la Sierra').\n"
            "No incluyas país, direcciones, ni frases; solo la localidad. Si no detectas una localidad clara, devuelve exactamente: NO_LOCALIDAD."
        )},
        {"role": "user", "content": mensaje_usuario}
    ]

    try:
        r = openai_client.chat.completions.create(
            model=GPT_MODEL_AVANZADO,
            messages=prompt,
            temperature=TEMPERATURA_DATOS_PERSONALES,
            max_tokens=20
        )

        loc_raw = r.choices[0].message.content.strip()

        if loc_raw.upper() == "NO_LOCALIDAD":
            # Volver a pedir con tono cálido usando historial
            historial = leer_historial(numero_usuario, max_user=3, max_bot=3)
            historial_texto = "".join([f"{m['role']}: {m['content']}\n" for m in historial])

            prompt_retry = [{
                "role": "system",
                "content": (
                    "Genera un mensaje breve y cálido (máx. 5 líneas) pidiendo la localidad/ciudad del negocio. "
                    "Parafrasea algo como: 'Para continuar necesito la ciudad o localidad donde atiendes'. "
                    "Indica que puede salir escribiendo SALIR en mayúsculas. No repitas literal al usuario."
                    f"\n\nContexto reciente:\n{historial_texto}"
                )
            }]
            prompt_retry.extend(historial)

            rr = openai_client.chat.completions.create(
                model=GPT_MODEL_AVANZADO,
                messages=prompt_retry,
                temperature=TEMPERATURA_CONVERSACION,
                max_tokens=200
            )
            msg = rr.choices[0].message.content.strip()
            guardar_mensaje(numero_usuario, "assistant", msg)
            return msg

        localidad = re.sub(r"[^a-zA-ZáéíóúÁÉÍÓÚñÑüÜ ]", "", loc_raw).strip().title()

        # Guardar en Google Sheets
        update_user_field(numero_usuario, "Localidad", localidad)
        update_user_field(numero_usuario, "Estado", "Localidad Registrada")

        # Reingresar al flujo para finalizar
        from src.services.FSM.flujo_creacion_campana import ejecutar_flujo_creacion_campana
        return ejecutar_flujo_creacion_campana(numero_usuario)

    except Exception:
        return "Tu localidad no se pudo procesar. ¿Podrías decirme la ciudad/localidad por favor?"
