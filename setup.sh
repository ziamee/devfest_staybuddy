#!/usr/bin/env bash
# One-time setup for StayBuddy. Run from anywhere:  bash setup.sh
set -euo pipefail

cd "$(dirname "$0")"

# 1. Python 3.10+ is required by google-adk.
if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 not found. Install Python 3.10 or newer first." >&2
  exit 1
fi
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
  echo "Error: Python 3.10+ needed, found $(python3 --version)." >&2
  exit 1
fi

# 2. Virtual environment.
if [ ! -d venv ]; then
  echo "Creating virtual environment in ./venv ..."
  if ! python3 -m venv venv; then
    echo "Error: could not create venv. On Ubuntu/WSL run: sudo apt install python3-venv" >&2
    exit 1
  fi
fi

# 3. Dependencies.
echo "Installing dependencies ..."
venv/bin/pip install --quiet --upgrade pip
venv/bin/pip install --quiet -r requirements.txt

# 4. API key (.env is git-ignored, so the key never gets pushed).
if [ -f .env ] && grep -q '^GOOGLE_API_KEY=.\+' .env; then
  echo ".env already has GOOGLE_API_KEY, leaving it as is."
else
  echo "Get a free API key at https://aistudio.google.com/apikey"
  read -r -s -p "Paste your Google AI Studio API key (input hidden): " api_key
  echo
  if [ -z "$api_key" ]; then
    echo "No key entered. Add GOOGLE_API_KEY=... to .env later." >&2
  else
    printf 'GOOGLE_GENAI_USE_VERTEXAI=FALSE\nGOOGLE_API_KEY=%s\n' "$api_key" > .env
    chmod 600 .env
    echo "Saved key to .env"
  fi
fi

echo
echo "Setup done. To run StayBuddy:"
echo "  source venv/bin/activate"
echo "  adk web --reload_agents"
