// Lógica del frontend — Generador de Pautas
// Maneja: envío del formulario, spinner de carga,
// renderizado de la pauta, copiar y descargar

// Guardamos el Markdown crudo para copiar y la ruta del PDF para descargar
let rawPauta = "";
let pdfPath = "";

// Referencias a los elementos del DOM
const topicsInput = document.getElementById("topics");
const generateBtn = document.getElementById("generate-btn");
const loading = document.getElementById("loading");
const resultSection = document.getElementById("result-section");
const resultContent = document.getElementById("result-content");
const copyBtn = document.getElementById("copy-btn");
const downloadBtn = document.getElementById("download-btn");
const errorMsg = document.getElementById("error-msg");


// === GENERAR PAUTA ===

generateBtn.addEventListener("click", async () => {
  // Tomamos el texto del textarea y separamos por líneas
  const text = topicsInput.value.trim();

  if (!text) {
    showError("Ingresa al menos un tema o idea.");
    return;
  }

  // Separamos por saltos de línea y filtramos líneas vacías
  const topics = text.split("\n").filter(line => line.trim() !== "");

  // Ocultamos resultado/error anterior y mostramos spinner
  hideError();
  resultSection.classList.add("hidden");
  loading.classList.remove("hidden");
  generateBtn.disabled = true;

  try {
    // Llamada al backend (POST /api/generate)
    // fetch() envía una petición HTTP al servidor FastAPI
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topics: topics })
    });

    const data = await response.json();

    // Si el servidor devolvió un error
    if (data.error) {
      showError(data.error);
      return;
    }

    // Guardamos el Markdown crudo para copiar y la ruta del PDF
    rawPauta = data.pauta;
    pdfPath = data.pdf_path || "";

    // Renderizamos el Markdown a HTML usando marked.js
    // marked.parse() convierte "## Título" en "<h2>Título</h2>", etc.
    resultContent.innerHTML = marked.parse(rawPauta);

    // Mostramos la sección de resultado
    resultSection.classList.remove("hidden");

  } catch (err) {
    showError("Error de conexión con el servidor. ¿Está corriendo main_web.py?");
  } finally {
    // Siempre ocultamos el spinner y reactivamos el botón
    loading.classList.add("hidden");
    generateBtn.disabled = false;
  }
});


// === COPIAR AL PORTAPAPELES ===

copyBtn.addEventListener("click", async () => {
  // navigator.clipboard.writeText() copia texto al portapapeles del sistema
  // Es la forma moderna de hacer "Ctrl+C" desde código
  try {
    await navigator.clipboard.writeText(rawPauta);
    // Feedback visual: cambiamos el texto del botón brevemente
    copyBtn.textContent = "Copiado!";
    setTimeout(() => { copyBtn.textContent = "Copiar"; }, 2000);
  } catch {
    showError("No se pudo copiar. Intenta seleccionar el texto manualmente.");
  }
});


// === DESCARGAR COMO PDF ===

downloadBtn.addEventListener("click", () => {
  if (!pdfPath) {
    showError("No hay PDF disponible. Genera una pauta primero.");
    return;
  }

  // Descargamos el PDF desde el servidor usando la ruta que nos dio /api/generate
  // encodeURIComponent() convierte caracteres especiales en la ruta para que funcione en la URL
  const url = `/api/download-pdf?path=${encodeURIComponent(pdfPath)}`;
  const a = document.createElement("a");
  a.href = url;
  a.download = "pauta-podcast.pdf";
  a.click();
});


// === HELPERS ===

function showError(message) {
  errorMsg.textContent = message;
  errorMsg.classList.remove("hidden");
}

function hideError() {
  errorMsg.classList.add("hidden");
}

// Permitir generar con Ctrl+Enter / Cmd+Enter desde el textarea
topicsInput.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    generateBtn.click();
  }
});
