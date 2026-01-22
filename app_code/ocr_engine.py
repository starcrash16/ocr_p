import os
import cv2
import numpy as np
from paddleocr import PaddleOCR
from pdf2image import convert_from_path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
import logging

# Configurar logs para monitorear rendimiento
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

class LocalOCREngine:
    def __init__(self):
        base_model_path = "modelos_ocr"

        logging.info("Iniciando Motor OCR")


        self.ocr = PaddleOCR(
            use_angle_cls=True,
            lang='en',  # no se usa
            use_gpu=True,

            det_model_dir="/modelos_ocr/det/Multilingual_PP-OCRv3_det_infer",
            rec_model_dir="/modelos_ocr/rec/es_mobile_v2.0_rec_infer",
            cls_model_dir="/modelos_ocr/cls/ch_ppocr_mobile_v2.0_cls_infer",

            text_det_limit_side_len=2500,
            text_det_thresh=0.3,
            text_det_box_thresh=0.5,
            text_det_unclip_ratio=1.6,
        )

        # Warmup: Ejecutar una inferencia vacía para "calentar" los núcleos CUDA
        # Esto evita que el primer usuario sienta lentitud.
        # Preparando nucleos CUDA
        dummy_img = np.zeros((100, 100, 3), dtype=np.uint8)
        self.ocr.ocr(dummy_img, cls=True)

    def process_image_array(self, img_array):
        # PaddleOCR maneja internamente el paso a GPU
        result = self.ocr.ocr(img_array, cls=True)
        return result[0] if result and result[0] else []

    def create_searchable_pdf(self, image_list, output_path):
        c = canvas.Canvas(output_path)
        for pil_image in image_list:
            width, height = pil_image.size
            c.setPageSize((width, height))

            temp_path = f"/tmp/page_{id(pil_image)}.jpg"
            pil_image.save(temp_path, quality=95)
            c.drawImage(temp_path, 0, 0, width=width, height=height)

            img_array = np.array(pil_image)
            ocr_results = self.process_image_array(img_array)
            c.setFillColor(Color(0, 0, 0, alpha=0))

            for line in ocr_results:
                box, (text, score) = line
                x_base = box[0][0]
                y_top = box[0][1]
                y_base_pdf = height - y_top
                box_height = box[2][1] - box[0][1]

                # Renderizado de texto
                c.setFont("Helvetica", max(box_height * 0.75, 1))
                c.drawString(x_base, y_base_pdf - (box_height * 0.8), text)

            c.showPage()
            if os.path.exists(temp_path): os.remove(temp_path)
        c.save()
        return output_path

    def run_pipeline(self, input_path, output_folder):
        name, ext = os.path.splitext(os.path.basename(input_path))
        out_pdf = os.path.join(output_folder, f"{name}_searchable.pdf")

        # Carga de imágenes optimizada
        if ext.lower() == '.pdf':
            # thread_count=4 usa la CPU para rasterizar el PDF más rápido antes de pasarlo a la GPU
            images = convert_from_path(input_path, dpi=200, thread_count=4)
        else:
            images = [Image.open(input_path)]

        return self.create_searchable_pdf(images, out_pdf)