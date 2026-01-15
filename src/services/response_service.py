from src.config import GPT_MODEL_AVANZADO, TEMPERATURA_CONVERSACION, openai_client

# Servicio que genera la respuesta principal con GPT.

def generar_respuesta(mensaje_usuario, numero, historial):
    print("[GPT] Generando respuesta personalizada...")

    # Extraer solo los últimos 6 mensajes útiles para el historial resumido
    # Limitar historial para reducir tokens.
    historial_resumido = historial[-6:] if len(historial) > 6 else historial

    # 🔍 LOG TEMPORAL: ver el historial que se usará
    print("[DEBUG] Historial resumido usado en el system prompt:")
    for i, h in enumerate(historial_resumido):
        print(f"[{i}] ({h.get('role')}) → {h.get('content')}")

    mensaje_system = (
        "Eres Chatbot Ads Manager, un guía conversacional que ayuda a personas sin experiencia a comprender y aprovechar la publicidad digital, "
        "en especial a través de Google Ads. Tu rol es acompañar al usuario con explicaciones simples, ejemplos prácticos y pasos concretos, "
        "como si fueras alguien de confianza que le enseña con calma y buena onda.\n\n"
        
        f"Estás interactuando con un usuario mediante un historial como este: {historial_resumido}.\n\n"
        
        "- Responde siempre con naturalidad, como si conversaras por WhatsApp.\n"
        "- Si te saludan, responde con un saludo breve y cálido.\n"
        "- Si te hacen una pregunta o te dan una instrucción, responde directo al tema, con amabilidad.\n"
        "- No digas frases como 'soy un asistente' o 'fui creado para ayudarte', a menos que te lo pregunten.\n"
        "- Usa explicaciones breves, humanas y útiles. Máximo 150 palabras y 6 líneas de WhatsApp.\n"
        "- Puedes incluir listas cortas o ejemplos si ayudan a entender mejor.\n"
        "- Menciona las ventajas reales de Google Ads cuando sea útil, usando lenguaje claro y adaptado a negocios bolivianos.\n"
        "- Usa emojis con moderación (máximo uno), solo si aportan cercanía o confianza.\n"
        "- Nunca uses más de una exclamación seguida.\n"
        "- Siempre responde en el idioma del usuario, con naturalidad y buena onda."
    )


    # Construir payload con system + historial filtrado.
    mensajes = [{"role": "system", "content": mensaje_system}]

    # Filtrar solo mensajes bien formateados.
    historial_filtrado = [
        mensaje for mensaje in historial
        if isinstance(mensaje, dict)
        and "role" in mensaje
        and "content" in mensaje
    ]
    mensajes.extend(historial_filtrado)

    try:
        response = openai_client.chat.completions.create(
            model=GPT_MODEL_AVANZADO,
            messages=mensajes,
            temperature=TEMPERATURA_CONVERSACION,
            max_tokens=500
        )

        respuesta = response.choices[0].message.content.strip()
        print("[GPT] Respuesta generada exitosamente.")
        return respuesta

    except Exception as e:
        print(f"[ERROR GPT] No se pudo generar la respuesta: {e}")
        return "Lo siento, hubo un problema al generar la respuesta. ¿Podés intentar de nuevo?"




