<p align="center">
  <img src="docs/icon.png" width="96" alt="Ícone do Lorota Converter">
</p>

<h1 align="center">Lorota Converter</h1>

<p align="center">
  App desktop para Windows e Mac que transforma links do YouTube, Spotify, SoundCloud, Bandcamp e +1000 sites em <b>MP3</b>, <b>M4A</b>, <b>FLAC</b>, <b>WAV</b> ou <b>vídeo</b>. Tem estúdio de edição e preparação de <b>set de DJ</b> direto para o pendrive.
</p>

<p align="center">
  <a href="https://github.com/lcsmcm/lorota-converter/releases/latest"><b>⬇️ Baixar para Windows ou Mac</b></a> · <a href="https://lcsmcm.github.io/lorota-converter/">Site</a>
</p>

**Windows:** baixe o **`Lorota Instalador.exe`** na página da versão e abra. Ele baixa a versão mais nova, cria os atalhos no menu Iniciar e na Área de Trabalho e aparece em *Configurações → Aplicativos* para desinstalar. Quando sai versão nova, o próprio Lorota avisa com o botão **Atualizar** lá em cima: ele fecha, atualiza e abre de novo sozinho. Prefere não instalar? Use o `Lorota Converter.zip` (versão portátil).

> O instalador não tem assinatura digital paga. Se o Windows mostrar "O Windows protegeu o computador", clique em **Mais informações → Executar assim mesmo**.

<p align="center">
  <img src="docs/screenshot.jpg" width="720" alt="Tela do Lorota Converter">
</p>

## Funcionalidades

