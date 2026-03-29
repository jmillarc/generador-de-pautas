"""Generador de Pautas — Versión Web (FastAPI).

Entry point para la versión con interfaz visual.
Levanta un servidor web en localhost:8000 donde el usuario
puede ingresar temas y ver la pauta generada en el navegador.

Uso:
    python3 main_web.py
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from pydantic import BaseModel

import os
from src.pauta_generator import generate_pauta
from src.pauta_formatter import save_to_file, save_to_pdf


# Creamos la app de FastAPI
# FastAPI es un framework web para Python que nos permite crear APIs
# de forma rápida y sencilla. Similar a Flask pero más moderno.
app = FastAPI(title="Generador de Pautas")

# Montamos la carpeta static/ para servir CSS y JS
# Esto le dice a FastAPI: "si alguien pide /static/css/style.css,
# buscalo en la carpeta static/css/style.css"
app.mount("/static", StaticFiles(directory="static"), name="static")


# Modelo de datos para la petición POST
# Pydantic valida automáticamente que el JSON tenga el campo "topics"
# y que sea una lista de strings
class PautaRequest(BaseModel):
    topics: list[str]


@app.get("/", response_class=HTMLResponse)
async def home():
    """Sirve la página principal (el frontend HTML)."""
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/generate")
async def api_generate(request: PautaRequest):
    """Recibe los temas y retorna la pauta generada.

    Endpoint: POST /api/generate
    Body: {"topics": ["tema 1", "tema 2"]}
    Respuesta: {"pauta": "...markdown...", "saved_to": "output/pauta_...md"}
    """

    # Filtramos temas vacíos (por si el frontend manda líneas en blanco)
    topics = [t.strip() for t in request.topics if t.strip()]

    if not topics:
        return JSONResponse(
            status_code=400,
            content={"error": "No se recibieron temas. Ingresa al menos uno."}
        )

    # Generamos la pauta con Claude API
    try:
        pauta = generate_pauta(topics)
    except Exception as e:
        error_msg = str(e)
        # Mensaje amigable para errores comunes de la API
        if "api key" in error_msg.lower() or "api_key" in error_msg.lower():
            error_msg = "API key inválida o faltante. Revisa el archivo .env con tu GEMINI_API_KEY."
        elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
            error_msg = "Límite de la API alcanzado. Espera un momento e intenta de nuevo."
        return JSONResponse(
            status_code=500,
            content={"error": error_msg}
        )

    # Guardamos en .md y generamos PDF
    filepath = save_to_file(pauta, topics)
    pdf_path = save_to_pdf(pauta, topics)

    return {
        "pauta": pauta,
        "saved_to": filepath,
        "pdf_path": pdf_path
    }


@app.get("/api/download-pdf")
async def download_pdf(path: str):
    """Descarga un PDF generado previamente.

    El frontend recibe la ruta del PDF en la respuesta de /api/generate
    y la usa acá para descargar sin volver a llamar a la IA.
    """
    if not path.endswith(".pdf") or not os.path.exists(path):
        return JSONResponse(status_code=404, content={"error": "PDF no encontrado."})

    return FileResponse(
        path,
        media_type="application/pdf",
        filename="pauta-podcast.pdf"
    )


# Esto permite correr el servidor directamente con: python3 main_web.py
# uvicorn es el servidor que ejecuta apps FastAPI
if __name__ == "__main__":
    import uvicorn
    print("\n🎙️  Generador de Pautas — Versión Web")
    print("   Abrí http://localhost:8000 en tu navegador\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
