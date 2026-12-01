#!/bin/bash
cd "$(dirname "$0")"
MODEL=gemma3:4b
[ -f .env ] && MODEL=$(grep -E '^EMILY_MODEL=' .env | cut -d= -f2 | tr -d '"' || echo gemma3:4b)
command -v python3 >/dev/null || { echo "Install Python 3 first"; exit 1; }
command -v ollama >/dev/null || { echo "Install Ollama from https://ollama.com/download first"; exit 1; }
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install -q -r requirements.txt
ollama list | grep -qi "$MODEL" || ollama pull "$MODEL"
EMILY_MODEL="$MODEL" python app.py
