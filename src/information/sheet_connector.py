import os
import gspread
from google.oauth2.service_account import Credentials

# === CONFIGURACIÓN PRINCIPAL ===
CREDENTIALS_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'CredentialsGoogleSheets.json'))
SHEET_ID = "16MQ_9loHwG1JGV24oD4Qh8XL8hSUU08ZteTEHW12H1U"
WORKSHEET_NAME = "usuarios"

# === AUTENTICACIÓN ===
scopes = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=scopes)
client = gspread.authorize(creds)
sheet = client.open_by_key(SHEET_ID).worksheet(WORKSHEET_NAME)

# === LECTURA DE ENCABEZADOS ===
HEADERS = sheet.row_values(1)

def get_user_row(phone_number):
    """Devuelve el número de fila del usuario según su número (columna 'Number')."""
    if "Number" not in HEADERS:
        raise ValueError("La columna 'Number' no está presente en la hoja.")
    col_index = HEADERS.index("Number") + 1
    values = sheet.col_values(col_index)
    for idx, val in enumerate(values[1:], start=2):
        if val.strip() == phone_number.strip():
            return idx
    return None

def create_user_if_not_exists(phone_number):
    """Crea una nueva fila con valores iniciales si el número no está registrado aún."""
    if not get_user_row(phone_number):
        new_row = [""] * len(HEADERS)

        if "Number" in HEADERS:
            new_row[HEADERS.index("Number")] = phone_number
        if "User Name" in HEADERS:
            new_row[HEADERS.index("User Name")] = ""
        if "Localidad" in HEADERS:
            new_row[HEADERS.index("Localidad")] = ""

        sheet.append_row(new_row, value_input_option="USER_ENTERED")
        print(f"✅ Número {phone_number} registrado correctamente.")
    else:
        print(f"ℹ El número {phone_number} ya está registrado.")

def update_user_field(phone_number, field_name, value):
    """Actualiza un campo específico de un usuario (User Name o Localidad)."""
    row = get_user_row(phone_number)
    if row:
        if field_name in HEADERS:
            col = HEADERS.index(field_name) + 1
            sheet.update_cell(row, col, value)
            print(f"Campo '{field_name}' actualizado para {phone_number} con: {value}")
        else:
            print(f"La columna '{field_name}' no existe en la hoja.")
    else:
        print(f"⚠ Número no encontrado: {phone_number}")

def get_user_field(phone_number, field_name):
    """Obtiene el valor de un campo específico (User Name o Localidad)."""
    row = get_user_row(phone_number)
    if row and field_name in HEADERS:
        col = HEADERS.index(field_name) + 1
        return sheet.cell(row, col).value
    return None

def delete_user(phone_number):
    """Elimina completamente la fila de un usuario."""
    row = get_user_row(phone_number)
    if row:
        sheet.delete_rows(row)
        print(f"🗑 Fila eliminada para el número {phone_number}")



        # === LECTURA MASIVA PARA EL MONITOR DE ALERTAS ===
