import os
import pandas as pd
from ocr_processor import procesar_imagen
from ia_parser import generar_json_campos
from excel_writer import guardar_en_excel

# Rutas
input_dir = os.path.join("data", "input_images")
output_dir = os.path.join("data", "output")
output_file_excel = os.path.join(output_dir, "resultado_ocr.xlsx")
output_file_csv = os.path.join(output_dir, "procesados.csv")

# Crear carpeta de salida si no existe
os.makedirs(output_dir, exist_ok=True)

# Cargar historial si existe
if os.path.exists(output_file_csv):
    df_historial = pd.read_csv(output_file_csv)
else:
    df_historial = pd.DataFrame(columns=["enviado_a", "destino", "fecha_hora", "monto", "codigo_operacion", "archivo"])

# Imágenes en carpeta
imagenes_actuales = set([
    f for f in os.listdir(input_dir) if f.lower().endswith((".png", ".jpg", ".jpeg"))
])

# Imágenes ya procesadas
imagenes_procesadas = set(df_historial["archivo"])

# Detectar solo las nuevas
nuevas_imagenes = imagenes_actuales - imagenes_procesadas

if not nuevas_imagenes:
    print("[INFO] No hay imágenes nuevas para procesar.")
else:
    print(f"[INFO] Procesando {len(nuevas_imagenes)} nuevas imágenes...")
    nuevas_filas = []

    for file_name in nuevas_imagenes:
        ruta_imagen = os.path.join(input_dir, file_name)
        print(f"[INFO] Procesando: {file_name}")

        # OCR
        texto = procesar_imagen(ruta_imagen)
        if not texto:
            continue

        # IA
        datos = generar_json_campos(texto)
        datos["archivo"] = file_name

        nuevas_filas.append(datos)

    # Agregar nuevas filas al historial
    if nuevas_filas:
        df_nuevas = pd.DataFrame(nuevas_filas)
        df_historial = pd.concat([df_historial, df_nuevas], ignore_index=True)

        # Guardar historial en CSV
        df_historial.to_csv(output_file_csv, index=False)

        # Guardar en Excel usando tu función existente
        guardar_en_excel(df_historial.to_dict(orient="records"), output_file_excel)

        print(f"[OK] {len(nuevas_filas)} nuevas filas agregadas y guardadas.")
    else:
        print("[INFO] No se extrajeron datos válidos.")


