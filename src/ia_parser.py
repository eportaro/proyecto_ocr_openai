# ia_parser.py
import json
import re
from openai import OpenAI

client = OpenAI()

def normalizar_prefijo_monto(texto):
    """
    Detecta montos mal reconocidos por OCR y los normaliza para que comiencen con 'S/'.
    Casos típicos como:
      - '5116'  → 'S/ 16'
      - '516'   → 'S/ 6'
      - 'S16'   → 'S/ 6'
      - 's120'  → 'S/ 20'
      - 'S 50'  → 'S/ 50'
      - 'ab75'  → 'S/ 75'
    """
    texto = texto.strip()

    # Si ya comienza con S/ correcto
    if re.match(r'^[Ss]/\s*\d+', texto):
        return re.sub(r'^[Ss]/', 'S/', texto)

    # Caso típico OCR: "51" al inicio → S/
    if re.match(r'^51\d+', texto):
        monto = texto[2:].strip()
        return f"S/ {monto}"

    # "S1" o "s1" → S/
    if re.match(r'^[Ss]1\d+', texto):
        monto = texto[2:].strip()
        return f"S/ {monto}"

    # "S " o "s " → S/
    if re.match(r'^[Ss]\s+\d+', texto):
        monto = texto[2:].strip()
        return f"S/ {monto}"

    # Dos letras iniciales → S/
    if re.match(r'^[A-Za-z]{2}\d+', texto):
        monto = texto[2:].strip()
        return f"S/ {monto}"

    # Si empieza con cualquier cosa no reconocida, fuerza prefijo S/
    return f"S/ {texto}"


def parse_transaction_text(ocr_text):
    """
    Usa GPT para interpretar el texto OCR y devolver los campos estructurados.
    """

    # Corregir prefijo del monto antes de enviarlo a GPT
    ocr_text_limpio = normalizar_prefijo_monto(ocr_text)

    prompt = f"""
    Eres un asistente especializado en interpretar comprobantes de transferencias o pagos
    a partir de texto OCR. Debes devolver SIEMPRE un JSON válido con los campos:

    - enviado_a: Nombre del destinatario tal como aparece en el comprobante.
    - destino: Medio o app usada para enviar el dinero (por ejemplo: "Yape", "Plin", "Interbank", "BBVA", "BCP").
      Nunca debe ser "Comisión", "Operación" u otro texto no válido. Si no aparece claro, deduce según el contexto; si no lo encuentras, escribe: "no_encontrado".
    - fecha_hora: Fecha y hora exacta de la operación tal como figura en el comprobante, sin modificar el formato.
    - monto: Solo el valor numérico enviado, con dos decimales, sin el símbolo de moneda (ejemplo: "5.00").
    - codigo_operacion: Código o número único de la operación.
      El texto OCR siempre debe comenzar con "S/" para indicar soles peruanos.

    REGLAS ESPECIALES PARA EL MONTO:
    1. Cualquier valor que empiece con 'S/', 's/', '51', 'S1', 's1', 'S ', 's ' debe interpretarse como si fuera 'S/'.
    2. Ejemplos:
       - '5116'  → monto 16.00
       - '515'   → monto 5.00
       - '5160'  → monto 60.00
       - 'S16'   → monto 6.00
       - 's120'  → monto 20.00
       - 'S 50'  → monto 50.00
       - 's 75'  → monto 75.00
       - 'S1 300' → monto 300.00
       - 'ab80'  → monto 80.00
    3. Nunca interpretes '51', 'S1', 's1', 'S ', 's ' como parte del número.
       Son solo el símbolo 'S/' mal leído por OCR.
    4. El monto debe tener siempre dos decimales (ejemplo: "6.00").
    5. Si el OCR solo devuelve el símbolo sin número (por ejemplo, 'S/' o '51'), deja el monto como "" (vacío).


    Ejemplo de salida válida:
    {{
        "enviado_a": "Juan Perez",
        "destino": "Yape",
        "fecha_hora": "03 Ago 2025 11:55 AM",
        "monto": "6.00",
        "codigo_operacion": "54908390"
    }}

    Texto OCR procesado:
    {ocr_text_limpio}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        ai_content = response.choices[0].message.content.strip()

        print("\n[DEBUG IA Response]\n", ai_content, "\n")

        # Limpieza de posibles bloques de código en la respuesta
        ai_content_clean = ai_content.replace("```json", "").replace("```", "").strip()

        try:
            data = json.loads(ai_content_clean)
        except json.JSONDecodeError:
            print("[ERROR IA] Respuesta no es JSON válido después de limpiar")
            data = {
                "enviado_a": "",
                "destino": "",
                "fecha_hora": "",
                "monto": "",
                "codigo_operacion": ""
            }

        return data

    except Exception as e:
        print("[ERROR IA]", str(e))
        return {
            "enviado_a": "",
            "destino": "",
            "fecha_hora": "",
            "monto": "",
            "codigo_operacion": ""
        }


# Alias para compatibilidad con versiones anteriores
generar_json_campos = parse_transaction_text
