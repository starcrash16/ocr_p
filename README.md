# 📄 LCID OCR Lab - Sistema OCR Offline & Generador de PDFs Buscables

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PaddleOCR](https://img.shields.io/badge/Engine-PaddleOCR%20v4-red?style=flat-square)](https://github.com/PaddlePaddle/PaddleOCR)
[![Docker](https://img.shields.io/badge/Docker-CUDA%2011.8-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)

**LCID OCR Lab** es una solución enterprise **100% offline** y acelerada por GPU diseñada para procesar imágenes y documentos PDF escaneados, extraer su texto mediante deep learning (PaddleOCR) y generar un nuevo documento PDF **buscable, seleccionable y copiable**, preservando la calidad del documento original.

---

## 🚀 Características Principales

- 🔒 **100% Offline & Seguro**: Opera completamente de forma local dentro de un contenedor Docker. No requiere conexión a APIs externas ni servicios en la nube.
- ⚡ **Aceleración por GPU (CUDA)**: Optimizado para tarjetas NVIDIA (e.g. RTX 6000 Ada, Series RTX 30/40/A-series) con soporte para CUDA 11.8 y cuDNN 8.9.
- 📑 **Soporte Multi-Formato**: Procesa documentos PDF de múltiples páginas así como imágenes (`.png`, `.jpg`, `.jpeg`).
- 🔍 **Capa de Texto Invisible (Searchable PDF)**: Genera PDFs donde el texto reconocido por el motor OCR se superpone con transparencia total (`alpha=0`) exactamente sobre las coordenadas originales, permitiendo selección, copia y búsqueda de texto sin alterar la apariencia visual.
- 🌐 **Interfaz Web Intuitiva**: Incluye un portal web interactivo construido en **Streamlit** para carga interactiva, monitoreo en tiempo real y descarga de resultados.
- 📓 **Pipeline de Automatización en Lote**: Entorno integrado con **Jupyter Lab** para ejecución masiva en lotes (*batch processing*) de carpetas enteras de documentos.
- 🛠️ **Gestión Inteligente de Recursos**: Mecanismos integrados de *Warmup* de núcleos CUDA y límites configurables de VRAM para evitar picos de memoria o congelamiento.

---

## 📐 Arquitectura del Sistema

```mermaid
graph TD
    A[Documento de Entrada<br>PDF / PNG / JPG] --> B[Streamlit Web UI / Jupyter Lab]
    B --> C[ocr_engine.LocalOCREngine]
    C --> D{¿Tipo de Archivo?}
    D -- PDF --> E[pdf2image multi-threaded<br>Rasterización a 200 DPI]
    D -- Imagen --> F[Carga directa PIL Image]
    E --> G[PaddleOCR v4 GPU Inference]
    F --> G
    G --> H[Detección, Clasificación y Reconocimiento<br>PP-OCRv3]
    H --> I[ReportLab Canvas Vectorizing]
    I --> J[Superposición de texto invisible alpha=0]
    J --> K[PDF Buscable Final en /data/salida]
```

---

## 🛠️ Requisitos del Sistema

### Requisitos de Hardware
- **GPU**: NVIDIA GPU con arquitectura Pascal o superior (Recomendado: 8GB+ VRAM; optimizado para servidores con tarjetas de alta capacidad como NVIDIA RTX 6000 Ada).
- **RAM**: 16 GB mínimo (32 GB recomendado).
- **Almacenamiento**: 15 GB de espacio disponible (incluyendo la imagen base de Docker con soporte CUDA y modelos localizados).

### Requisitos de Software
- Linux OS (Ubuntu 20.04 / 22.04 LTS recomendado)
- [Docker Engine](https://docs.docker.com/engine/install/) v20.10+
- [Docker Compose](https://docs.docker.com/compose/) v2.0+
- [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) (para acceso a GPU desde contenedores)

---

## 📂 Estructura del Proyecto

```text
ocr_p/
├── app_code/
│   ├── app_ui.py               # Aplicación web Streamlit
│   ├── ocr_engine.py           # Motor principal OCR y generador de PDF buscable
│   └── automation_pipeline.ipynb # Notebook para procesamiento masivo por lotes
├── data/
│   ├── entrada/                # Directorio de entrada para documentos a procesar
│   └── salida/                 # Directorio de almacenamiento de PDFs procesados
├── modelos_cor/                # Modelos OCR pre-entrenados offline (det, rec, cls)
│   ├── cls/                    # Modelo de clasificación de orientación de texto
│   ├── det/                    # Modelo de detección de áreas de texto
│   └── rec/                    # Modelo de reconocimiento de caracteres (Español/Multilingüe)
├── Dockerfile                  # Especificación de la imagen Docker basada en PaddlePaddle GPU
├── docker-compose.yaml         # Orquestación de servicios, GPU, memoria y puertos
└── README.md                   # Documentación técnica del proyecto
```

---

## ⚡ Instalación y Despliegue

### 1. Clonar el repositorio
```bash
git clone https://github.com/Starcrash16/ocr_p.git
cd ocr_p
```

### 2. Verificar NVIDIA Container Toolkit
Asegúrate de que Docker tenga acceso a la tarjeta GPU:
```bash
nvidia-smi
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

### 3. Levantar el entorno con Docker Compose
Construye la imagen e inicia el contenedor en segundo plano:
```bash
docker compose up -d --build
```

El proceso de arranque inicializará automáticamente:
- **Streamlit Web UI** en el puerto `8889`
- **Jupyter Lab** en el puerto `9999`

---

## 🖥️ Guía de Uso

### Opción A: Interfaz Web (Streamlit)
1. Abre tu navegador web e ingresa a:
   ```text
   http://localhost:8889
   ```
2. Arrastra o selecciona tu documento (`.pdf`, `.png`, `.jpg`, `.jpeg`).
3. Haz clic en **"Iniciar Procesamiento OCR"**.
4. Una vez completado, presiona el botón **"⬇️ Descargar PDF Buscable"**.

### Opción B: Procesamiento Masivo en Lote (Jupyter Lab)
1. Accede a Jupyter Lab en tu navegador:
   ```text
   http://localhost:9999
   ```
2. Abre el notebook `app_code/automation_pipeline.ipynb`.
3. Coloca todos los documentos a procesar en la carpeta `./data/entrada`.
4. Ejecuta las celdas del notebook para procesar en lote. Los resultados se guardarán en `./data/salida`.

---

## ⚙️ Configuración y Optimización

### Ajuste de Memoria y Recursos GPU (`docker-compose.yaml`)
El archivo `docker-compose.yaml` incluye reglas de protección para evitar la saturación de VRAM y CPU en entornos multi-usuario o servidores de alta potencia:

```yaml
environment:
  # Limita el consumo inicial de VRAM al 50% de la GPU asignada
  - FLAGS_fraction_of_gpu_memory_to_use=0.5
  - NVIDIA_VISIBLE_DEVICES=all
  - NVIDIA_DRIVER_CAPABILITIES=compute,utility
  - CUDA_DEVICE_MAX_CONNECTIONS=1

  # Control de hilos CPU para rasterización y OpenCV
  - OMP_NUM_THREADS=4
  - MKL_NUM_THREADS=4
```

### Motor OCR (`app_code/ocr_engine.py`)
Puedes personalizar los parámetros de detección del motor modificando `ocr_engine.py`:
- `text_det_limit_side_len`: Ajusta la resolución máxima de detección (por defecto `2500`).
- `text_det_thresh`: Umbral de confianza para detección de texto (por defecto `0.3`).
- `text_det_box_thresh`: Umbral para filtrado de cajas delimitadoras (por defecto `0.5`).
- `text_det_unclip_ratio`: Coeficiente de expansión de cajas para capturar bordes (por defecto `1.6`).

---

## 🧪 Tecnologías Utilizadas

- **Base Image**: `paddlepaddle/paddle:3.0.0-gpu-cuda11.8-cudnn8.9-trt8.6`
- **OCR Framework**: `PaddleOCR` 2.7.0.3 / `PaddleX` 2.1.0
- **Procesamiento de PDF e Imágenes**: `pdf2image`, `Pillow`, `OpenCV`
- **Generación de PDFs Vectoriales**: `ReportLab`
- **Web Frontend**: `Streamlit`
- **Entorno Notebook**: `JupyterLab`

---

## 📄 Licencia y Créditos

Desarrollado para proyectos de procesamiento masivo de documentos y OCR offline institucional.  
Modelos de deep learning provistos por el ecosistema abierto de [PaddlePaddle / PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR).
