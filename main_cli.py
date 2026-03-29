"""Generador de Pautas — Versión Terminal (CLI).

Entry point para generar pautas del podcast "No sé si fue tan así"
directamente desde la terminal. El usuario ingresa temas y recibe
la pauta formateada con bullet points.

Uso:
    python3 main_cli.py
"""

import sys
from src.pauta_generator import generate_pauta
from src.pauta_formatter import format_for_terminal, save_to_file


def get_topics_from_user() -> list[str]:
    """Pide al usuario que ingrese los temas del episodio.

    El usuario escribe un tema por línea.
    Línea vacía (Enter sin texto) termina el ingreso.
    Retorna la lista de temas ingresados.
    """

    print("\n🎙️  GENERADOR DE PAUTAS — 'No sé si fue tan así'")
    print("=" * 50)
    print("Ingresa los temas o ideas para el episodio.")
    print("Escribe un tema por línea. Línea vacía para terminar.\n")

    topics = []
    while True:
        topic = input(f"  Tema {len(topics) + 1}: ").strip()

        # Si el usuario presiona Enter sin escribir nada, terminamos
        if not topic:
            break

        topics.append(topic)

    return topics


def main():
    """Flujo principal de la versión terminal."""

    # Paso 1: Pedir temas al usuario
    topics = get_topics_from_user()

    # Si no ingresó nada, salimos con un mensaje amigable
    if not topics:
        print("\n❌ No ingresaste ningún tema. Intentá de nuevo.\n")
        sys.exit(0)

    # Mostramos lo que se va a generar
    print(f"\n📝 Temas recibidos: {len(topics)}")
    for i, topic in enumerate(topics, 1):
        print(f"   {i}. {topic}")

    # Paso 2: Generar la pauta con Claude API
    # Esto toma entre 5-15 segundos dependiendo de la cantidad de temas
    print("\n⏳ Generando pauta con IA... (esto puede tardar unos segundos)\n")

    try:
        pauta = generate_pauta(topics)
    except ValueError as e:
        # Error de configuración (API key faltante)
        print(str(e))
        sys.exit(1)
    except Exception as e:
        # Cualquier otro error (red, API, etc.)
        print(f"\n❌ Error al generar la pauta: {e}\n")
        sys.exit(1)

    # Paso 3: Mostrar la pauta formateada en terminal
    print(format_for_terminal(pauta))

    # Paso 4: Guardar en archivo
    filepath = save_to_file(pauta, topics)
    print(f"💾 Pauta guardada en: {filepath}\n")


# Esto permite correr el script directamente con: python3 main_cli.py
if __name__ == "__main__":
    main()
