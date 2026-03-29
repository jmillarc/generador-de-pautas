"""Configuration module — loads environment variables and defines constants."""

import os
from dotenv import load_dotenv

# Cargamos las variables del archivo .env al entorno
load_dotenv()

# Modelo de Gemini a usar (gratuito, buena calidad)
MODEL_NAME = "gemini-2.5-flash"

# Máximo de tokens que puede generar la respuesta
MAX_TOKENS = 4096


def get_api_key() -> str:
    """Obtiene la API key de Gemini desde las variables de entorno.

    Lanza un error claro si la key no está configurada,
    en vez de fallar misteriosamente después.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "")

    if not api_key:
        raise ValueError(
            "\n[ERROR] No se encontró GEMINI_API_KEY.\n"
            "Pasos para solucionarlo:\n"
            "  1. Abre el archivo .env en la raíz del proyecto\n"
            "  2. Pega tu API key: GEMINI_API_KEY=tu-key-aquí\n"
            "  3. Guarda y vuelve a ejecutar\n"
            "\n  Puedes obtener una gratis en: aistudio.google.com/apikey\n"
        )

    return api_key
