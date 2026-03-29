"""Extractor de transcripciones — descarga subtítulos de la playlist de YouTube.

Este script:
1. Lee la playlist y obtiene título + ID de cada video
2. Descarga los subtítulos auto-generados (español) de cada uno
3. Guarda cada transcripción en data/transcripts/
4. Genera un resumen consolidado en data/podcast_corpus.txt

Uso:
    python3 extract_transcripts.py
"""

import os
import json
import subprocess
from youtube_transcript_api import YouTubeTranscriptApi

# URL de la playlist del podcast
PLAYLIST_URL = "https://www.youtube.com/playlist?list=PL9l7vv_KJNcVZQYFkSENSl4rfiG_j2WKW"

# Carpetas de salida
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
TRANSCRIPTS_DIR = os.path.join(DATA_DIR, "transcripts")
os.makedirs(TRANSCRIPTS_DIR, exist_ok=True)


def get_playlist_videos() -> list[dict]:
    """Obtiene título e ID de cada video de la playlist usando yt-dlp.

    yt-dlp puede leer metadatos de una playlist sin descargar nada.
    Usamos --flat-playlist para que solo lea la lista, no cada video.
    """

    print("\n📋 Obteniendo videos de la playlist...")

    # yt-dlp con --flat-playlist solo extrae los metadatos básicos
    # --dump-json imprime cada video como una línea JSON
    result = subprocess.run(
        [
            "yt-dlp",
            "--flat-playlist",
            "--dump-json",
            "--no-warnings",
            PLAYLIST_URL
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"❌ Error al leer playlist: {result.stderr}")
        return []

    videos = []
    for line in result.stdout.strip().split("\n"):
        if not line.strip():
            continue
        data = json.loads(line)
        videos.append({
            "id": data.get("id", ""),
            "title": data.get("title", "Sin título"),
            "url": data.get("url", ""),
        })

    print(f"   Encontrados: {len(videos)} videos")
    return videos


# Instancia global de la API (la v1.2+ requiere instanciar la clase)
api = YouTubeTranscriptApi()


def download_transcript(video_id: str, title: str) -> str | None:
    """Descarga los subtítulos de un video de YouTube.

    Usa la API v1.2+ que requiere instanciar YouTubeTranscriptApi().
    Intenta descargar subtítulos en español (auto-generados o manuales).
    Retorna el texto completo o None si no hay subtítulos.
    """

    try:
        # fetch() descarga los subtítulos en el idioma indicado
        # Cada snippet tiene .text, .start, .duration
        result = api.fetch(video_id, languages=["es"])

        # Unimos todos los snippets en un solo texto
        full_text = " ".join(snippet.text for snippet in result)
        return full_text

    except Exception as e:
        error_msg = str(e)
        # Mensajes más claros para errores comunes
        if "disabled" in error_msg.lower():
            print(f"      ⚠️  Subtítulos deshabilitados")
        elif "private" in error_msg.lower() or "unavailable" in error_msg.lower():
            print(f"      ⚠️  Video privado o no disponible")
        else:
            print(f"      ⚠️  Error: {error_msg[:80]}")
        return None


def save_transcript(video: dict, text: str, index: int):
    """Guarda la transcripción de un video como archivo .txt.

    El nombre incluye el número de capítulo y un slug del título.
    """

    # Limpiamos el título para usarlo como nombre de archivo
    slug = video["title"].lower().strip()
    slug = slug.replace(" ", "-").replace("/", "-")
    slug = "".join(c for c in slug if c.isalnum() or c in "-ñáéíóú")[:50]

    filename = f"{index:02d}_{slug}.txt"
    filepath = os.path.join(TRANSCRIPTS_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        # Header con metadatos del video
        f.write(f"TÍTULO: {video['title']}\n")
        f.write(f"VIDEO ID: {video['id']}\n")
        f.write(f"{'=' * 60}\n\n")
        f.write(text)

    return filepath


def generate_corpus(videos: list[dict], transcripts: dict[str, str]):
    """Genera un archivo consolidado con todos los títulos y transcripciones.

    Este archivo es el que vamos a usar para alimentar el prompt de la IA.
    Incluye los títulos (para entender los temas) y fragmentos de cada capítulo.
    """

    corpus_path = os.path.join(DATA_DIR, "podcast_corpus.txt")

    with open(corpus_path, "w", encoding="utf-8") as f:
        f.write("CORPUS DEL PODCAST — 'No sé si fue tan así'\n")
        f.write("Claudio Michaux & Lucho Miranda\n")
        f.write(f"Total de capítulos: {len(videos)}\n")
        f.write(f"Capítulos con transcripción: {len(transcripts)}\n")
        f.write("=" * 60 + "\n\n")

        # Primero: lista completa de títulos (útil para entender los temas)
        f.write("TÍTULOS DE TODOS LOS CAPÍTULOS:\n")
        f.write("-" * 40 + "\n")
        for i, video in enumerate(videos, 1):
            f.write(f"{i}. {video['title']}\n")
        f.write("\n" + "=" * 60 + "\n\n")

        # Después: transcripciones (fragmentos de cada capítulo)
        f.write("TRANSCRIPCIONES:\n")
        f.write("-" * 40 + "\n\n")
        for video_id, text in transcripts.items():
            # Buscamos el título del video
            title = next(
                (v["title"] for v in videos if v["id"] == video_id),
                "Sin título"
            )
            f.write(f"--- {title} ---\n")
            f.write(f"{text}\n\n")

    print(f"\n📄 Corpus consolidado guardado en: {corpus_path}")
    return corpus_path


def main():
    """Flujo principal: playlist → transcripciones → corpus."""

    # Paso 1: Obtener videos de la playlist
    videos = get_playlist_videos()
    if not videos:
        print("❌ No se pudieron obtener videos. Verifica la URL de la playlist.")
        return

    # Paso 2: Descargar transcripción de cada video
    print("\n🎤 Descargando transcripciones...\n")
    transcripts = {}
    failed = []

    for i, video in enumerate(videos, 1):
        print(f"   [{i}/{len(videos)}] {video['title'][:60]}...")

        text = download_transcript(video["id"], video["title"])

        if text:
            # Guardamos el archivo individual
            filepath = save_transcript(video, text, i)
            transcripts[video["id"]] = text
            print(f"      ✅ Guardado ({len(text)} caracteres)")
        else:
            failed.append(video["title"])
            print(f"      ❌ Sin subtítulos disponibles")

    # Paso 3: Generar corpus consolidado
    corpus_path = generate_corpus(videos, transcripts)

    # Resumen final
    print(f"\n{'=' * 60}")
    print(f"📊 RESUMEN:")
    print(f"   Videos en playlist: {len(videos)}")
    print(f"   Con transcripción:  {len(transcripts)}")
    print(f"   Sin subtítulos:     {len(failed)}")
    print(f"\n📁 Transcripciones individuales en: data/transcripts/")
    print(f"📄 Corpus completo en: data/podcast_corpus.txt")

    if failed:
        print(f"\n⚠️  Videos sin subtítulos:")
        for title in failed:
            print(f"   - {title}")


if __name__ == "__main__":
    main()