def get_all_users():
    """
    Devuelve todas las filas de la hoja como una lista de diccionarios con las claves:
    - 'Number'
    - 'Localidad'
    - 'User Name'
    - 'Estado'

    Requiere que existan los encabezados en la fila 1. No modifica nada de la hoja.
    """
    # Leemos encabezados y filas en el momento (evita depender de HEADERS si cambió la hoja)
    headers = sheet.row_values(1)
    if not headers:
        raise ValueError("No se encontraron encabezados en la fila 1 de la hoja 'usuarios'.")

    # Validaciones suaves para columnas mínimas
    columnas_requeridas = {"Number", "Localidad"}
    faltantes = columnas_requeridas.difference(set(headers))
    if faltantes:
        raise ValueError(f"Faltan columnas requeridas en la hoja: {', '.join(sorted(faltantes))}")

    # Todas las filas (omitimos encabezado)
    rows = sheet.get_all_values()[1:]
    result = []

    # Indices útiles (más eficiente que buscar por nombre en cada iteración)
    idx_number = headers.index("Number") if "Number" in headers else None
    idx_localidad = headers.index("Localidad") if "Localidad" in headers else None
    idx_username = headers.index("User Name") if "User Name" in headers else None
    idx_estado = headers.index("Estado") if "Estado" in headers else None

    for r in rows:
        # Aseguramos longitud (si hay filas cortas, las extendemos a len(headers))
        if len(r) < len(headers):
            r = r + [""] * (len(headers) - len(r))

        # Construimos el dict final con claves esperadas
        item = {
            "Number": r[idx_number].strip() if idx_number is not None else "",
            "Localidad": r[idx_localidad].strip() if idx_localidad is not None else "",
            "User Name": r[idx_username].strip() if idx_username is not None else "",
            "Estado": r[idx_estado].strip() if idx_estado is not None else "",
        }

        # Filtramos filas completamente vacías
        if any(item.values()):
            result.append(item)

    return result



'''
import os
import gspread
from google.oauth2.service_account import Credentials

# === CONFIGURACIÓN PRINCIPAL ===
CREDENTIALS_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'CredentialsGoogleSheets.json'))
SHEET_ID = "16MQ_9loHwG1JGV24oD4Qh8XL8hSUU08ZteTEHW12H1U"
WORKSHEET_NAME = "usuarios"

# === AUTENTICACIÓN ===
scopes = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=scopes)
client = gspread.authorize(creds)
sheet = client.open_by_key(SHEET_ID).worksheet(WORKSHEET_NAME)

# === LECTURA DE ENCABEZADOS ===
HEADERS = sheet.row_values(1)

def get_user_row(phone_number):
    """Devuelve el número de fila del usuario según su número (columna 'Number')."""
    if "Number" not in HEADERS:
        raise ValueError("La columna 'Number' no está presente en la hoja.")
    col_index = HEADERS.index("Number") + 1
    values = sheet.col_values(col_index)
    for idx, val in enumerate(values[1:], start=2):
        if val.strip() == phone_number.strip():
            return idx
    return None

def create_user_if_not_exists(phone_number):
    """Crea una nueva fila con valores iniciales si el número no está registrado aún."""
    if not get_user_row(phone_number):
        new_row = [""] * len(HEADERS)

        if "Number" in HEADERS:
            new_row[HEADERS.index("Number")] = phone_number
        if "User Name" in HEADERS:
            new_row[HEADERS.index("User Name")] = ""
        if "Localidad" in HEADERS:
            new_row[HEADERS.index("Localidad")] = ""

        sheet.append_row(new_row, value_input_option="USER_ENTERED")
        print(f"✅ Número {phone_number} registrado correctamente.")
    else:
        print(f"ℹ El número {phone_number} ya está registrado.")

def update_user_field(phone_number, field_name, value):
    """Actualiza un campo específico de un usuario (User Name o Localidad)."""
    row = get_user_row(phone_number)
    if row:
        if field_name in HEADERS:
            col = HEADERS.index(field_name) + 1
            sheet.update_cell(row, col, value)
            print(f"Campo '{field_name}' actualizado para {phone_number} con: {value}")
        else:
            print(f"La columna '{field_name}' no existe en la hoja.")
    else:
        print(f"⚠ Número no encontrado: {phone_number}")

def get_user_field(phone_number, field_name):
    """Obtiene el valor de un campo específico (User Name o Localidad)."""
    row = get_user_row(phone_number)
    if row and field_name in HEADERS:
        col = HEADERS.index(field_name) + 1
        return sheet.cell(row, col).value
    return None

def delete_user(phone_number):
    """Elimina completamente la fila de un usuario."""
    row = get_user_row(phone_number)
    if row:
        sheet.delete_rows(row)
        print(f"🗑 Fila eliminada para el número {phone_number}")

'''