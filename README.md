# Terra Smart (WhatsApp + OpenAI + Open Meteo Weather)

Backend en Flask que recibe mensajes de WhatsApp via webhooks, responde con OpenAI y registra el historial en Firestore o en JSON local. Incluye un monitor de riesgos de inundacion que consulta Open‑Meteo y envia alertas por WhatsApp segun la localidad registrada en Google Sheets.

## Proposito del proyecto
Proveer un sistema automatizado de *alerta temprana y prevención de inundaciones* a través de WhatsApp, permitiendo informar a los usuarios sobre riesgos meteorológicos en zonas específicas, emitir notificaciones oportunas y orientar sobre acciones preventivas.  
El sistema mantiene un historial consistente de interacción y está diseñado para apoyar la protección de personas, comunidades e infraestructura ante eventos climáticos adversos.

## Funcionalidades principales
- Webhook de WhatsApp (verificacion, recepcion y envio de mensajes).
- Respuestas conversacionales con OpenAI y routing de intenciones.
- Registro de historial en Firestore (o JSON local cuando se desactiva).
- Registro y consulta de usuarios en Google Sheets.
- Flujo FSM para recolectar datos basicos de usuario (nombre y localidad).
- Monitor de riesgos de inundacion con Open‑Meteo y alertas por WhatsApp.

## Estructura del proyecto (real del repo)
```text
/ (raiz)
├─ src/
│  ├─ server.py                # App Flask y endpoints base
│  ├─ route.py                 # Blueprint del webhook de WhatsApp
│  ├─ system.py                # Orquestador de respuestas
│  ├─ configuration.py         # Variables de entorno y cliente OpenAI
│  ├─ services/                # Mensajeria, router e intenciones
│  ├─ sheets/                  # Monitores y pruebas de Sheets
│  ├─ hazards/                 # Reglas, proveedor meteo y notificaciones
│  └─ information/             # Firestore y conector a Sheets
├─ app.yaml                    # App Engine (servicio principal)
├─ app-monitors.yaml           # App Engine (monitores)
├─ google-ads.yaml             # Config SDK Google Ads
├─ requirements-terra.txt      # Dependencias Python
├─ Dockerfile                  # Contenedor (revisar requirements.txt)
└─ monitors.sh                 # Script de monitores (referencia)
```

## Configuracion (variables y credenciales)
### Variables de entorno (.env)
La aplicacion espera estas variables:
- `VERIFY_TOKEN`
- `ACCESS_TOKEN`
- `PHONE_NUMBER_ID`
- `OPENAI_API_KEY`

### Credenciales
El codigo actual busca estos archivos (rutas relativas al repo):
- `CredentialsGoogleFirestore.json` (Firestore) en `src/information/firestore.py`
- `CredentialsGoogleSheets.json` (Google Sheets) en `src/information/sheet_connector.py`
- `oper meteo.yaml` para el SDK de Google Ads (si se usa)

Nota: en la raiz existen archivos `GoogleFirestore.json` y `GoogleSheets.json`; si vas a usar las rutas actuales del codigo, alinea los nombres o ajusta las rutas.

## Dependencias
Instalacion recomendada:
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements-terra.txt
```

Nota: el `Dockerfile` usa `requirements.txt`, pero en este repo el archivo disponible es `requirements-terra.txt`. Ajusta si vas a construir la imagen.

## Ejecucion local
```bash
python src/server.py
```

Monitor de riesgos (opcional):
```bash
python src/sheets/monitor_hazards.py
```

## Despliegue
### App Engine
```bash
gcloud app deploy app.yaml
gcloud app deploy app-monitors.yaml
```

### Docker
El `Dockerfile` sirve como base para contenerizar, pero requiere alinear el archivo de dependencias (`requirements.txt` vs `requirements-terra.txt`) antes de construir.

## Notas tecnicas relevantes
- `src/system.py` activa el flujo FSM cuando el usuario escribe `Hola` y permite salir con `SALIR`.
- `src/services/response_service.py` genera respuestas con el modelo avanzado definido en `configuration.py`.
- El monitor de riesgos usa `src/hazards/locality_map_la_paz.csv` para resolver coordenadas.

## Estado actual del repo
El archivo `app-monitors.yaml` referencia scripts bajo `src/sheets/monitor_hazards.py`.

## Licencia
Este proyecto es propietario (All rights reserved). Se permite usar la lógica y técnicas con atribución explícita al autor, pero está prohibido presentar este proyecto con otro nombre sin autorización expresa.

> ⚠️ **Nota importante**  
> Este repositorio presenta una versión **parcialmente maquillada del proyecto**.  
> Actualmente, Terra Smart participa en una **competencia**, por lo que se han realizado ajustes deliberados en la estructura y referencias del código con el fin de **proteger la autoría y evitar la copia directa**.  
>  
> El funcionamiento real del sistema y sus componentes completos existen en un entorno privado y pueden ser demostrados o explicados bajo solicitud y autorización expresa.
