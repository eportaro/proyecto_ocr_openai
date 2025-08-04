import os
from ocr_processor import procesar_imagen  # Importa tu función

# Ruta de la carpeta donde tienes tus imágenes
carpeta_imagenes = os.path.join("data", "input_images")

# Recorre todas las imágenes y aplica OCR
for archivo in os.listdir(carpeta_imagenes):
    if archivo.lower().endswith((".png", ".jpg", ".jpeg")):
        ruta = os.path.join(carpeta_imagenes, archivo)
        print(f"\n--- {archivo} ---")
        texto = procesar_imagen(ruta)
        print(texto)
        print("-" * 60)
