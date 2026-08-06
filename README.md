# 📄 LCID OCR Lab - Offline OCR System & Searchable PDF Generator

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PaddleOCR](https://img.shields.io/badge/Engine-PaddleOCR%20v4-red?style=flat-square)](https://github.com/PaddlePaddle/PaddleOCR)
[![Docker](https://img.shields.io/badge/Docker-CUDA%2011.8-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)

**LCID OCR Lab** is a **100% offline**, enterprise-grade, GPU-accelerated solution designed to process scanned PDF documents and images, extract text using deep learning (PaddleOCR), and generate a new **searchable, selectable, and copyable PDF** document while preserving the exact visual quality of the original file.

---

## 🚀 Key Features

- 🔒 **100% Offline & Secure**: Operates fully within a local Docker container with no external API calls or cloud service dependencies.
- ⚡ **GPU Accelerated (CUDA)**: Optimized for NVIDIA GPUs (e.g., RTX 6000 Ada, RTX 30/40/A-series) with CUDA 11.8 and cuDNN 8.9 support.
- 📑 **Multi-Format Support**: Processes multi-page PDF documents as well as image formats (`.png`, `.jpg`, `.jpeg`).
- 🔍 **Invisible Text Layer (Searchable PDF)**: Overlays extracted text with full transparency (`alpha=0`) directly onto the exact pixel coordinates of the original image, enabling seamless text selection, copying, and searching without altering the visual appearance.
- 🌐 **Intuitive Web UI**: Includes an interactive web portal built with **Streamlit** for interactive file uploads, real-time progress tracking, and easy downloads.
- 📓 **Automated Batch Processing**: Integrated **Jupyter Lab** environment for mass batch processing across entire document folders.
- 🛠️ **Smart Resource Management**: Features built-in CUDA warm-up mechanisms and configurable VRAM memory limits to prevent memory spikes or system freezes.

---

## 📐 System Architecture

```mermaid
graph TD
    A[Input Document<br>PDF / PNG / JPG] --> B[Streamlit Web UI / Jupyter Lab]
    B --> C[ocr_engine.LocalOCREngine]
    C --> D{File Type?}
    D -- PDF --> E[pdf2image multi-threaded<br>Rasterization @ 200 DPI]
    D -- Image --> F[Direct PIL Image Load]
    E --> G[PaddleOCR v4 GPU Inference]
    F --> G
    G --> H[Detection, Classification & Recognition<br>PP-OCRv3]
    H --> I[ReportLab Canvas Vectorizing]
    I --> J[Invisible Text Overlay alpha=0]
    J --> K[Final Searchable PDF in /data/salida]
```

---

## 🛠️ System Requirements

### Hardware Requirements
- **GPU**: NVIDIA GPU with Pascal architecture or newer (Recommended: 8GB+ VRAM; optimized for high-capacity workstation GPUs such as NVIDIA RTX 6000 Ada).
- **RAM**: 16 GB minimum (32 GB recommended).
- **Storage**: 15 GB available disk space (includes CUDA-enabled base Docker image and localized pre-trained models).

### Software Requirements
- Linux OS (Ubuntu 20.04 / 22.04 LTS recommended)
- [Docker Engine](https://docs.docker.com/engine/install/) v20.10+
- [Docker Compose](https://docs.docker.com/compose/) v2.0+
- [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) (for container GPU access)

---

## 📂 Project Structure

```text
ocr_p/
├── app_code/
│   ├── app_ui.py               # Streamlit web application interface
│   ├── ocr_engine.py           # Core OCR engine & searchable PDF generator logic
│   └── automation_pipeline.ipynb # Notebook for automated batch processing
├── data/
│   ├── entrada/                # Input folder for documents to be processed
│   └── salida/                 # Output folder storing generated searchable PDFs
├── modelos_cor/                # Offline pre-trained OCR models (det, rec, cls)
│   ├── cls/                    # Text orientation classification model
│   ├── det/                    # Text region detection model
│   └── rec/                    # Character recognition model (Multilingual/Spanish)
├── Dockerfile                  # Container build specification based on PaddlePaddle GPU
├── docker-compose.yaml         # Service orchestration, GPU limits, and port mappings
└── README.md                   # Project documentation
```

---

## ⚡ Installation & Deployment

### 1. Clone the Repository
```bash
git clone git@github.com:starcrash16/ocr_p.git
cd ocr_p
```

### 2. Verify NVIDIA Container Toolkit
Ensure Docker has access to your NVIDIA GPU:
```bash
nvidia-smi
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

### 3. Launch with Docker Compose
Build the image and start the container in detached mode:
```bash
docker compose up -d --build
```

The startup script will automatically launch:
- **Streamlit Web UI** on port `8889`
- **Jupyter Lab** on port `9999`

---

## 🖥️ Usage Guide

### Option A: Web Interface (Streamlit)
1. Open your web browser and navigate to:
   ```text
   http://localhost:8889
   ```
2. Drag and drop or upload your document (`.pdf`, `.png`, `.jpg`, `.jpeg`).
3. Click **"Start OCR Processing"**.
4. Once completed, click the **"⬇️ Download Searchable PDF"** button.

### Option B: Batch Processing (Jupyter Lab)
1. Access Jupyter Lab in your browser:
   ```text
   http://localhost:9999
   ```
2. Open the notebook `app_code/automation_pipeline.ipynb`.
3. Place all target documents into the `./data/entrada` directory.
4. Run the notebook cells to process files in batch. Results will be saved to `./data/salida`.

---

## ⚙️ Configuration & Optimization

### Memory & GPU Resource Tuning (`docker-compose.yaml`)
The `docker-compose.yaml` file includes guardrails to prevent VRAM allocation crashes and CPU contention in multi-user server environments:

```yaml
environment:
  # Limits initial GPU VRAM consumption to 50% of the assigned device
  - FLAGS_fraction_of_gpu_memory_to_use=0.5
  - NVIDIA_VISIBLE_DEVICES=all
  - NVIDIA_DRIVER_CAPABILITIES=compute,utility
  - CUDA_DEVICE_MAX_CONNECTIONS=1

  # CPU thread management for rasterization and OpenCV
  - OMP_NUM_THREADS=4
  - MKL_NUM_THREADS=4
```

### OCR Engine Parameters (`app_code/ocr_engine.py`)
Detection parameters can be customized by modifying `ocr_engine.py`:
- `text_det_limit_side_len`: Maximum image side length for detection (default: `2500`).
- `text_det_thresh`: Confidence threshold for text detection (default: `0.3`).
- `text_det_box_thresh`: Bounding box filtering threshold (default: `0.5`).
- `text_det_unclip_ratio`: Box expansion ratio to capture text boundaries (default: `1.6`).

---

## 🧪 Tech Stack

- **Base Image**: `paddlepaddle/paddle:3.0.0-gpu-cuda11.8-cudnn8.9-trt8.6`
- **OCR Framework**: `PaddleOCR` 2.7.0.3 / `PaddleX` 2.1.0
- **PDF & Image Processing**: `pdf2image`, `Pillow`, `OpenCV`
- **Vector PDF Generation**: `ReportLab`
- **Web Frontend**: `Streamlit`
- **Notebook Environment**: `JupyterLab`

---

## 📄 License & Credits

Developed for institutional offline OCR and high-volume document digitizing pipelines.  
Deep learning models provided by the open-source [PaddlePaddle / PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) ecosystem.
