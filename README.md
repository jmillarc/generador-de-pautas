# Podcast Script Generator — "No sé si fue tan así"

An AI-powered tool that generates structured bullet-point outlines ("pautas") for the Chilean comedy podcast **"No sé si fue tan así"**, hosted by Claudio Michaux and Lucho Miranda.

Users input vague topics or ideas, and the tool uses the Claude API to transform them into actionable talking points, comedy angles, and tangent suggestions tailored to each host's style.

## Features

- **CLI Version**: Interactive terminal interface for quick pauta generation
- **Web Version**: FastAPI backend + browser-based frontend with copy/download
- **AI-Powered**: Uses Claude API with a detailed system prompt that captures the podcast's tone, host profiles, and comedy style
- **Bullet Points Only**: Output is clean, actionable bullet points — no paragraphs, no fluff
- **Auto-Save**: Every generated pauta is saved as a `.md` file with timestamp

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3 |
| AI API | Anthropic Claude API (`anthropic`) |
| Web Framework | FastAPI + Uvicorn |
| Frontend | Vanilla HTML/CSS/JS + marked.js |
| Config | python-dotenv |

## Project Structure

```
generador-de-pautas/
├── main_cli.py              # CLI entry point
├── main_web.py              # Web server entry point
├── src/
│   ├── config.py            # API key loading and constants
│   ├── prompt_builder.py    # System + user prompt construction
│   ├── pauta_generator.py   # Claude API integration
│   └── pauta_formatter.py   # Terminal formatting and file saving
├── templates/
│   └── index.html           # Web frontend
├── static/
│   ├── css/style.css
│   └── js/app.js
└── output/                  # Generated pautas (not tracked in git)
```

## Setup

```bash
# Clone the repository
git clone https://github.com/jmillarc/generador-de-pautas.git
cd generador-de-pautas

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your Anthropic API key
```

## Usage

### CLI Version

```bash
python3 main_cli.py
```

Enter topics one per line. Press Enter on an empty line to generate.

### Web Version

```bash
python3 main_web.py
```

Open `http://localhost:8000` in your browser.

## Sample Output

The tool generates bullet-point outlines like:

```markdown
# PAUTA — "No sé si fue tan así"
## Cuando la IA nos reemplace a todos

### Para abrir
- ¿Qué pasa cuando un comediante descubre que ChatGPT escribe mejores chistes?
- Claudio: "Yo estudié fotografía y me reemplazó el celular, ahora me va a reemplazar un robot"

### Tema 1: Inteligencia Artificial
- La weá ya escribe correos, hace tareas y hasta compone canciones
- Lucho: "A mí me ofrecieron un canje con una app de IA que prometía 'mejorar tu escritura'... hermano, mi problema no es la escritura"
- Claudio: perspectiva generacional, "somos la generación que puede cambiar el mundo pero prefiere pedirle a ChatGPT que le haga el curriculum"
- Tangente: apps de citas con IA, ¿tu match es real o es un bot?
...
```

## Author

**Jonathan Millar Catalán** — [github.com/jmillarc](https://github.com/jmillarc)

AI Automation Engineer | Santiago, Chile
