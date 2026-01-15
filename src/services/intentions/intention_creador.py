from src.config import GPT_MODEL_AVANZADO, TEMPERATURA_INTENCIONES, openai_client
from src.services.helpers.helper_creador import obtener_respuesta_creador_dinamica

# Intencion: detectar preguntas sobre el creador del chatbot.

def es_pregunta_sobre_creador(mensaje_usuario):
    """
    Esta función determina si el mensaje del usuario es una pregunta sobre quién creó el chatbot.

    Usa GPT para interpretar la intención del mensaje.
    No importa si el usuario escribe: "¿Quién te creó?", "¿Quién te hizo?" o "¿Quién te programó?",
    GPT evaluará la intención y responderá 'sí' o 'no'.
    """

    prompt = [
        {"role": "system", "content": (
            "Eres un detector de intenciones. Tu tarea es analizar el siguiente mensaje del usuario y determinar "
            "si está preguntando sobre el creador, diseñador, programador, desarrollador, inventor, autor o cualquier persona que haya construido este chatbot. "
            "También considera formas informales como: papá del bot, hacedor, quien lo hizo, quien lo montó, o dueño del chatbot. "
            "Responde únicamente con 'sí' o 'no'.\n\n"
            "Ejemplos:\n"
            "Usuario: '¿Quién te creó?'\nRespuesta: 'sí'\n"
            "Usuario: '¿Quién es tu papá?'\nRespuesta: 'sí'\n"
            "Usuario: '¿Quién fue tu hacedor?'\nRespuesta: 'sí'\n"
            "Usuario: '¿Quién te montó?'\nRespuesta: 'sí'\n"
            "Usuario: '¿Cómo funciona Google Ads?'\nRespuesta: 'no'\n"
            "Usuario: '¿Qué presupuesto necesito para una campaña?'\nRespuesta: 'no'\n"
            "Ahora analiza el siguiente mensaje."
        )},
        {"role": "user", "content": mensaje_usuario}
    ]


    try:
        response = openai_client.chat.completions.create(
            model=GPT_MODEL_AVANZADO,
            messages=prompt,
            temperature=TEMPERATURA_INTENCIONES,
            max_tokens=3
        )
        respuesta = response.choices[0].message.content.strip().lower()
        return "sí" in respuesta

    except Exception as e:
        print(f"[ERROR GPT - intención 'creador'] No se pudo procesar la intención: {e}")
        return False


def detectar_creador(mensaje, numero):
    """
    Función modular que detecta si el mensaje es sobre el creador del bot.
    Si lo es, genera la respuesta dinámica y la retorna para inyectarla.
    """
    if es_pregunta_sobre_creador(mensaje):
        print(f"[INTENCIÓN ACTIVADA] detectar_creador → {mensaje}")
        respuesta = obtener_respuesta_creador_dinamica(numero)
        return {
            "respuesta": respuesta,
            "inyectar_como": "assistant"
        }
    return None

