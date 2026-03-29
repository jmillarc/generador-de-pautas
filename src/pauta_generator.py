"""Pauta Generator — llama a Gemini API para generar la pauta del podcast.

Este módulo conecta el prompt builder con la API de Google Gemini.
Recibe los temas del usuario, arma el prompt completo,
y retorna la pauta generada como texto Markdown.

Usamos Gemini porque tiene un tier gratuito generoso:
15 requests/min, 1 millón de tokens/día sin costo.
"""

from google import genai
from src.config import get_api_key, MODEL_NAME
from src.prompt_builder import build_system_prompt, build_user_prompt


def generate_pauta(topics: list[str]) -> str:
    """Genera una pauta de bullet points para el podcast.

    Recibe una lista de temas/ideas y retorna un string
    con la pauta en formato Markdown (bullet points).

    Internamente:
    1. Obtiene la API key desde config
    2. Arma el system prompt (contexto del podcast)
    3. Arma el user prompt (los temas del usuario)
    4. Llama a Gemini API
    5. Retorna el texto de la respuesta
    """

    # Creamos el cliente de Gemini con la API key del .env
    client = genai.Client(api_key=get_api_key())

    # Armamos los dos prompts
    system_prompt = build_system_prompt()
    user_prompt = build_user_prompt(topics)

    # Llamada a la API de Gemini
    # - model: qué modelo usar (definido en config.py)
    # - contents: el mensaje del usuario
    # - config: configuración con el system prompt y límite de tokens
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=user_prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt,
            max_output_tokens=4096,
        ),
    )

    return response.text