- **Busca pelo nome**: não tem o link? Digite o nome da música e escolha entre os 6 primeiros resultados do YouTube.
- **Áudio MP3**: 128, 192, 256 ou 320 kbps, com capa, título e artista embutidos.
- **Áudio M4A (AAC)**: o formato do iPhone e do Apple Music, com capa.
- **Áudio FLAC**: sem perda de qualidade, com capa e etiquetas (menor que o WAV).
- **Áudio WAV 24-bit**: sem compressão e na taxa de amostragem original da fonte, sem reamostrar.
- **Opções do Converter** (botão **Opções**, ficam salvas):
  - **pasta para cada playlist** e **músicas numeradas** na ordem dela (01 - …, 02 - …), com álbum e número da faixa nas etiquetas;
  - **letra dentro da música** (MP3, M4A e FLAC), da base aberta [LRCLIB](https://lrclib.net);
  - **pular repetidas**: o que já está na lista no mesmo formato não baixa de novo (colando o link de novo, baixa assim mesmo);
  - **volume igual em todas**: deixa as músicas em -11 LUFS, com limitador para não estourar.
- **Vídeo** em **MP4, MOV, MKV, WEBM ou AVI**, com resolução **Máx, 1080p, 720p ou 480p**.
  - Dá preferência a H.264 + AAC, que abrem em qualquer player. MP4, MOV e MKV saem sem recodificar, então não perdem qualidade.
- **Você escolhe onde salvar**: em "📂 Salvar em", clique em **Trocar pasta** e os arquivos prontos vão direto para lá, sem sobrescrever nada que já exista. O botão **Padrão** volta para a pasta `downloads` do app.
- **Links do Spotify**: o áudio do Spotify é protegido, então o app lê o nome, o artista, o álbum e a capa da página pública da música, acha a mesma faixa no YouTube e grava os dados e a capa do Spotify no MP3. Funciona com links de **música**, **playlist** e **álbum**. Uma playlist ou um álbum viram um item por música na lista; a lista de faixas vem da página pública de "incorporar" do Spotify, que mostra até cerca de 100 faixas.
- **Abas**: **⬇️ Converter**, para baixar vários links de uma vez, **🎛️ Estúdio**, para editar, **🎧 DJ**, para mixar, e **💜 Apoie**, para apoiar o projeto com Pix.
- **Estúdio com editor de áudio**: cole o link, escolha MP3 ou WAV, e o app converte e já abre a mesa de edição. Também dá para abrir uma música que já está na lista (ou clicar em **✂️ Editar** num item da aba Converter). O editor:
  - mostra a onda da música, com zoom pela rodinha do mouse, e toca a partir de qualquer ponto;
  - arraste na onda para marcar um trecho e escolha **manter só o trecho** ou **apagar o trecho**;
  - **fade in**, **fade out**, **volume** e **normalizar** (pico em -0,3 dB, sem estourar);
  - **Ouvir como vai ficar** toca a prévia do corte, com os fades e o volume;
  - **tom** (±6 semitons) e **velocidade** (75 a 125%) sem efeito esquilo, e **tirar a voz (karaokê)**, com prévia ao vivo da velocidade e do karaokê;
  - **toque de celular**: o trecho marcado (até 40 s), com entrada e saída suaves, em `.m4r` (iPhone) ou `.mp3` (Android);
  - salva uma **cópia** ("Música (editado).mp3") na mesma pasta, mantendo capa, título e qualidade. O original não muda.
- **Arquivos do computador**: no Estúdio, clique em **📂 Abrir arquivo do computador** (ou arraste músicas e vídeos para a janela) para editar o que você já tem. Também dá para soltar uma música direto num deck do DJ.
  - MP3, WAV, MP4, MOV, MKV, WEBM e AVI abrem direto. Na janela do app, o arquivo é usado onde ele está, sem cópia, e a edição é salva ao lado dele.
  - FLAC e AIFF viram WAV 24-bit; M4A, AAC, OGG, OPUS e WMA viram MP3 320; WMV, FLV, M4V, 3GP, MPG e TS viram MP4. A cópia convertida vai para a pasta escolhida, e o original não muda.
  - Título, artista e capa são lidos do próprio arquivo.
- **Editor de vídeo** (no Estúdio, escolhendo **Vídeo**, ou no **✂️ Editar** de um vídeo da lista):
  - player do vídeo e linha do tempo com miniaturas e a onda do som;
  - **manter** ou **apagar** um trecho, com **corte rápido** opcional (sem recodificar, na hora);
  - **fade** de entrada e saída na imagem e no som, **volume**, **normalizar** e **tirar o som**;
  - **girar 90°** e recortar em **vertical 9:16** (Reels, TikTok, Shorts) ou **quadrado 1:1**, com prévia na tela;
  - **vertical com fundo**: o vídeo inteiro no meio e ele mesmo desfocado atrás, sem cortar nada;
  - **Salvar GIF** do trecho (até 20 s), com paleta própria para ficar bonito e leve;
  - **Salvar só o áudio (MP3)** do trecho;
  - salva uma cópia no mesmo formato (MP4, MOV, MKV, WEBM ou AVI), mostrando a porcentagem. Vídeos que a janela não toca direto (como AVI) ganham uma prévia leve só para editar.
- **Aba 🎧 DJ → Preparar set**: o que o Rekordbox e o Serato fazem para preparar o pendrive:
  - **sets** (playlists) com arrastar para ordenar, duração, faixa de BPM e aviso de **passagens com tom que choca**;
  - análise de **BPM**, **tom** (roda de Camelot: 8A, 9B…) e **energia** (1 a 10), feita no próprio computador;
  - **Sugerir ordem**: reorganiza para os tons serem vizinhos, o BPM próximo e a energia subir (dá para desfazer);
  - na biblioteca, filtro **Combina com a escolhida** (tom vizinho e BPM parecido) e **Fora do set**;
  - em cada música: até **8 cues** com nome e cor (encaixam na batida), **nota** de 0 a 5, **cor**, **energia**, **tom** e **comentário**;
  - **Testar passagem**: abre a música e a próxima nos decks;
  - **Mandar pro pendrive**: acha o pendrive, copia na ordem com o número na frente (é como os CDJs mostram), grava **BPM, tom, nota e cues** dentro das músicas (o Serato lê direto; as originais não mudam), cria um **rekordbox.xml** com os sets, cues e grade de batidas e uma playlist **.m3u8** em cada pasta. Mandar de novo atualiza a pasta e apaga o que saiu do set.
- **Aba 🎧 DJ → Testar mix**: dois decks e um mixer para ouvir as passagens antes da festa:
  - **BPM e grade de batidas** descobertos sozinhos (sem bibliotecas extras), com **TAP**, **×2** e **÷2** para acertar na mão;
  - **SYNC**: acerta o tempo e encaixa a batida no outro deck;
  - onda de perto com a grade de batidas (arraste para mexer na música) e visão geral da faixa;
  - **CUE**, **4 hot cues** (ficam salvos por música), **loops** de ½ a 16 batidas e botões para adiantar/atrasar;
  - controle de **tempo** (±8, 16 ou 50%) com **trava de tom** (KEY);
  - **EQ de 3 bandas** com kill, **filtro** (abafa ou afina), volume por canal com medidor, **crossfader** e master com limitador;
  - **efeitos**: eco no tempo da música, reverb, flanger e corte (gate) no ritmo, com quantidade;
  - os cues marcados no Preparar set já aparecem nos botões de cue;
  - **Gravar mix**: grava o que sai do mixer e salva em MP3 320 na pasta e na lista;
  - biblioteca com busca, BPM de cada música e um campo para colar links (música, playlist ou álbum), que viram MP3 320.
- **Lista de links + "Baixar tudo"**: cada link começa a converter assim que é colado, até 3 ao mesmo tempo, e os demais esperam a vez. No fim, dá para **baixar tudo** ou **só os selecionados** de uma vez:
  - na janela do app, você escolhe uma pasta e os arquivos são copiados para lá;
  - no navegador, vem tudo num `.zip`.
  - A lista fica salva entre uma abertura e outra, e os itens já baixados ganham a marca "✓ baixado".
  - Se o YouTube barrar por excesso de pedidos, o app espera e tenta de novo sozinho. Também há um botão **Tentar de novo** em cada item com erro.
- **Fonte de maior qualidade**: sempre escolhe a faixa de áudio de maior bitrate disponível.
- **Janela nativa**: não abre o navegador. Usa o WebView2 que já vem no Windows 10/11.
- **Executável portátil**: um `.exe` que roda em qualquer PC Windows, sem instalar Python.
- **Versão para Mac**: um `.app` para Macs com chip Apple (M1 ou mais novo), com o FFmpeg embutido. As músicas vão para `Música/Lorota Converter`.
- **Interface animada**: logo com letras em onda, fundo em degradê animado e seletores com transição.
- **Menu ⚙️** (no topo): tema **escuro, claro ou automático**, idioma **português, inglês ou espanhol**, **abrir junto com o Windows** (fica escondido perto do relógio), **aviso** (notificação do Windows) quando uma playlist inteira termina, **histórico e números** (conversões, MB, por mês, de onde vem, formatos e artistas), **atalhos do teclado**, **novidades** e **reportar problema** (abre uma issue já com versão e sistema).
- **Atalhos**: **Ctrl+V** fora de uma caixa de texto cola o link e já converte, **Ctrl+K** ou **/** vai para a caixa do link, **Ctrl+1/2/3** troca de aba, **Ctrl+H** abre o histórico, **?** mostra a lista.

## Como funciona

```
┌──────────────────────┐     HTTP local      ┌────────────────────────┐
│ Janela (pywebview)   │ ──────────────────► │ Flask (app.py)         │
│ static/index.html    │ ◄── progresso/JSON ─│  └─ yt-dlp  → download │
└──────────────────────┘                     │  └─ ffmpeg  → conversão│
                                             └────────────────────────┘
```

- **Backend:** Python + [Flask](https://flask.palletsprojects.com/). Cada conversão roda numa thread, e a interface acompanha o progresso consultando a API.
- **Download e extração:** [yt-dlp](https://github.com/yt-dlp/yt-dlp).
- **Conversão:** [FFmpeg](https://ffmpeg.org/).
- **Análise de tom e energia:** [NumPy](https://numpy.org/) (FFT e cromagrama). **Etiquetas** (BPM, tom, cues do Serato, letra): [Mutagen](https://mutagen.readthedocs.io/).
- **Janela desktop:** [pywebview](https://pywebview.flowrl.com/).
- **Frontend:** HTML, CSS e JavaScript puros, sem framework.
- **Empacotamento:** [PyInstaller](https://pyinstaller.org/), gerando um `.exe` único com ícone gerado por código (`tools/make_icon.py`).

## Rodando a partir do código

Pré-requisitos: **Python 3.11+** e **FFmpeg** no PATH (`winget install Gyan.FFmpeg`).

```bash
git clone https://github.com/lcsmcm/lorota-converter.git
cd lorota-converter
iniciar.bat
```

O `iniciar.bat` cria o ambiente virtual, instala e atualiza as dependências e abre a janela do app.
Para usar no navegador, rode `iniciar.bat --browser`.

**No Mac:** instale o FFmpeg (`brew install ffmpeg`) e dê dois cliques no `iniciar.command`, ou rode `./iniciar.command` no Terminal.

**Atalho na Área de Trabalho:** rode `criar-atalho.bat` uma vez. Ele cria o atalho "Lorota Converter" com o ícone do app. O atalho abre o app pelo Python, que é assinado digitalmente, então funciona mesmo quando o **Controle Inteligente de Aplicativos** do Windows bloqueia o `.exe`.

## Gerando o executável

```bash
build.bat
```

Tudo sai na pasta `release/`:

| Arquivo | Para quê |
| --- | --- |
| `Lorota Instalador.exe` | o instalador (instala, atualiza e desinstala; baixa o resto da última release) |
| `lorota-app.zip` | o programa, usado pelo instalador e pela atualização (~41 MB) |
| `lorota-ffmpeg.zip` | FFmpeg + FFprobe, só baixado na primeira vez ou quando muda |
| `versao.json` | a versão atual: o app confere ao abrir para mostrar o botão **Atualizar** |
| `Lorota Converter.zip` | versão portátil, sem instalar |

Os cinco vão anexados em cada release. O app é gerado como pasta (PyInstaller `--onedir`), que abre em ~1 s, sem descompactar tudo a cada abertura como um `.exe` único. Instalado, ele guarda a lista em `%LOCALAPPDATA%\Lorota Converter` e as músicas em `Música\Lorota Converter`, para a atualização nunca mexer nelas.

**Mac:** o `.app` precisa ser gerado num Mac. O GitHub Actions (`.github/workflows/mac.yml`) faz isso sozinho: a cada mudança, ele gera e testa o app num Mac do GitHub; a cada release publicada, anexa o `Lorota Converter Mac.zip` nela. Num Mac, dá para gerar na mão com `bash tools/build_mac.sh`.

O app do Mac não tem assinatura da Apple. Na primeira vez que abrir, libere em **Ajustes do Sistema → Privacidade e Segurança → Abrir Mesmo Assim**.

## Estrutura

```
app.py              servidor Flask + lógica de download/conversão + janela nativa
static/index.html   interface (HTML/CSS/JS)
iniciar.bat         roda o app a partir do código (Windows)
iniciar.command     roda o app a partir do código (Mac)
build.bat           gera o app, o instalador e os arquivos da release
installer/          o Lorota Instalador (instalador.py + instalador.html)
tools/build_mac.sh  gera o .app do Mac e o zip
tools/make_icon.py  gera o ícone
tools/package.ps1   monta os arquivos da release
```

## 💜 Apoie o projeto

O Lorota Converter é grátis e sem anúncios. Se ele te ajudou, um Pix de qualquer valor ajuda a manter o projeto vivo 💜

<p align="center">
  <img src="docs/pix.png" width="220" alt="QR Code do Pix para apoiar o Lorota Converter">
</p>

Leia o QR Code no app do seu banco (**Pix → Ler QR Code**) e escolha o valor, ou use a chave aleatória:

```
f5166e8e-f569-47c1-81df-83e49bbca011
```

O nome que aparece no banco é **Lucas Mendes Cardoso Martins**. No app, a aba **💜 Apoie** gera o QR já com o valor escolhido.

## Aviso

Projeto pessoal, para fins de estudo. Baixe apenas conteúdo que você tem direito de baixar e respeite os termos de uso de cada plataforma.

---

<p align="center">Lorota Corp</p>
