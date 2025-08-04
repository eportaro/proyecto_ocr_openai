import pandas as pd

def guardar_en_excel(datos, ruta_salida):
    """Guarda los resultados en un archivo Excel."""
    df = pd.DataFrame(datos)
    df.to_excel(ruta_salida, index=False)
    print(f"[OK] Archivo Excel generado en: {ruta_salida}")

