#!/bin/bash
# Roda o Lorota Converter no Mac a partir do código (dois cliques no Finder).
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Falta o Python 3. Baixe em https://www.python.org/downloads/ e abra este arquivo de novo."
  read -r -n 1 -p "Aperte uma tecla para fechar..."
  exit 1
fi
if ! command -v ffmpeg >/dev/null 2>&1 && [ ! -x /opt/homebrew/bin/ffmpeg ] && [ ! -x /usr/local/bin/ffmpeg ]; then
  echo "Aviso: falta o FFmpeg. Instale com:  brew install ffmpeg"
fi

[ -d .venv-mac ] || python3 -m venv .venv-mac
.venv-mac/bin/python -m pip install -q -U flask "yt-dlp[default,deno]" pywebview qrcode numpy mutagen
exec .venv-mac/bin/python app.py "$@"
