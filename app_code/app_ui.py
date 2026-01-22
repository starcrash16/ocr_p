import streamlit as st
import os
import shutil
from ocr_engine import LocalOCREngine

# Directorios internos del container
UPLOAD_DIR = "/app/data/entrada"
OUTPUT_DIR = "/app/data/salida"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

st.set_page_config(page_title="Institución OCR Lab", layout="wide")

st.title("📄 Sistema OCR Offline - Generador de Searchable PDFs")
st.markdown("""
Esta herramienta procesa documentos (PDFs o Imágenes), extrae el texto usando PaddleOCR v4 
y genera un nuevo PDF donde el texto es **seleccionable y copiable**.
""")

# Cargar motor OCR una sola vez (caché de recursos)
@st.cache_resource
def load_engine():
    return LocalOCREngine()

try:
    engine = load_engine()
    st.success("Motor OCR (Paddle v4) cargado y listo (Modo Offline).")
except Exception as e:
    st.error(f"Error cargando modelos: {e}")
    st.stop()

uploaded_file = st.file_uploader("Sube tu documento (PDF o Imagen)", type=['pdf', 'png', 'jpg', 'jpeg'])

if uploaded_file is not None:
    # Guardar archivo subido
    file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    st.info(f"Archivo cargado: {uploaded_file.name}")
    
    if st.button("Iniciar Procesamiento OCR"):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            status_text.text("Analizando documento y aplicando OCR...")
            progress_bar.progress(20)
            
            # Ejecutar Pipeline
            output_path = engine.run_pipeline(file_path, OUTPUT_DIR)
            
            progress_bar.progress(100)
            status_text.text("¡Procesamiento completado!")
            
            st.success("PDF Buscable generado exitosamente.")
            
            # Botón de descarga
            with open(output_path, "rb") as file:
                btn = st.download_button(
                    label="⬇️ Descargar PDF Buscable",
                    data=file,
                    file_name=os.path.basename(output_path),
                    mime="application/pdf"
                )
                
        except Exception as e:
            st.error(f"Error durante el procesamiento: {e}")