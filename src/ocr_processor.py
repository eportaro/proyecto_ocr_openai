import pytesseract
from PIL import Image
import os

# Configura la ruta a tesseract.exe si es necesario
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def procesar_imagen(ruta_imagen):
    """Procesa una imagen con OCR y devuelve el texto extraído."""
    try:
        img = Image.open(ruta_imagen)
        texto = pytesseract.image_to_string(img, lang="spa")  # Español
        return texto.strip()
    except Exception as e:
        print(f"[ERROR OCR] No se pudo procesar {ruta_imagen}: {e}")
        return None
