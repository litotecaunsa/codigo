import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials

# --------------------------------
# ✅ CONFIG
# --------------------------------
st.set_page_config(layout="centered")
st.title("📦 Generador de códigos - Litoteca")

# --------------------------------
# ✅ GOOGLE SHEETS
# --------------------------------
@st.cache_data(ttl=600)
def load_data():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    
    creds_dict = st.secrets["gcp_service_account"]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    client = gspread.authorize(creds)
    
    sheet = client.open("db_litoteca_unsa").worksheet("MUESTRAS")
    return pd.DataFrame(sheet.get_all_records())


# --------------------------------
# ✅ LOAD DATA
# --------------------------------
df = load_data()

# Validar que existan las columnas necesarias para evitar KeyError si la tabla está vacía
required_cols = ["puerta", "estante", "caja", "samplebox", "numero_id"]
for col in required_cols:
    if col not in df.columns:
        df[col] = ""

# --------------------------------
# ✅ NORMALIZAR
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

# Filtrar listas de opciones únicas excluyendo celdas vacías
puertas_opt = sorted([x for x in df["puerta"].dropna().unique() if str(x).strip()])
estantes_opt = sorted([x for x in df["estante"].dropna().unique() if str(x).strip()])
cajas_opt = sorted([x for x in df["caja"].dropna().unique() if str(x).strip()])

with col1:
    puerta = st.selectbox("Puerta", puertas_opt) if puertas_opt else st.text_input("Puerta")

with col2:
    estante = st.selectbox("Estante", estantes_opt) if estantes_opt else st.text_input("Estante")

with col3:
    caja = st.selectbox("Caja", cajas_opt) if cajas_opt else st.text_input("Caja")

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

    # Convertimos a numérico por seguridad y buscamos el máximo
    if not existentes.empty:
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
        codigo = f"{samplecolor}-{siguiente}{samplebox}"
        st.success(f"✅ Código completo: {codigo}")
    else:
        st.warning("⚠️ Ingresá la letra (samplecolor) para generar el código completo")
