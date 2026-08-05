import streamlit as st
import pandas as pd
import gspread
#from oauth2client.service_account import ServiceAccountCredentials
from google.oauth2.service_account import Credentials


# --------------------------------
# ✅ CONFIG
# --------------------------------
st.set_page_config(layout="centered")
st.title("📦 Generador de códigos - Litoteca")

# --------------------------------
# ✅ GOOGLE SHEETS
# --------------------------------
@st.cache_data
def load_data():
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    
    creds_dict = st.secrets["gcp_service_account"]
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    client = gspread.authorize(creds)
    
    sheet = client.open("db_litoteca_unsa").worksheet("MUESTRAS")
    return pd.DataFrame(sheet.get_all_records())


# --------------------------------
# ✅ LOAD DATA
# --------------------------------
df = load_data()



# --------------------------------
# ✅ NORMALIZAR (por si acaso)
# --------------------------------
df["puerta"] = df["puerta"].astype(str).str.strip().str.upper()
df["estante"] = df["estante"].astype(str).str.strip().str.upper()
df["caja"] = df["caja"].astype(str).str.strip()

df["samplebox"] = (
    df["samplebox"]
    .astype(str)
    .str.replace(r"\s+", "", regex=True)  # elimina TODOS los espacios
    .str.upper()
)

# --------------------------------
# ✅ UI
# --------------------------------
st.subheader("Generar nuevo código")

col1, col2, col3 = st.columns(3)

with col1:
    puerta = st.selectbox("Puerta", sorted(df["puerta"].dropna().unique()))

with col2:
    estante = st.selectbox("Estante", sorted(df["estante"].dropna().unique()))

with col3:
    caja = st.selectbox("Caja", sorted(df["caja"].dropna().unique()))

samplecolor = st.text_input("Letra (samplecolor)").upper().strip()

# --------------------------------
# ✅ LÓGICA
# --------------------------------
if puerta and estante and caja:

    samplebox = f"{puerta}{estante}{caja}".replace(" ", "").upper()

    existentes = df[
        (df["puerta"] == puerta) &
        (df["estante"] == estante) &
        (df["caja"] == caja)
    ]

    # 🛠️ CAMBIO AQUÍ: Convertimos a numérico por seguridad y buscamos el máximo
    if not existentes.empty:
        # Pasamos a numérico (los errores se vuelven NaN) para evitar problemas si hay textos
        numeros_id = pd.to_numeric(existentes["numero_id"], errors='coerce')
        max_id = numeros_id.max()
        
        # Si por alguna razón el máximo es NaN (celdas vacías), empezamos en 1
        siguiente = int(max_id) + 1 if pd.notna(max_id) else 1
    else:
        siguiente = 1

    # --------------------------------
    # ✅ OUTPUT
    # --------------------------------
    st.markdown("---")

    st.write(f"📦 Ubicación: {samplebox}")
    st.write(f"🔢 Cantidad actual de registros: {len(existentes)}")
    st.info(f"➡ Próximo número disponible: {siguiente}")

    # ✅ SOLO generar código si hay letra
    if samplecolor:
        # Según tu ejemplo si el color es "H", el id es 5 y el box es "IIH2", 
        # querés algo como "5IIH2" o "H-5IIH2". 
        # Ajusté la línea de abajo para que use el formato que necesites:
        codigo = f"{siguiente}{samplebox}" # Si querés que sea exactamente 5IIH2
        # Si querés incluir la letra/color adelante, descomentá la de abajo:
        codigo = f"{samplecolor}-{siguiente}{samplebox}" 
        
        st.success(f"✅ Código completo: {codigo}")
    else:
        st.warning("⚠️ Ingresá la letra (samplecolor) para generar el código completo")
