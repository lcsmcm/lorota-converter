# Monta os arquivos da release do Windows em release\ (veja build.bat)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$out = Join-Path $root 'release'
$app = Join-Path $root 'dist\Lorota Converter'
$inst = Join-Path $root 'dist\Lorota Instalador.exe'
if (Test-Path $out) { Get-ChildItem $out | Remove-Item -Recurse -Force }
New-Item -ItemType Directory -Force $out | Out-Null

$version = (Select-String -Path (Join-Path $root 'app.py') -Pattern '^APP_VERSION = "(.+)"').Matches[0].Groups[1].Value
$ffdir = Split-Path (Get-Command ffmpeg).Source
$ffver = ((& (Join-Path $ffdir 'ffmpeg.exe') -version | Select-Object -First 1) -split ' ')[2]

# programa + instalador (que fica junto para atualizar e desinstalar)
Copy-Item $inst $app -Force
Compress-Archive -Path (Join-Path $app '*') -DestinationPath (Join-Path $out 'lorota-app.zip') -CompressionLevel Optimal
Compress-Archive -Path (Join-Path $ffdir 'ffmpeg.exe'), (Join-Path $ffdir 'ffprobe.exe') -DestinationPath (Join-Path $out 'lorota-ffmpeg.zip') -CompressionLevel Optimal
Copy-Item $inst $out
$mb = { param($f) [math]::Ceiling((Get-Item (Join-Path $out $f)).Length / 1MB) }
[IO.File]::WriteAllText((Join-Path $out 'versao.json'), (@{ version = $version; ffmpeg = $ffver; app_mb = (& $mb 'lorota-app.zip'); ffmpeg_mb = (& $mb 'lorota-ffmpeg.zip') } | ConvertTo-Json -Compress), [Text.UTF8Encoding]::new($false))

# versao portatil (sem instalar): pasta com tudo
$port = Join-Path $root 'build\portatil\Lorota Converter'
if (Test-Path (Split-Path $port)) { Remove-Item (Split-Path $port) -Recurse -Force }
New-Item -ItemType Directory -Force $port | Out-Null
Copy-Item (Join-Path $app '*') $port -Recurse -Force
Remove-Item (Join-Path $port 'Lorota Instalador.exe') -Force
Copy-Item (Join-Path $ffdir 'ffmpeg.exe'), (Join-Path $ffdir 'ffprobe.exe') $port -Force
@"
LOROTA CONVERTER (versao portatil)
==================================

Prefere instalar? Baixe o "Lorota Instalador.exe" na pagina do projeto:
ele cria os atalhos e atualiza o Lorota sozinho quando sai versao nova.

Para usar sem instalar:
1. Extraia esta pasta inteira em qualquer lugar (ex.: Area de Trabalho).
2. De dois cliques em "Lorota Converter.exe".
   - Se o Windows mostrar "O Windows protegeu o computador",
     clique em "Mais informacoes" > "Executar assim mesmo".
3. Cole o link e converta. Para desligar, e so fechar a janela.

Os arquivos ficam na pasta "downloads", ao lado do .exe.
Mantenha a pasta "_internal", o ffmpeg.exe e o ffprobe.exe junto do .exe.
"@ | Set-Content -Encoding utf8 (Join-Path $port 'LEIA-ME.txt')
Compress-Archive -Path $port -DestinationPath (Join-Path $out 'Lorota Converter.zip') -CompressionLevel Optimal

Get-ChildItem $out | ForEach-Object { '{0,-24} {1,8:N1} MB' -f $_.Name, ($_.Length / 1MB) }
"Versao $version (ffmpeg $ffver)"
