#!/bin/bash
# Gera "Lorota Converter.app" e "Lorota Converter Mac.zip" (com ffmpeg embutido).
# Precisa rodar num Mac: o GitHub Actions faz isso sozinho (.github/workflows/mac.yml).
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"

[ -d .venv-mac ] || "$PY" -m venv .venv-mac
.venv-mac/bin/python -m pip install -q -U flask "yt-dlp[default,deno]" pywebview pyinstaller pillow qrcode numpy mutagen

# ffmpeg e ffprobe prontos para Mac com chip Apple (arm64), sem precisar do Homebrew
FF=build/mac-ffmpeg
mkdir -p "$FF"
for tool in ffmpeg ffprobe; do
  if [ ! -x "$FF/$tool" ]; then
    curl -fsSL -o "$FF/$tool.zip" "https://ffmpeg.martin-riedl.de/redirect/latest/macos/arm64/release/$tool.zip"
    unzip -o -q "$FF/$tool.zip" -d "$FF"
    rm "$FF/$tool.zip"
    chmod +x "$FF/$tool"
  fi
done
"$FF/ffmpeg" -hide_banner -version | head -1

# deno: roda o JavaScript que o YouTube exige (sem ele, o login não adianta)
DENO="$(.venv-mac/bin/python -c 'import deno; print(deno.find_deno_bin())')"

.venv-mac/bin/python -m PyInstaller --noconfirm --windowed --name "Lorota Converter" \
  --icon docs/icon.png --osx-bundle-identifier com.lorotacorp.converter \
  --add-data "static:static" \
  --add-binary "$FF/ffmpeg:." --add-binary "$FF/ffprobe:." \
  --add-binary "$DENO:." \
  --collect-submodules yt_dlp --collect-all yt_dlp_ejs app.py

REL="release/Lorota Converter Mac"
rm -rf "$REL" && mkdir -p "$REL"
cp -R "dist/Lorota Converter.app" "$REL/"
cat > "$REL/LEIA-ME.txt" <<'TXT'
LOROTA CONVERTER (MAC)
======================

1. Arraste "Lorota Converter.app" para a pasta Aplicativos.
2. Abra o app. Na primeira vez, o Mac avisa que não consegue verificar o app,
   porque ele não tem assinatura da Apple. Para liberar (só uma vez):
   - clique em "Concluído" (ou "OK");
   - abra Ajustes do Sistema > Privacidade e Segurança;
   - lá embaixo, ao lado de "Lorota Converter foi bloqueado", clique em
     "Abrir Mesmo Assim" e confirme com a sua senha.
   Das próximas vezes, ele abre direto.
3. Cole o link e converta. Para desligar, é só fechar a janela.

As músicas ficam em Música > Lorota Converter
(dá para trocar no app, em "Trocar pasta").

Funciona em Mac com chip Apple (M1, M2, M3, M4 e mais novos).
Não precisa instalar Python, FFmpeg nem nada.

Se o botão "Abrir Mesmo Assim" não aparecer, rode no Terminal:
  xattr -dr com.apple.quarantine "/Applications/Lorota Converter.app"
TXT

ZIP="Lorota Converter Mac.zip"
rm -f "$ZIP"
ditto -c -k --keepParent "$REL" "$ZIP"   # ditto mantém os links e a assinatura do .app
echo "Pronto: $ZIP ($(du -h "$ZIP" | cut -f1))"
