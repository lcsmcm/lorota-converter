@echo off
rem Gera tudo que vai na release do Windows (pasta release\):
rem   Lorota Instalador.exe  - o instalador (baixa a versao mais nova do GitHub)
rem   lorota-app.zip         - o programa (o instalador e a atualizacao usam)
rem   lorota-ffmpeg.zip      - ffmpeg + ffprobe (so baixado quando muda)
rem   versao.json            - versao atual (o app confere para avisar de atualizacao)
rem   Lorota Converter.zip   - versao portatil, sem instalar
cd /d "%~dp0"
if not exist .venv python -m venv .venv
.venv\Scripts\python.exe -m pip install -q -U flask "yt-dlp[default,deno]" pywebview pyinstaller pillow qrcode numpy mutagen pystray
if not exist build mkdir build
rem deno: roda o JavaScript que o YouTube exige (sem ele, o login nao adianta)
for /f "delims=" %%d in ('.venv\Scripts\python.exe -c "import deno; print(deno.find_deno_bin())"') do set "DENO=%%d"
.venv\Scripts\python.exe -I tools\make_icon.py build\icon.ico

rem pasta (onedir): abre bem mais rapido que um .exe unico, que se descompacta toda vez
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onedir --windowed --name "Lorota Converter" ^
  --icon build\icon.ico --add-data "static;static" --add-data "docs\icon.ico;docs" --collect-submodules yt_dlp --collect-all yt_dlp_ejs --add-binary "%DENO%;." app.py || exit /b 1

.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name "Lorota Instalador" ^
  --icon build\icon.ico --add-data "installer\instalador.html;." --add-data "static\fonts;fonts" installer\instalador.py || exit /b 1

powershell -NoProfile -ExecutionPolicy Bypass -File tools\package.ps1
