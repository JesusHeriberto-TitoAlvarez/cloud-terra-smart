import re

from src.config import GPT_MODEL_AVANZADO, TEMPERATURA_CONVERSACION, TEMPERATURA_DATOS_PERSONALES, openai_client
from src.data.chatbot_sheet_connector import update_user_field
from src.data.firestore_storage import guardar_mensaje, leer_historial

# FSM: extrae el nombre del usuario y actualiza estado en Google Sheets.
def procesar_nombre_usuario(numero_usuario, mensaje_usuario):
    """
    Extrae el nombre del mensaje usando GPT y lo guarda en Google Sheets.
    Si es válido, actualiza el estado y vuelve a ejecutar el flujo principal.
    Si es inválido, explica con naturalidad y espera una nueva entrada.
    """

    # Prompt para extraer nombre propio con GPT.
    prompt = [
        {"role": "system", "content": (
            "Eres un chatbot profesional conectado con Google Ads para ayudar a las personas a crear anuncios.\n"
            "Tu tarea específica es extraer únicamente el **NOMBRE PROPIO DEL USUARIO**.\n"
            "Puede tener como máximo **dos palabras**, si ambas son nombres propios válidos de persona (como 'José Miguel').\n"
            "Ejemplo: si el mensaje dice 'me llamo Heriberto Tito', debes devolver: 'Heriberto Tito'.\n"
            "Si el mensaje dice 'me llamo Jesús Heriberto Tito Álvarez', debes devolver: 'Jesús Heriberto'.\n"
            "No devuelvas apellidos, no devuelvas nombres de empresas, ni aceptes frases que no sean un nombre humano real.\n"
            "No incluyas saludos, explicaciones, signos ni comillas. Solo el nombre limpio, listo para usar en una conversación.\n"
            "El resultado debe estar capitalizado y sin errores ortográficos graves.\n"
            "**IMPORTANTE:** Si no puedes detectar un nombre válido de persona, debes devolver exactamente la palabra: NO_NAME\n"
            "No expliques, no inventes, no rellenes. Solo devuelve NO_NAME si no encuentras un nombre apropiado."
        )},
        {"role": "user", "content": mensaje_usuario}
    ]

    try:
        respuesta = openai_client.chat.completions.create(
            model=GPT_MODEL_AVANZADO,
            messages=prompt,
            temperature=TEMPERATURA_DATOS_PERSONALES,
            max_tokens=20
        )

        nombre_crudo = respuesta.choices[0].message.content.strip()

        if nombre_crudo.strip().upper() == "NO_NAME":
            nombre_limpio = "NO_NAME"
        else:
            nombre_limpio = re.sub(r"[^a-zA-ZáéíóúÁÉÍÓÚñÑüÜ ]", "", nombre_crudo).strip().title()
            palabras = nombre_limpio.split()
            nombre_limpio = " ".join(palabras[:2])  # máximo dos palabras

        if nombre_limpio.upper() == "NO_NAME" or len(nombre_limpio) < 2:
            historial = leer_historial(numero_usuario, max_user=3, max_bot=3)
            historial_texto = "".join([f"{m['role']}: {m['content']}\n" for m in historial])

            # Prompt para reintentar cuando el nombre no es valido.
            prompt_reintento = [{
                "role": "system",
                "content": (
                    f"Eres un chatbot profesional conectado con Google Ads que está ayudando a un usuario a crear sus anuncios.\n"
                    f"Le pediste que te diga su nombre, pero el mensaje que recibiste fue: \"{mensaje_usuario}\".\n"
                    f"A continuación puedes ver el historial reciente de la conversación entre ustedes:\n\n"
                    f"{historial_texto}\n"
                    "Ahora debes generar una respuesta breve, cálida y natural a ese mensaje, como si estuvieras hablando por WhatsApp.\n\n"
                    "IMPORTANTE: Además de esa respuesta, debes agregar OBLIGATORIAMENTE y de forma PARAFRASEADA el siguiente mensaje:\n"
                    "'Para poder continuar con la creación de sus anuncios nos debe indicar su nombre por favor. "
                    "Pero en caso que desee desconectarse de Google Ads debe escribir SALIR en mayúsculas y sin signos de puntuación.'\n\n"
                    "Usa máximo 5 líneas. No repitas literalmente lo que dijo el usuario. Mantén el tono humano y útil."
                )
            }]

            prompt_reintento.extend(historial)

            respuesta_reintento = openai_client.chat.completions.create(
                model=GPT_MODEL_AVANZADO,
                messages=prompt_reintento,
                temperature=TEMPERATURA_CONVERSACION,
                max_tokens=200
            )

            mensaje_reintento = respuesta_reintento.choices[0].message.content.strip()
            guardar_mensaje(numero_usuario, "assistant", mensaje_reintento)
            return mensaje_reintento

        # ✅ Nombre válido
        update_user_field(numero_usuario, "User Name", nombre_limpio)
        # 🟢 Cambio aplicado: ahora usamos la columna "Estado"
        update_user_field(numero_usuario, "Estado", "Nombre Registrado")

        # 🧠 Mostrar en logs, no en Firestore
        print(f"[LOG] Nombre registrado correctamente: {nombre_limpio} para número: {numero_usuario}")

        # 🧠 Importar aquí para evitar ciclo
        from src.services.FSM.flujo_creacion_campana import ejecutar_flujo_creacion_campana
        return ejecutar_flujo_creacion_campana(numero_usuario)

    except Exception:
        return "Hubo un problema al procesar tu nombre. ¿Podrías repetirlo por favor?"


