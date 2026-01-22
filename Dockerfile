FROM paddlepaddle/paddle:3.0.0-gpu-cuda11.8-cudnn8.9-trt8.6

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /app

# Dependencias del sistema
RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-opencv \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Python deps
RUN pip install --upgrade pip && \
    pip install paddleocr==2.7.0.3 \
               paddlex==2.1.0 \
               numpy \
               opencv-python-headless

# Copiar código y modelos
COPY app_code /app
COPY modelos_ocr /modelos_ocr

ENV PYTHONUNBUFFERED=1