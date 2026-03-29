"""Pauta Formatter — formatea la pauta para terminal y la guarda en archivo.

Toma el texto Markdown que genera la IA y lo presenta
de forma legible en la terminal, además de guardarlo
como archivo .md o PDF en la carpeta output/.
"""

import os
import re
from datetime import datetime
from fpdf import FPDF


def format_for_terminal(pauta: str) -> str:
    """Agrega separadores visuales para que la pauta se vea bien en terminal.

    Envuelve el texto Markdown con líneas decorativas
    para que sea fácil de leer en la consola.
    """

    separator = "=" * 60
    return f"\n{separator}\n{pauta}\n{separator}\n"


def save_to_file(pauta: str, topics: list[str]) -> str:
    """Guarda la pauta como archivo .md en output/ con timestamp.

    El nombre del archivo incluye la fecha y el primer tema
    para que sea fácil encontrar pautas anteriores.

    Retorna la ruta completa del archivo guardado.
    """

    # Carpeta donde se guardan las pautas
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    # Generamos un nombre de archivo descriptivo:
    # pauta_2026-03-27_vida-en-regiones.md
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")

    # Tomamos el primer tema y lo limpiamos para usarlo en el nombre
    first_topic = topics[0] if topics else "sin-tema"
    # Reemplazamos espacios por guiones y quitamos caracteres problemáticos
    slug = first_topic.lower().strip()
    slug = slug.replace(" ", "-")
    # Solo dejamos letras, números, guiones y ñ/tildes
    slug = "".join(c for c in slug if c.isalnum() or c in "-ñáéíóú")
    # Cortamos a 30 caracteres para que no quede muy largo
    slug = slug[:30]

    filename = f"pauta_{timestamp}_{slug}.md"
    filepath = os.path.join(output_dir, filename)

    # Escribimos la pauta en el archivo
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(pauta)

    return filepath


def save_to_pdf(pauta: str, topics: list[str]) -> str:
    """Convierte la pauta Markdown a un PDF con formato profesional.

    Recorre el texto línea por línea y aplica estilos según
    el tipo de contenido (título, subtítulo, bullet point, etc.).

    Retorna la ruta del PDF generado.
    """

    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    first_topic = topics[0] if topics else "sin-tema"
    slug = first_topic.lower().strip().replace(" ", "-")
    slug = "".join(c for c in slug if c.isalnum() or c in "-ñáéíóú")[:30]
    filename = f"pauta_{timestamp}_{slug}.pdf"
    filepath = os.path.join(output_dir, filename)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Fuente que soporta caracteres latinos (Helvetica viene incluida en fpdf2)
    pdf.set_font("Helvetica", size=10)

    # Header del PDF
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(0, 113, 227)  # Azul
    pdf.cell(0, 12, "No se si fue tan asi", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 6, f"Temas: {', '.join(topics)}", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.cell(0, 6, f"Generada: {datetime.now().strftime('%d/%m/%Y %H:%M')}", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(8)

    # Línea separadora
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    # Procesamos cada línea del Markdown
    for line in pauta.split("\n"):
        stripped = line.strip()
        if not stripped:
            pdf.ln(3)
            continue

        # Limpiamos el Markdown de la línea para el PDF
        clean = _clean_markdown(stripped)

        if stripped.startswith("# "):
            # Título principal
            pdf.set_font("Helvetica", "B", 16)
            pdf.set_text_color(30, 30, 30)
            pdf.multi_cell(0, 8, clean)
            pdf.ln(2)

        elif stripped.startswith("## "):
            # Subtítulo
            pdf.set_font("Helvetica", "B", 14)
            pdf.set_text_color(0, 113, 227)
            pdf.multi_cell(0, 7, clean)
            pdf.ln(2)

        elif stripped.startswith("### ") or stripped.startswith("**") and stripped.endswith("**"):
            # Sección o texto en negrita suelto
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(50, 50, 50)
            pdf.multi_cell(0, 6, clean)
            pdf.ln(1)

        elif stripped.startswith(("- ", "* ", "  - ", "  * ")):
            # Bullet point
            indent = 6 if stripped.startswith(("  -", "  *")) else 0
            bullet_text = clean.lstrip("- *").strip()

            # Si tiene negrita al inicio (ej: **Claudio:**), separamos
            bold_match = re.match(r"\*\*(.+?)\*\*[:\s]*(.*)", stripped.lstrip("- *").strip())
            if bold_match:
                pdf.set_x(15 + indent)
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_text_color(50, 50, 50)
                pdf.write(5, f"  {bold_match.group(1)}: ")
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(60, 60, 60)
                remaining = _clean_markdown(bold_match.group(2))
                if remaining:
                    pdf.multi_cell(0, 5, remaining)
                else:
                    pdf.ln(5)
            else:
                pdf.set_x(15 + indent)
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(60, 60, 60)
                pdf.multi_cell(0, 5, f"  {_clean_markdown(bullet_text)}")

        elif re.match(r"^\d+\.", stripped):
            # Lista numerada
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(50, 50, 50)
            pdf.multi_cell(0, 6, clean)
            pdf.ln(1)

        else:
            # Texto normal
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(60, 60, 60)
            pdf.multi_cell(0, 5, clean)

    pdf.output(filepath)
    return filepath


def _clean_markdown(text: str) -> str:
    """Limpia sintaxis Markdown del texto para el PDF.

    Quita #, **, *, etc. dejando solo el texto plano.
    """
    # Quitar headers (#, ##, ###)
    text = re.sub(r"^#{1,3}\s+", "", text)
    # Quitar negrita (**texto**)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    # Quitar cursiva (*texto*)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    # Quitar bullets iniciales
    text = re.sub(r"^[\-\*]\s+", "", text)
    return text.strip()
