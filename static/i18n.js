// Lorota Converter: inglês e espanhol.
// A página é escrita em português; aqui cada texto que aparece na tela (e os que o app
// escreve depois: avisos, status, botões) é trocado pela tradução. Voltar para PT devolve o original.
(() => {
  // 'português': ['English', 'Español']
  const D = {
    // barra do topo e menu
    'Converter': ['Convert', 'Convertir'], 'Estúdio': ['Studio', 'Estudio'], 'DJ': ['DJ', 'DJ'], 'Atualizar': ['Update', 'Actualizar'], 'Apoie': ['Support', 'Apoya'],
    'Tema': ['Theme', 'Tema'], 'Escuro': ['Dark', 'Oscuro'], 'Claro': ['Light', 'Claro'], 'Auto': ['Auto', 'Auto'], 'Idioma': ['Language', 'Idioma'],
    'Abrir junto com o Windows': ['Start with Windows', 'Abrir al iniciar Windows'],
    'Fica escondido perto do relógio, pronto para usar': ['Stays hidden next to the clock, ready to use', 'Queda oculto junto al reloj, listo para usar'],
    'Avisar quando terminar': ['Notify when done', 'Avisar al terminar'],
    'Notificação quando uma playlist inteira fica pronta': ['A notification when a whole playlist is ready', 'Una notificación cuando toda la playlist está lista'],
    '📊 Histórico e números': ['📊 History and stats', '📊 Historial y números'], '⌨️ Atalhos do teclado': ['⌨️ Keyboard shortcuts', '⌨️ Atajos de teclado'],
    '✨ Novidades': ["✨ What's new", '✨ Novedades'], '🐞 Reportar problema': ['🐞 Report a problem', '🐞 Reportar un problema'],
    'Tema, idioma, histórico e mais': ['Theme, language, history and more', 'Tema, idioma, historial y más'], 'Mais opções': ['More options', 'Más opciones'],
    'Apoie o projeto com um Pix': ['Support the project with Pix', 'Apoya el proyecto con Pix'], 'Lorota Converter: início': ['Lorota Converter: home', 'Lorota Converter: inicio'],
    'Seções': ['Sections', 'Secciones'], 'Fechar': ['Close', 'Cerrar'],

    // histórico
    'Histórico e números': ['History and stats', 'Historial y números'], 'conversões': ['conversions', 'conversiones'], 'baixados': ['downloaded', 'descargados'],
    'neste mês': ['this month', 'este mes'], 'de onde mais vem': ['top source', 'de dónde más viene'], 'Por mês': ['Per month', 'Por mes'],
    'De onde vem': ['Sources', 'De dónde viene'], 'Formatos': ['Formats', 'Formatos'], 'Mais baixados': ['Most downloaded', 'Más descargados'],
    'Limpar histórico': ['Clear history', 'Borrar historial'], 'Baixar de novo': ['Download again', 'Descargar de nuevo'], 'Na lista ✓': ['In the list ✓', 'En la lista ✓'],
    'Procurar no histórico…': ['Search history…', 'Buscar en el historial…'], 'Apaga só o histórico (os arquivos ficam)': ['Clears only the history (files stay)', 'Borra solo el historial (los archivos quedan)'],
    'Carregando…': ['Loading…', 'Cargando…'], 'Nada encontrado.': ['Nothing found.', 'No se encontró nada.'], 'O histórico está vazio.': ['History is empty.', 'El historial está vacío.'],
    'Ainda não tem nada aqui: converta alguma coisa!': ['Nothing here yet: convert something!', 'Aún no hay nada: ¡convierte algo!'],
    'Apagar o histórico? Os arquivos baixados continuam onde estão.': ['Clear the history? Downloaded files stay where they are.', '¿Borrar el historial? Los archivos descargados siguen donde están.'],
    'jan': ['Jan', 'ene'], 'fev': ['Feb', 'feb'], 'mar': ['Mar', 'mar'], 'abr': ['Apr', 'abr'], 'mai': ['May', 'may'], 'jun': ['Jun', 'jun'],
    'jul': ['Jul', 'jul'], 'ago': ['Aug', 'ago'], 'set': ['Sep', 'sep'], 'out': ['Oct', 'oct'], 'nov': ['Nov', 'nov'], 'dez': ['Dec', 'dic'],
    'Outros': ['Other', 'Otros'],

    // atalhos
    'Atalhos do teclado': ['Keyboard shortcuts', 'Atajos de teclado'], 'ou': ['or', 'o'], 'Espaço': ['Space', 'Espacio'],
    'Cola o link e já converte (em qualquer lugar da janela)': ['Pastes the link and starts converting (anywhere in the window)', 'Pega el enlace y empieza a convertir (en cualquier parte de la ventana)'],
    'Vai para a caixa do link / da busca': ['Jumps to the link / search box', 'Va al cuadro del enlace / búsqueda'],
    'Converter, Estúdio e DJ': ['Convert, Studio and DJ', 'Convertir, Estudio y DJ'], 'Histórico e números ': ['History and stats ', 'Historial y números '],
    'Toca / pausa no Estúdio e no Preparar set': ['Play / pause in the Studio and in Set prep', 'Reproduce / pausa en el Estudio y en Preparar set'],
    'Cues da música (Preparar set)': ['Track cues (Set prep)', 'Cues de la canción (Preparar set)'], 'Fecha janelas e menus': ['Closes windows and menus', 'Cierra ventanas y menús'],
    'Mostra esta lista': ['Shows this list', 'Muestra esta lista'],

    // Converter
    'Cola o link, a gente devolve o som (ou o vídeo). YouTube, Spotify, SoundCloud, Bandcamp e mais.': ['Paste a link, we hand back the sound (or the video). YouTube, Spotify, SoundCloud, Bandcamp and more.', 'Pega el enlace y te devolvemos el audio (o el video). YouTube, Spotify, SoundCloud, Bandcamp y más.'],
    'Cole um link ou digite o nome da música…': ['Paste a link or type the song name…', 'Pega un enlace o escribe el nombre de la canción…'],
    'Resultados': ['Results', 'Resultados'], 'Vídeo': ['Video', 'Video'], 'Máx': ['Max', 'Máx'], 'Formato': ['Format', 'Formato'], 'Formato do vídeo': ['Video format', 'Formato del video'],
    'Resolução': ['Resolution', 'Resolución'], 'Qualidade': ['Quality', 'Calidad'],
    'AAC: o formato do iPhone e do Apple Music': ['AAC: the iPhone and Apple Music format', 'AAC: el formato del iPhone y Apple Music'],
    'Sem perda de qualidade, com capa (menor que o WAV)': ['Lossless, with cover art (smaller than WAV)', 'Sin pérdida, con portada (más chico que WAV)'],
    '📂 Salvar em': ['📂 Save to', '📂 Guardar en'], 'Trocar pasta': ['Change folder', 'Cambiar carpeta'], 'Padrão': ['Default', 'Predeterminada'], 'Opções': ['Options', 'Opciones'],
    'Voltar para a pasta downloads do app': ["Back to the app's downloads folder", 'Volver a la carpeta downloads de la app'],
    'Pasta para cada playlist': ['A folder for each playlist', 'Una carpeta por playlist'],
    'As músicas de uma playlist/álbum vão para uma pasta com o nome dela': ['Songs from a playlist/album go into a folder with its name', 'Las canciones de una playlist/álbum van a una carpeta con su nombre'],
    'Numerar na ordem da playlist': ['Number in playlist order', 'Numerar en el orden de la playlist'],
    '01 - …, 02 - … (fica na ordem no carro, no pendrive e no celular)': ['01 - …, 02 - … (stays in order in the car, on USB drives and phones)', '01 - …, 02 - … (queda en orden en el auto, el pendrive y el celular)'],
    'Letra dentro da música': ['Lyrics inside the file', 'Letra dentro de la canción'],
    'Aparece no celular e nos players (MP3, M4A e FLAC)': ['Shows on phones and players (MP3, M4A and FLAC)', 'Aparece en el celular y en los reproductores (MP3, M4A y FLAC)'],
    'Pular músicas repetidas': ['Skip duplicates', 'Saltar canciones repetidas'],
    'Não baixa de novo o que já está na lista no mesmo formato': ["Doesn't download again what's already in the list in the same format", 'No descarga de nuevo lo que ya está en la lista en el mismo formato'],
    'Volume igual em todas': ['Same volume for all', 'Mismo volumen en todas'],
    'Deixa as músicas no mesmo volume (-11 LUFS), sem estourar': ['Brings all songs to the same loudness (-11 LUFS), without clipping', 'Deja todas las canciones al mismo volumen (-11 LUFS), sin saturar'],
    'Não tem o link?': ["Don't have the link?", '¿No tienes el enlace?'], 'Digite o nome da música': ['Type the song name', 'Escribe el nombre de la canción'],
    'e escolha. Vai colando links (dá até': ['and pick one. Keep pasting links (even', 'y elige. Ve pegando enlaces (incluso'],
    'playlist e álbum': ['playlists and albums', 'playlists y álbumes'],
    'do Spotify, YouTube, SoundCloud e Bandcamp): cada um': ['from Spotify, YouTube, SoundCloud and Bandcamp): each one', 'de Spotify, YouTube, SoundCloud y Bandcamp): cada uno'],
    'já começa a converter': ['starts converting right away', 'empieza a convertir al instante'],
    'e cai direto na pasta acima. No fim, dá pra': ['and lands in the folder above. At the end you can', 'y cae directo en la carpeta de arriba. Al final puedes'],
    'Baixar tudo': ['Download all', 'Descargar todo'],
    '(ou só os escolhidos) e mandar uma cópia pra outro lugar. Arquivos do computador também entram: é só arrastar para a janela.': ['(or just the selected ones) and send a copy somewhere else. Files from your computer work too: just drag them into the window.', '(o solo los elegidos) y mandar una copia a otro lugar. Los archivos de tu computadora también entran: solo arrástralos a la ventana.'],
    'Todos': ['All', 'Todos'], 'prontos': ['ready', 'listos'], 'Selecionar todos': ['Select all', 'Seleccionar todos'], 'Selecionar': ['Select', 'Seleccionar'],
    'Baixar': ['Download', 'Descargar'], 'Baixar só este': ['Download just this one', 'Descargar solo este'], 'Remover da lista': ['Remove from list', 'Quitar de la lista'],
    'Abrir no Estúdio': ['Open in the Studio', 'Abrir en el Estudio'], '✂️ Editar': ['✂️ Edit', '✂️ Editar'], '✓ baixado': ['✓ downloaded', '✓ descargado'], 'Abrir': ['Open', 'Abrir'],
    'Mostrar o arquivo na pasta downloads': ['Show the file in the folder', 'Mostrar el archivo en la carpeta'], 'Tentar de novo': ['Try again', 'Intentar de nuevo'], 'Erro': ['Error', 'Error'],
    'Nenhuma lorota convertida ainda 🎧': ['Nothing converted yet 🎧', 'Nada convertido todavía 🎧'], 'Do computador': ['From computer', 'De la computadora'],
    'Procurando no YouTube…': ['Searching YouTube…', 'Buscando en YouTube…'], 'A busca falhou': ['The search failed', 'La búsqueda falló'],
    'Tente com o nome do artista junto (ex.: “Anitta Envolver”).': ['Try adding the artist name (e.g. “Anitta Envolver”).', 'Prueba con el nombre del artista (ej.: “Anitta Envolver”).'],
    'A busca não respondeu. Confira a internet.': ["The search didn't respond. Check your internet.", 'La búsqueda no respondió. Revisa tu internet.'],
    'Link colado: já está convertendo.': ['Link pasted: converting now.', 'Enlace pegado: ya está convirtiendo.'],
    'Cole um link válido (http/https).': ['Paste a valid link (http/https).', 'Pega un enlace válido (http/https).'],
    'Servidor desligado? Abra o iniciar.bat.': ['Server off? Open the app again.', '¿Servidor apagado? Abre la app de nuevo.'],
    'Servidor desligado? Abra o app de novo.': ['Server off? Open the app again.', '¿Servidor apagado? Abre la app de nuevo.'],
    'Não deu pra salvar a opção.': ["Couldn't save the option.", 'No se pudo guardar la opción.'],
    'lendo a playlist…': ['reading the playlist…', 'leyendo la playlist…'], 'lendo a playlist do Spotify…': ['reading the Spotify playlist…', 'leyendo la playlist de Spotify…'],

    // status dos itens
    'na fila': ['queued', 'en cola'], 'baixando': ['downloading', 'descargando'], 'convertendo': ['converting', 'convirtiendo'], 'editando': ['editing', 'editando'],
    'lendo o Spotify': ['reading Spotify', 'leyendo Spotify'], 'procurando no YouTube': ['searching YouTube', 'buscando en YouTube'],
    'colocando capa do Spotify': ['adding Spotify cover', 'poniendo portada de Spotify'], 'acertando o volume': ['evening out the volume', 'ajustando el volumen'],
    'procurando a letra': ['looking for lyrics', 'buscando la letra'], 'importando': ['importing', 'importando'],
    'Esse vídeo é privado.': ['This video is private.', 'Este video es privado.'],
    'Esse conteúdo não está disponível (removido ou bloqueado na sua região).': ['This content is unavailable (removed or blocked in your region).', 'Este contenido no está disponible (eliminado o bloqueado en tu región).'],
    'Esse site ou link não é suportado.': ["This site or link isn't supported.", 'Este sitio o enlace no es compatible.'],
    'O YouTube pediu para confirmar que não é um robô. Clique em Entrar no YouTube (embaixo da caixa do link) e depois em Tentar de novo.': ['YouTube asked to confirm you are not a robot. Click Sign in to YouTube (below the link box) and then Try again.', 'YouTube pidió confirmar que no eres un robot. Haz clic en Entrar en YouTube (debajo de la caja del enlace) y luego en Intentar de nuevo.'],
    'O YouTube barrou mesmo com o login. Clique em Sair do YouTube, entre de novo e clique em Tentar de novo.': ['YouTube blocked it even with the sign-in. Click Sign out of YouTube, sign in again and click Try again.', 'YouTube bloqueó incluso con la sesión iniciada. Haz clic en Salir de YouTube, entra de nuevo y haz clic en Intentar de nuevo.'],
    'Esse vídeo é só para membros do canal. Clique em Entrar no YouTube (embaixo da caixa do link), entre com a conta que é membro e depois em Tentar de novo.': ['This video is for channel members only. Click Sign in to YouTube (below the link box), sign in with the account that is a member and then click Try again.', 'Este video es solo para miembros del canal. Haz clic en Entrar en YouTube (debajo de la caja del enlace), entra con la cuenta que es miembro y luego en Intentar de nuevo.'],
    'Esse vídeo é só para membros, e a conta que está no Lorota não tem acesso. Confira o nível de membro ou clique em Sair do YouTube e entre com a conta que é membro.': ['This video is for members only, and the account in Lorota has no access. Check the membership level or click Sign out of YouTube and sign in with the account that is a member.', 'Este video es solo para miembros, y la cuenta que está en Lorota no tiene acceso. Revisa el nivel de miembro o haz clic en Salir de YouTube y entra con la cuenta que es miembro.'],
    'Entrar no YouTube': ['Sign in to YouTube', 'Entrar en YouTube'],
    'Sair do YouTube': ['Sign out of YouTube', 'Salir de YouTube'],
    'Pronto: os downloads do YouTube agora vão com o seu login.': ['Done: YouTube downloads now use your sign-in.', 'Listo: las descargas de YouTube ahora usan tu sesión.'],
    'Você saiu do YouTube no Lorota.': ['You signed out of YouTube in Lorota.', 'Saliste de YouTube en Lorota.'],
    'Não entrou no YouTube (a janela foi fechada antes).': ['Did not sign in to YouTube (the window was closed first).', 'No entraste en YouTube (la ventana se cerró antes).'],
    'Entrar no YouTube só funciona no app (não no navegador).': ['Signing in to YouTube only works in the app (not in the browser).', 'Entrar en YouTube solo funciona en la app (no en el navegador).'],
    'Use uma conta do Google secundária: evita o YouTube pedir confirmação de robô': ['Use a secondary Google account: stops YouTube from asking for robot confirmation', 'Usa una cuenta de Google secundaria: evita que YouTube pida confirmar que no eres un robot'],

    // Estúdio (tela inicial)
    '🎛️ Estúdio': ['🎛️ Studio', '🎛️ Estudio'],
    'Cole o link: a gente converte e já abre a mesa de edição (de áudio ou de vídeo).': ['Paste a link: we convert it and open the editing desk (audio or video).', 'Pega el enlace: lo convertimos y abrimos la mesa de edición (de audio o de video).'],
    'Abrir no estúdio': ['Open in the studio', 'Abrir en el estudio'], '📂 Abrir arquivo do computador': ['📂 Open a file from your computer', '📂 Abrir archivo de la computadora'],
    'MP3, WAV, FLAC, M4A, MP4, MOV, MKV… ou arraste o arquivo para a janela.': ['MP3, WAV, FLAC, M4A, MP4, MOV, MKV… or drag the file into the window.', 'MP3, WAV, FLAC, M4A, MP4, MOV, MKV… o arrastra el archivo a la ventana.'],
    'Cole o link de uma música…': ['Paste a song link…', 'Pega el enlace de una canción…'], 'Formato no estúdio': ['Studio format', 'Formato en el estudio'],
    'Qualidade no estúdio': ['Studio quality', 'Calidad en el estudio'], 'Formato do vídeo no estúdio': ['Studio video format', 'Formato del video en el estudio'],
    'Resolução no estúdio': ['Studio resolution', 'Resolución en el estudio'], 'Ou abra uma da lista:': ['Or open one from the list:', 'O abre una de la lista:'],

    // editor
    'Editor de áudio': ['Audio editor', 'Editor de audio'], 'Editor de vídeo': ['Video editor', 'Editor de video'], 'Fechar o editor': ['Close the editor', 'Cerrar el editor'],
    'Desenhando a onda…': ['Drawing the waveform…', 'Dibujando la onda…'], 'Montando a linha do tempo…': ['Building the timeline…', 'Armando la línea de tiempo…'],
    'Não deu para ler este arquivo.': ["Couldn't read this file.", 'No se pudo leer este archivo.'], 'Carregando o vídeo…': ['Loading the video…', 'Cargando el video…'],
    'Arraste na onda para marcar um trecho · clique para escolher de onde tocar · rodinha do mouse dá zoom': ['Drag on the waveform to select a part · click to choose where to play · mouse wheel zooms', 'Arrastra en la onda para marcar un tramo · clic para elegir desde dónde reproducir · la rueda del mouse hace zoom'],
    'Arraste na linha do tempo para marcar um trecho · clique para escolher de onde tocar · rodinha do mouse dá zoom': ['Drag on the timeline to select a part · click to choose where to play · mouse wheel zooms', 'Arrastra en la línea de tiempo para marcar un tramo · clic para elegir desde dónde reproducir · la rueda del mouse hace zoom'],
    'Aproximar': ['Zoom in', 'Acercar'], 'Afastar': ['Zoom out', 'Alejar'], 'Zoom no trecho': ['Zoom to selection', 'Zoom al tramo'], 'Ver tudo': ['Show all', 'Ver todo'],
    'Tocar / pausar (espaço)': ['Play / pause (space)', 'Reproducir / pausar (espacio)'], '🎧 Ouvir como vai ficar': ['🎧 Preview the result', '🎧 Escuchar cómo quedará'],
    '🎬 Ver como vai ficar': ['🎬 Preview the result', '🎬 Ver cómo quedará'], 'Trecho': ['Selection', 'Tramo'], 'até': ['to', 'hasta'], 'Limpar': ['Clear', 'Limpiar'],
    'Início (min:seg)': ['Start (min:sec)', 'Inicio (min:seg)'], 'Fim (min:seg)': ['End (min:sec)', 'Fin (min:seg)'], 'Desmarcar o trecho': ['Clear the selection', 'Desmarcar el tramo'],
    'Corte': ['Cut', 'Corte'], 'Manter trecho': ['Keep selection', 'Mantener tramo'], 'Apagar trecho': ['Delete selection', 'Borrar tramo'],
    'Marque um trecho na onda para cortar.': ['Select a part of the waveform to cut.', 'Marca un tramo en la onda para cortar.'],
    'Entrada e saída': ['Fade in and out', 'Entrada y salida'], 'Entrada e saída (imagem e som)': ['Fade in and out (picture and sound)', 'Entrada y salida (imagen y sonido)'],
    'Volume': ['Volume', 'Volumen'], 'Normalizar (no máximo, sem estourar)': ['Normalize (as loud as possible, no clipping)', 'Normalizar (al máximo, sin saturar)'],
    'Tom, velocidade e voz': ['Pitch, speed and vocals', 'Tono, velocidad y voz'], 'Tom': ['Pitch', 'Tono'], 'Velocidade': ['Speed', 'Velocidad'],
    'Tirar a voz (karaokê)': ['Remove vocals (karaoke)', 'Quitar la voz (karaoke)'],
    'Velocidade sem mudar o tom, e tom sem mudar a velocidade. A velocidade e o karaokê dá pra ouvir agora; o tom, ao salvar.': ['Speed without changing pitch, and pitch without changing speed. You can hear speed and karaoke now; pitch after saving.', 'Velocidad sin cambiar el tono, y tono sin cambiar la velocidad. La velocidad y el karaoke se escuchan ahora; el tono, al guardar.'],
    'Em semitons (st): +1 é meio tom acima': ['In semitones (st): +1 is half a step up', 'En semitonos (st): +1 es medio tono arriba'],
    'Funciona melhor quando a voz está no meio do estéreo (a maioria das músicas)': ['Works best when vocals are in the center of the stereo image (most songs)', 'Funciona mejor cuando la voz está en el centro del estéreo (la mayoría de las canciones)'],
    'Toque de celular': ['Ringtone', 'Tono de llamada'], 'Usa o trecho marcado (até 40 s). Sem trecho: 30 s a partir de onde a agulha está.': ['Uses the selection (up to 40 s). No selection: 30 s from the playhead.', 'Usa el tramo marcado (hasta 40 s). Sin tramo: 30 s desde donde está la aguja.'],
    '📱 Fazer toque': ['📱 Make ringtone', '📱 Crear tono'], 'Fazendo…': ['Making…', 'Creando…'], 'Fazendo o GIF…': ['Making the GIF…', 'Creando el GIF…'],
    'O original não muda: a edição vira um arquivo novo, na mesma pasta.': ['The original stays untouched: the edit becomes a new file in the same folder.', 'El original no cambia: la edición se vuelve un archivo nuevo, en la misma carpeta.'],
    'Salvar cópia editada': ['Save edited copy', 'Guardar copia editada'], 'Salvando…': ['Saving…', 'Guardando…'], 'Salvar vídeo editado': ['Save edited video', 'Guardar video editado'],
    'Salvar GIF': ['Save GIF', 'Guardar GIF'], 'Salvar só o áudio (MP3)': ['Save audio only (MP3)', 'Guardar solo el audio (MP3)'],
    'Corte rápido (sem recodificar)': ['Fast cut (no re-encoding)', 'Corte rápido (sin recodificar)'], 'Tirar o som': ['Mute', 'Quitar el sonido'], 'Imagem': ['Picture', 'Imagen'],
    'Original': ['Original', 'Original'], 'Vertical': ['Vertical', 'Vertical'], 'Vertical c/ fundo': ['Vertical w/ backdrop', 'Vertical c/ fondo'], '↻ Girar 90°': ['↻ Rotate 90°', '↻ Girar 90°'],
    'Vertical é o formato de Reels, TikTok e Shorts.': ['Vertical is the format for Reels, TikTok and Shorts.', 'Vertical es el formato de Reels, TikTok y Shorts.'],
    'Vertical: corta as laterais e fica só o meio.': ['Vertical: crops the sides and keeps the middle.', 'Vertical: corta los lados y deja solo el centro.'],
    'Vertical com fundo: o vídeo inteiro no meio e ele mesmo desfocado atrás (nada é cortado).': ['Vertical with backdrop: the whole video in the middle with a blurred copy behind it (nothing is cropped).', 'Vertical con fondo: el video entero en el centro y él mismo desenfocado detrás (no se corta nada).'],
    'Quadrado, para o feed.': ['Square, for the feed.', 'Cuadrado, para el feed.'], 'Clique para tocar ou pausar': ['Click to play or pause', 'Clic para reproducir o pausar'],
    'Copia sem recodificar: na hora, mas o corte cai no quadro-chave mais próximo. Só para Manter trecho, sem outros efeitos.': ['Copies without re-encoding: instant, but the cut lands on the nearest keyframe. Only for Keep selection, with no other effects.', 'Copia sin recodificar: al instante, pero el corte cae en el fotograma clave más cercano. Solo para Mantener tramo, sin otros efectos.'],
    'GIF do trecho marcado (até 20 s), com o giro e o recorte escolhidos': ['GIF of the selection (up to 20 s), with the chosen rotation and crop', 'GIF del tramo marcado (hasta 20 s), con el giro y el recorte elegidos'],
    'Salva o som do trecho em MP3, para editar no editor de áudio': ['Saves the selection audio as MP3, to edit in the audio editor', 'Guarda el sonido del tramo en MP3, para editarlo en el editor de audio'],
    'O GIF pode ter até 20 s: marque um trecho menor.': ['A GIF can be up to 20 s: select a shorter part.', 'El GIF puede durar hasta 20 s: marca un tramo más corto.'],
    'Toque pode ter até 40 s: usei os 40 primeiros do trecho.': ['A ringtone can be up to 40 s: I used the first 40 of the selection.', 'El tono puede durar hasta 40 s: usé los primeros 40 del tramo.'],
    'Nada mudou ainda: marque um trecho ou mexa no fade, no volume, no tom ou na velocidade.': ['Nothing changed yet: select a part or adjust fade, volume, pitch or speed.', 'Nada cambió todavía: marca un tramo o ajusta el fade, el volumen, el tono o la velocidad.'],
    'Nada mudou ainda: marque um trecho ou mexa nos ajustes.': ['Nothing changed yet: select a part or adjust the settings.', 'Nada cambió todavía: marca un tramo o mueve los ajustes.'],
    'Não deu para salvar.': ["Couldn't save.", 'No se pudo guardar.'], 'Não deu para tocar este arquivo aqui.': ["Couldn't play this file here.", 'No se pudo reproducir este archivo aquí.'],
    'No estúdio vai uma música por vez. Playlists e álbuns ficam na aba Converter.': ['The studio takes one song at a time. Playlists and albums go in the Convert tab.', 'En el estudio va una canción por vez. Las playlists y álbumes quedan en la pestaña Convertir.'],
    'Para tirar a voz a música precisa ser estéreo (esta é mono).': ['To remove vocals the song must be stereo (this one is mono).', 'Para quitar la voz la canción debe ser estéreo (esta es mono).'],

    // DJ: preparar set
    'Preparar set': ['Set prep', 'Preparar set'], 'Testar mix': ['Test mix', 'Probar mezcla'], 'Modo do DJ': ['DJ mode', 'Modo DJ'],
    'Monte o set, marque as músicas e mande pro pendrive na ordem certa.': ['Build the set, mark the tracks and send them to a USB drive in the right order.', 'Arma el set, marca las canciones y mándalas al pendrive en el orden correcto.'],
    'Dois decks com SYNC, loops, cues e efeitos para ouvir as passagens antes da festa.': ['Two decks with SYNC, loops, cues and effects to hear the transitions before the party.', 'Dos decks con SYNC, loops, cues y efectos para escuchar las transiciones antes de la fiesta.'],
    'Sets': ['Sets', 'Sets'], '+ Novo': ['+ New', '+ Nuevo'], 'Novo set': ['New set', 'Nuevo set'],
    'Arraste músicas da biblioteca para o set, ou para um set desta lista.': ['Drag tracks from the library into the set, or onto a set in this list.', 'Arrastra canciones de la biblioteca al set, o a un set de esta lista.'],
    '✨ Sugerir ordem': ['✨ Suggest order', '✨ Sugerir orden'], '🎧 Testar passagem': ['🎧 Test transition', '🎧 Probar transición'], 'Mandar pro pendrive': ['Send to USB drive', 'Mandar al pendrive'],
    'músicas': ['tracks', 'canciones'], 'música': ['track', 'canción'], 'de set': ['of set', 'de set'], 'passagem com tom que choca': ['transition with clashing keys', 'transición con tonos que chocan'],
    'passagens com tom que choca': ['transitions with clashing keys', 'transiciones con tonos que chocan'], 'tons combinando': ['keys match', 'tonos combinados'],
    'Apagar o set': ['Delete the set', 'Borrar el set'], 'Nome do set': ['Set name', 'Nombre del set'],
    'Reorganiza para as músicas combinarem em tom, BPM e energia (a primeira fica no lugar)': ['Reorders tracks to match key, BPM and energy (the first stays put)', 'Reordena para que las canciones combinen en tono, BPM y energía (la primera queda en su lugar)'],
    'Abre a música escolhida e a próxima nos decks para ouvir a passagem': ['Loads the selected track and the next one on the decks to hear the transition', 'Abre la canción elegida y la siguiente en los decks para escuchar la transición'],
    'Arraste para mudar a ordem': ['Drag to reorder', 'Arrastra para cambiar el orden'], 'Tirar do set': ['Remove from set', 'Quitar del set'],
    'Biblioteca': ['Library', 'Biblioteca'], '📂 Músicas': ['📂 Tracks', '📂 Canciones'], '🗂️ Pasta inteira': ['🗂️ Whole folder', '🗂️ Carpeta entera'],
    'Recentes': ['Recent', 'Recientes'], 'Nome': ['Name', 'Nombre'], 'Energia': ['Energy', 'Energía'], 'Nota': ['Rating', 'Nota'],
    'Combina com a escolhida': ['Matches selected', 'Combina con la elegida'], 'Fora do set': ['Not in set', 'Fuera del set'], 'Tudo analisado ✓': ['All analyzed ✓', 'Todo analizado ✓'],
    'Descobre BPM, tom e energia das músicas que ainda não têm': ['Finds BPM, key and energy for tracks that lack them', 'Detecta BPM, tono y energía de las canciones que aún no los tienen'],
    'Escolher músicas do computador': ['Pick tracks from your computer', 'Elegir canciones de la computadora'],
    'Trazer todas as músicas de uma pasta (e subpastas)': ['Bring every track from a folder (and subfolders)', 'Traer todas las canciones de una carpeta (y subcarpetas)'],
    'ou cole um link (música, playlist, álbum)…': ['or paste a link (track, playlist, album)…', 'o pega un enlace (canción, playlist, álbum)…'],
    'Buscar nome, artista, tom (8A)…': ['Search name, artist, key (8A)…', 'Buscar nombre, artista, tono (8A)…'], 'Buscar na biblioteca': ['Search the library', 'Buscar en la biblioteca'],
    'Ordenar': ['Sort', 'Ordenar'], 'Mostra só as que combinam (tom vizinho e BPM parecido) com a música escolhida': ['Shows only tracks that match the selected one (neighbor key, similar BPM)', 'Muestra solo las que combinan (tono vecino y BPM parecido) con la canción elegida'],
    'Esconde as que já estão no set': ['Hides tracks already in the set', 'Oculta las que ya están en el set'], 'Pôr no fim do set': ['Add to the end of the set', 'Poner al final del set'],
    'Já está no set': ['Already in the set', 'Ya está en el set'], 'Essa música já está no set.': ['That track is already in the set.', 'Esa canción ya está en el set.'],
    'Cues: clique num botão vazio (ou tecle 1 a 8) para marcar o ponto onde a música está; clique de novo para pular até ele. Dois cliques renomeiam, botão direito apaga. Vão pro Rekordbox e pro Serato.': ['Cues: click an empty button (or press 1 to 8) to mark where the track is; click again to jump to it. Double-click renames, right-click deletes. They go to Rekordbox and Serato.', 'Cues: haz clic en un botón vacío (o teclea 1 a 8) para marcar el punto donde está la canción; clic de nuevo para saltar a él. Doble clic renombra, clic derecho borra. Van a Rekordbox y Serato.'],
    'Cor': ['Color', 'Color'], 'Comentário': ['Comment', 'Comentario'], 'ex.: abre a pista, vocal forte…': ['e.g. floor opener, strong vocal…', 'ej.: abre la pista, voz fuerte…'],
    'Metade': ['Half', 'Mitad'], 'Dobro': ['Double', 'Doble'], 'Metade do BPM': ['Half the BPM', 'Mitad del BPM'], 'Dobro do BPM': ['Double the BPM', 'Doble del BPM'],
    'Ordem sugerida: tons vizinhos, BPM próximo e energia subindo. Arraste para ajustar.': ['Suggested order: neighbor keys, close BPM and rising energy. Drag to adjust.', 'Orden sugerido: tonos vecinos, BPM cercano y energía subiendo. Arrastra para ajustar.'],
    'Ordem anterior de volta': ['Previous order restored', 'Orden anterior restaurado'], 'Não deu para salvar o set.': ["Couldn't save the set.", 'No se pudo guardar el set.'],
    'Algumas músicas ainda não foram analisadas: clique em “Analisar” para a sugestão ficar melhor.': ['Some tracks are not analyzed yet: click “Analyze” for a better suggestion.', 'Algunas canciones aún no fueron analizadas: haz clic en “Analizar” para una mejor sugerencia.'],
    'Pause os decks antes de carregar a passagem.': ['Pause the decks before loading the transition.', 'Pausa los decks antes de cargar la transición.'],
    'Procurando músicas na pasta…': ['Looking for tracks in the folder…', 'Buscando canciones en la carpeta…'],
    // pendrive
    'As músicas são copiadas na ordem do set, com o número na frente (01, 02…), que é como os CDJs e players mostram.': ['Tracks are copied in set order, numbered in front (01, 02…), which is how CDJs and players list them.', 'Las canciones se copian en el orden del set, con el número delante (01, 02…), que es como las muestran los CDJ y reproductores.'],
    '↻ Procurar de novo': ['↻ Scan again', '↻ Buscar de nuevo'], '📁 Escolher outra pasta…': ['📁 Choose another folder…', '📁 Elegir otra carpeta…'], 'Pasta de destino': ['Destination folder', 'Carpeta de destino'],
    'Sets que vão': ['Sets to copy', 'Sets que van'], 'Nome da pasta no pendrive': ['Folder name on the drive', 'Nombre de la carpeta en el pendrive'], 'Numerar na ordem do set': ['Number in set order', 'Numerar en el orden del set'],
    '01 - Artista - Música.mp3, 02 - …': ['01 - Artist - Track.mp3, 02 - …', '01 - Artista - Canción.mp3, 02 - …'],
    'Gravar BPM, tom, nota e cues nas músicas': ['Write BPM, key, rating and cues into the files', 'Grabar BPM, tono, nota y cues en las canciones'],
    'O Rekordbox, o Serato e o Traktor leem direto do arquivo (as originais não mudam)': ['Rekordbox, Serato and Traktor read them from the file (originals stay untouched)', 'Rekordbox, Serato y Traktor los leen del archivo (los originales no cambian)'],
    'Arquivo para o Rekordbox (rekordbox.xml)': ['Rekordbox file (rekordbox.xml)', 'Archivo para Rekordbox (rekordbox.xml)'],
    'Traz os sets com cues e grade de batidas para exportar no formato dos CDJs': ['Brings the sets with cues and beat grid to export in CDJ format', 'Trae los sets con cues y grilla de beats para exportar en el formato de los CDJ'],
    'Playlist .m3u8 em cada pasta': ['.m3u8 playlist in each folder', 'Playlist .m3u8 en cada carpeta'], 'Para players, VirtualDJ e celular': ['For players, VirtualDJ and phones', 'Para reproductores, VirtualDJ y celular'],
    'Cancelar': ['Cancel', 'Cancelar'], 'Copiar': ['Copy', 'Copiar'], 'Copiando…': ['Copying…', 'Copiando…'], 'Não tire o pendrive até terminar.': ["Don't remove the drive until it's done.", 'No saques el pendrive hasta que termine.'],
    'Pronto!': ['Done!', '¡Listo!'], '📁 Abrir pasta': ['📁 Open folder', '📁 Abrir carpeta'], 'Set no pendrive!': ['Set on the drive!', '¡Set en el pendrive!'], 'Set copiado!': ['Set copied!', '¡Set copiado!'],
    'ex.: E:\\': ['e.g. E:\\', 'ej.: E:\\'], 'Nenhum pendrive conectado. Conecte um e clique em Procurar de novo, ou escolha uma pasta.': ['No USB drive connected. Plug one in and click Scan again, or choose a folder.', 'Ningún pendrive conectado. Conecta uno y haz clic en Buscar de nuevo, o elige una carpeta.'],
    'Tire o pendrive com segurança': ['Eject the drive safely', 'Expulsa el pendrive con seguridad'], 'No CDJ/XDJ ou controladora:': ['On a CDJ/XDJ or controller:', 'En el CDJ/XDJ o controladora:'],
    'No Rekordbox:': ['In Rekordbox:', 'En Rekordbox:'], 'No Serato:': ['In Serato:', 'En Serato:'],
    // DJ: testar mix
    'Mixer': ['Mixer', 'Mixer'], 'Crossfader': ['Crossfader', 'Crossfader'], 'Master': ['Master', 'Master'], '⏺ Gravar mix': ['⏺ Record mix', '⏺ Grabar mezcla'],
    'O mix gravado vai para a pasta e para a lista, em MP3.': ['The recorded mix goes to the folder and the list, as MP3.', 'La mezcla grabada va a la carpeta y a la lista, en MP3.'],
    '🎧 Biblioteca': ['🎧 Library', '🎧 Biblioteca'], '📂 Do computador': ['📂 From computer', '📂 De la computadora'], 'Trazer': ['Add', 'Traer'],
    'Arraste uma música para um deck (ou clique em A / B). Os links colados aqui viram MP3 320 e aparecem também na aba Converter.': ['Drag a track onto a deck (or click A / B). Links pasted here become MP3 320 and also show in the Convert tab.', 'Arrastra una canción a un deck (o haz clic en A / B). Los enlaces pegados aquí se vuelven MP3 320 y aparecen también en la pestaña Convertir.'],
    'Deck A vazio': ['Deck A empty', 'Deck A vacío'], 'Deck B vazio': ['Deck B empty', 'Deck B vacío'],
    'Arraste uma música da biblioteca ou clique em A nela': ['Drag a track from the library or click its A', 'Arrastra una canción de la biblioteca o haz clic en su A'],
    'Arraste uma música da biblioteca ou clique em B nela': ['Drag a track from the library or click its B', 'Arrastra una canción de la biblioteca o haz clic en su B'],
    'Loop': ['Loop', 'Loop'], 'Cues': ['Cues', 'Cues'], 'Agudo': ['High', 'Agudo'], 'Médio': ['Mid', 'Medio'], 'Grave': ['Low', 'Grave'], 'Filtro': ['Filter', 'Filtro'],
    'Eco': ['Echo', 'Eco'], 'Reverb': ['Reverb', 'Reverb'], 'Flanger': ['Flanger', 'Flanger'],
    'Volume do deck A': ['Deck A volume', 'Volumen del deck A'], 'Volume do deck B': ['Deck B volume', 'Volumen del deck B'], 'Dois cliques: volta ao meio': ['Double-click: back to center', 'Doble clic: vuelve al centro'],
    'Grava tudo o que sai do mixer e salva em MP3': ['Records everything out of the mixer and saves it as MP3', 'Graba todo lo que sale del mixer y lo guarda en MP3'],
    'Buscar música…': ['Search track…', 'Buscar canción…'], 'Adicionar músicas que já estão no computador': ['Add tracks already on your computer', 'Agregar canciones que ya están en la computadora'],
    'Descobre o BPM das músicas que ainda não têm': ['Finds the BPM of tracks that lack it', 'Detecta el BPM de las canciones que aún no lo tienen'],
    'Cole um link (música, playlist ou álbum) para trazer pro DJ…': ['Paste a link (track, playlist or album) to bring into the DJ…', 'Pega un enlace (canción, playlist o álbum) para traer al DJ…'],
    'Tocar no deck A': ['Play on deck A', 'Reproducir en el deck A'], 'Tocar no deck B': ['Play on deck B', 'Reproducir en el deck B'],
    'Arraste para os lados para mexer na música': ['Drag sideways to move through the track', 'Arrastra a los lados para moverte en la canción'], 'Clique para ir até esse ponto': ['Click to jump to that point', 'Clic para ir a ese punto'],
    'Parado: marca o ponto (segure para ouvir). Tocando: volta para ele': ['Stopped: sets the point (hold to listen). Playing: returns to it', 'Parado: marca el punto (mantén para escuchar). Reproduciendo: vuelve a él'],
    'Tocar / pausar': ['Play / pause', 'Reproducir / pausar'], 'Acerta o tempo e a batida com o outro deck': ['Matches tempo and beat with the other deck', 'Ajusta el tempo y el beat con el otro deck'],
    'Toque no ritmo da música para acertar o BPM': ['Tap along to the beat to set the BPM', 'Toca al ritmo de la canción para ajustar el BPM'], 'Segure para atrasar um pouquinho': ['Hold to slow down a little', 'Mantén para atrasar un poquito'],
    'Segure para adiantar um pouquinho': ['Hold to speed up a little', 'Mantén para adelantar un poquito'], 'Tempo (dois cliques: volta ao normal)': ['Tempo (double-click: reset)', 'Tempo (doble clic: vuelve a lo normal)'],
    'Tempo do deck A': ['Deck A tempo', 'Tempo del deck A'], 'Tempo do deck B': ['Deck B tempo', 'Tempo del deck B'], 'Faixa do controle de tempo': ['Tempo range', 'Rango del control de tempo'],
    'Trava o tom: muda o tempo sem deixar a voz fina ou grossa': ['Key lock: changes tempo without making vocals higher or lower', 'Traba el tono: cambia el tempo sin que la voz quede aguda o grave'],
    'Loop de meia batida': ['Half-beat loop', 'Loop de medio beat'], 'Loop de 1 batida': ['1-beat loop', 'Loop de 1 beat'], 'Loop de 2 batidas': ['2-beat loop', 'Loop de 2 beats'],
    'Loop de 4 batidas': ['4-beat loop', 'Loop de 4 beats'], 'Loop de 8 batidas': ['8-beat loop', 'Loop de 8 beats'], 'Loop de 16 batidas': ['16-beat loop', 'Loop de 16 beats'], 'Sair do loop': ['Exit loop', 'Salir del loop'],
    'Clique: marca ou pula. Botão direito (ou Shift+clique): apaga': ['Click: set or jump. Right-click (or Shift+click): delete', 'Clic: marca o salta. Clic derecho (o Shift+clic): borra'],
    'Dois cliques: volta ao normal. No mínimo, corta tudo (kill)': ['Double-click: reset. All the way down kills it', 'Doble clic: vuelve a lo normal. Al mínimo, corta todo (kill)'],
    'Esquerda abafa, direita afina. Dois cliques: desliga': ['Left muffles, right thins. Double-click: off', 'Izquierda apaga, derecha afina. Doble clic: apaga'],
    'Eco no tempo da música (3/4 de batida). Desligou, o rastro continua': ['Echo in time with the track (3/4 beat). The tail keeps going after you turn it off', 'Eco al tempo de la canción (3/4 de beat). Al apagarlo, la cola sigue'],
    'Ambiente de salão': ['Hall ambience', 'Ambiente de salón'], 'Som de avião passando': ['Jet plane sweep', 'Sonido de avión pasando'], 'Picota o som no ritmo (1/4 de batida)': ['Chops the sound to the beat (1/4 beat)', 'Corta el sonido al ritmo (1/4 de beat)'],
    'Quantidade do efeito': ['Effect amount', 'Cantidad del efecto'], 'Carregue músicas nos dois decks para sincronizar.': ['Load tracks on both decks to sync.', 'Carga canciones en los dos decks para sincronizar.'],
    'Esta música ainda não tem BPM. Use o TAP para marcar no ritmo.': ["This track has no BPM yet. Use TAP to tap along.", 'Esta canción aún no tiene BPM. Usa TAP para marcarlo al ritmo.'],
    'Os dois decks precisam ter BPM. Use o TAP para marcar no ritmo.': ['Both decks need a BPM. Use TAP to tap along.', 'Los dos decks necesitan BPM. Usa TAP para marcarlo al ritmo.'],
    'Gravando tudo o que sai do mixer': ['Recording everything out of the mixer', 'Grabando todo lo que sale del mixer'], 'Salvando o mix em MP3…': ['Saving the mix as MP3…', 'Guardando la mezcla en MP3…'],
    'Esta janela não consegue gravar áudio.': ["This window can't record audio.", 'Esta ventana no puede grabar audio.'], 'BPMs analisados': ['BPMs analyzed', 'BPM analizados'],
    'No DJ entram só músicas (vídeos vão para o Estúdio).': ['Only songs go in the DJ (videos go to the Studio).', 'En el DJ entran solo canciones (los videos van al Estudio).'],
    'Convertendo em MP3 320. A música aparece na biblioteca quando ficar pronta.': ['Converting to MP3 320. The track shows in the library when ready.', 'Convirtiendo a MP3 320. La canción aparece en la biblioteca cuando esté lista.'],
    'Convertendo em MP3 320. Aparece aqui quando ficar pronta.': ['Converting to MP3 320. It shows here when ready.', 'Convirtiendo a MP3 320. Aparece aquí cuando esté lista.'],

    // Apoie
    '💜 Apoie o projeto': ['💜 Support the project', '💜 Apoya el proyecto'],
    'O Lorota Converter é grátis e sem anúncios. Se ele te ajudou, um Pix de qualquer valor ajuda a manter o projeto vivo 💜': ['Lorota Converter is free and ad-free. If it helped you, a Pix of any amount helps keep the project alive 💜', 'Lorota Converter es gratis y sin anuncios. Si te ayudó, un Pix de cualquier valor ayuda a mantener vivo el proyecto 💜'],
    'Outro valor': ['Other amount', 'Otro valor'], 'Abra o app do seu banco e escolha': ['Open your bank app and choose', 'Abre la app de tu banco y elige'],
    'Pix → Ler QR Code': ['Pix → Scan QR Code', 'Pix → Leer código QR'], '(ou': ['(or', '(o'], 'Confira o nome:': ['Check the name:', 'Revisa el nombre:'],
    'Confirme. Valeu demais! 🙌': ['Confirm. Thanks a lot! 🙌', 'Confirma. ¡Muchas gracias! 🙌'], 'Copiar Pix copia e cola': ['Copy Pix code', 'Copiar código Pix'],
    'Valor do apoio': ['Support amount', 'Valor del apoyo'], 'QR Code do Pix': ['Pix QR Code', 'Código QR de Pix'],

    // novidades e problema
    'O que chegou nesta versão do Lorota:': ['New in this version of Lorota:', 'Lo nuevo en esta versión de Lorota:'], 'Bora!': ["Let's go!", '¡Vamos!'],
    '🔑 Entrar no YouTube.': ['🔑 Sign in to YouTube.', '🔑 Entrar en YouTube.'],
    'Se ele pedir para confirmar que você não é um robô, entre com a sua conta pelo botão ao lado de Opções.': ['If it asks you to confirm you are not a robot, sign in with your account using the button next to Options.', 'Si te pide confirmar que no eres un robot, entra con tu cuenta con el botón al lado de Opciones.'],
    '🎧 Vídeos para membros.': ['🎧 Members-only videos.', '🎧 Videos para miembros.'],
    'Com a conta que é membro do canal, dá para converter o que ela já pode assistir.': ['With the account that is a channel member, you can convert what it can already watch.', 'Con la cuenta que es miembro del canal, puedes convertir lo que ya puede ver.'],
    '▶️ Play do Estúdio de volta.': ['▶️ Studio play is back.', '▶️ Vuelve el play del Estudio.'],
    'Tocar, pausar e ouvir o corte funcionam de novo, em vídeo e em música.': ['Play, pause and previewing the cut work again, for video and music.', 'Reproducir, pausar y escuchar el corte funcionan de nuevo, en video y en música.'],
    '⏳ Pausa automática.': ['⏳ Automatic pause.', '⏳ Pausa automática.'],
    'Se o site pedir uma pausa, a fila espera e tenta de novo sozinha.': ['If the site asks for a break, the queue waits and retries on its own.', 'Si el sitio pide una pausa, la cola espera y reintenta sola.'],
    'O site pediu uma pausa (muitos pedidos seguidos). Espere um pouco e clique em Tentar de novo.': ['The site asked for a break (too many requests). Wait a bit and click Try again.', 'El sitio pidió una pausa (demasiados pedidos). Espera un poco y haz clic en Intentar de nuevo.'],
    '🛒 Links do Beatport.': ['🛒 Beatport links.', '🛒 Enlaces de Beatport.'],
    'Cole o link da música e escolha a versão certa na busca.': ['Paste the track link and pick the right version from the search.', 'Pega el enlace de la canción y elige la versión correcta en la búsqueda.'],
    'O link do Beatport não diz o artista. Se não achou a certa, digite artista e música.': ['The Beatport link does not say the artist. If the right one is missing, type artist and track.', 'El enlace de Beatport no dice el artista. Si no aparece la correcta, escribe artista y canción.'],
    'Do Beatport funcionam links de música e de lançamento. Em charts e playlists, cole o link de cada música.': ['Beatport track and release links work. For charts and playlists, paste the link of each track.', 'De Beatport funcionan enlaces de canción y de lanzamiento. En charts y playlists, pega el enlace de cada canción.'],
    'Links do Beatport funcionam na aba Converter: cole lá e escolha a música.': ['Beatport links work in the Convert tab: paste it there and pick the track.', 'Los enlaces de Beatport funcionan en la pestaña Convertir: pégalo allí y elige la canción.'],
    '🎧 DJ: Preparar set.': ['🎧 DJ: Set prep.', '🎧 DJ: Preparar set.'],
    'Monte sets em ordem, veja tom (Camelot), BPM e energia, marque cues e mande pro pendrive numerado, com rekordbox.xml e etiquetas do Serato.': ['Build ordered sets, see key (Camelot), BPM and energy, mark cues and send them to a USB drive numbered, with rekordbox.xml and Serato tags.', 'Arma sets en orden, mira tono (Camelot), BPM y energía, marca cues y mándalos al pendrive numerados, con rekordbox.xml y etiquetas de Serato.'],
    '🎚️ Efeitos nos decks.': ['🎚️ Deck effects.', '🎚️ Efectos en los decks.'], 'Eco no tempo, reverb, flanger e corte no Testar mix.': ['Beat-synced echo, reverb, flanger and gate in Test mix.', 'Eco al tempo, reverb, flanger y corte en Probar mezcla.'],
    '🔎 Busca pelo nome.': ['🔎 Search by name.', '🔎 Búsqueda por nombre.'], 'Não tem o link? Digite o nome da música e escolha.': ["No link? Type the song name and pick one.", '¿No tienes el enlace? Escribe el nombre de la canción y elige.'],
    '📁 Playlist organizada.': ['📁 Tidy playlists.', '📁 Playlist ordenada.'], 'Pasta com o nome da playlist, músicas numeradas, letra dentro do arquivo e sem repetidas.': ['A folder named after the playlist, numbered tracks, lyrics inside the file and no duplicates.', 'Carpeta con el nombre de la playlist, canciones numeradas, letra dentro del archivo y sin repetidas.'],
    '🎼 FLAC e M4A': ['🎼 FLAC and M4A', '🎼 FLAC y M4A'], ', e volume igual em todas as músicas.': [', plus the same volume for every song.', ', y mismo volumen en todas las canciones.'],
    '🎤 Estúdio.': ['🎤 Studio.', '🎤 Estudio.'], 'Tirar a voz (karaokê), mudar tom e velocidade, toque de celular, GIF e vídeo vertical com fundo.': ['Remove vocals (karaoke), change pitch and speed, ringtones, GIFs and vertical video with a backdrop.', 'Quitar la voz (karaoke), cambiar tono y velocidad, tono de llamada, GIF y video vertical con fondo.'],
    '🌗 Tema claro, inglês e espanhol': ['🌗 Light theme, English and Spanish', '🌗 Tema claro, inglés y español'], ', atalhos de teclado, histórico com números e aviso quando a playlist termina.': [', keyboard shortcuts, history with stats and a notification when the playlist finishes.', ', atajos de teclado, historial con números y aviso cuando termina la playlist.'],
    '🪟 Abrir junto com o Windows': ['🪟 Start with Windows', '🪟 Abrir al iniciar Windows'], ', quietinho perto do relógio.': [', quietly next to the clock.', ', tranquilo junto al reloj.'],
    'Abrindo o GitHub: escreva o que aconteceu e clique em Submit.': ['Opening GitHub: describe what happened and click Submit.', 'Abriendo GitHub: escribe lo que pasó y haz clic en Submit.'],

    // outros
    '📂 Solte para abrir no Lorota': ['📂 Drop to open in Lorota', '📂 Suelta para abrir en Lorota'], 'Músicas e vídeos do computador': ['Songs and videos from your computer', 'Canciones y videos de la computadora'],
    'Instalando a nova versão… o Lorota abre de novo sozinho em instantes.': ['Installing the new version… Lorota will reopen on its own in a moment.', 'Instalando la nueva versión… Lorota se abrirá solo en un instante.'],
    'Não deu para atualizar agora. Tente de novo mais tarde.': ["Couldn't update now. Try again later.", 'No se pudo actualizar ahora. Intenta más tarde.'],
    'Pronto: o Lorota abre junto com o Windows, perto do relógio.': ['Done: Lorota starts with Windows, next to the clock.', 'Listo: Lorota abre al iniciar Windows, junto al reloj.'],
    'O Lorota não abre mais junto com o Windows.': ["Lorota won't start with Windows anymore.", 'Lorota ya no abre al iniciar Windows.'],
    'Só funciona no app instalado no Windows.': ['Only works in the app installed on Windows.', 'Solo funciona en la app instalada en Windows.'],
  };

  // textos com números ou nomes no meio
  const P = [
    [/^(baixando|convertendo|editando) · (\d+(?:\.\d+)?)%$/, (m, i) => `${tr1(m[1], i)} · ${m[2]}%`],
    [/^(.+)…$/, (m, i) => { const t = D[m[1]]; return t ? t[i] + '…' : null; }],
    [/^Remover \((\d+)\)$/, (m, i) => [`Remove (${m[1]})`, `Quitar (${m[1]})`][i]],
    [/^Baixar (\d+) selecionados?$/, (m, i) => [`Download ${m[1]} selected`, `Descargar ${m[1]} seleccionado${m[1] === '1' ? '' : 's'}`][i]],
    [/^Baixar tudo \((\d+)\)$/, (m, i) => [`Download all (${m[1]})`, `Descargar todo (${m[1]})`][i]],
    [/^Analisar \((\d+)\)$/, (m, i) => [`Analyze (${m[1]})`, `Analizar (${m[1]})`][i]],
    [/^Analisar BPMs \((\d+)\)$/, (m, i) => [`Analyze BPMs (${m[1]})`, `Analizar BPM (${m[1]})`][i]],
    [/^(\d+) músicas? · (.+)$/, (m, i) => [`${m[1]} track${m[1] === '1' ? '' : 's'} · ${m[2]}`, `${m[1]} canci${m[1] === '1' ? 'ón' : 'ones'} · ${m[2]}`][i]],
    [/^Vai ocupar ~(.+)$/, (m, i) => [`Will take ~${m[1]}`, `Ocupará ~${m[1]}`][i]],
    [/^(.+) livres de (.+) · (.+) · (disco|pendrive)$/, (m, i) => [`${m[1]} free of ${m[2]} · ${m[3]} · ${m[4] === 'disco' ? 'disk' : 'USB drive'}`, `${m[1]} libres de ${m[2]} · ${m[3]} · ${m[4] === 'disco' ? 'disco' : 'pendrive'}`][i]],
    [/^Energia (\d+)$/, (m, i) => [`Energy ${m[1]}`, `Energía ${m[1]}`][i]],
    [/^Do computador · (.+)$/, (m, i) => [`From computer · ${m[1]}`, `De la computadora · ${m[1]}`][i]],
    [/^Desde (.+?)\. Os arquivos não mudam: aqui é só o registro\.$/, (m, i) => [`Since ${m[1]}. Files don't change: this is just the log.`, `Desde ${m[1]}. Los archivos no cambian: aquí es solo el registro.`][i]],
    [/^Salvo: (.+)$/, (m, i) => [`Saved: ${m[1]}`, `Guardado: ${m[1]}`][i]],
    [/^✓ Salvo: $/, (m, i) => ['✓ Saved: ', '✓ Guardado: '][i]],
    [/^Mix salvo: (.+)$/, (m, i) => [`Mix saved: ${m[1]}`, `Mezcla guardada: ${m[1]}`][i]],
    [/^Cópia editada salva: (.+)$/, (m, i) => [`Edited copy saved: ${m[1]}`, `Copia editada guardada: ${m[1]}`][i]],
    [/^Carregando no deck (A|B)…$/, (m, i) => [`Loading on deck ${m[1]}…`, `Cargando en el deck ${m[1]}…`][i]],
    [/^Pause o deck (A|B) antes de trocar a música\.$/, (m, i) => [`Pause deck ${m[1]} before changing the track.`, `Pausa el deck ${m[1]} antes de cambiar la canción.`][i]],
    [/^Deck (A|B): não deu para tocar este arquivo\.$/, (m, i) => [`Deck ${m[1]}: couldn't play this file.`, `Deck ${m[1]}: no se pudo reproducir este archivo.`][i]],
    [/^Continue tocando no ritmo… \((\d)\/4\)$/, (m, i) => [`Keep tapping to the beat… (${m[1]}/4)`, `Sigue tocando al ritmo… (${m[1]}/4)`][i]],
    [/^Enviando o arquivo… (\d+)%$/, (m, i) => [`Uploading the file… ${m[1]}%`, `Subiendo el archivo… ${m[1]}%`][i]],
    [/^Salvando o (vídeo|áudio)… (\d+)%$/, (m, i) => [`Saving the ${m[1] === 'vídeo' ? 'video' : 'audio'}… ${m[2]}%`, `Guardando el ${m[1] === 'vídeo' ? 'video' : 'audio'}… ${m[2]}%`][i]],
    [/^Você já tem “(.+)”\. Pulei\. \(Cole de novo para baixar outra vez\.\)$/, (m, i) => [`You already have “${m[1]}”. Skipped. (Paste again to download it anyway.)`, `Ya tienes “${m[1]}”. Lo salté. (Pega de nuevo para descargarlo otra vez.)`][i]],
    [/^(Playlist|Álbum) “(.+)”: (\d+) músicas? na lista(?: \((\d+) repetidas? puladas?\))?$/, (m, i) => {
      const k = m[1] === 'Álbum' ? ['Album', 'Álbum'][i] : 'Playlist';
      const sk = m[4] ? [` (${m[4]} duplicate${m[4] === '1' ? '' : 's'} skipped)`, ` (${m[4]} repetida${m[4] === '1' ? '' : 's'} saltada${m[4] === '1' ? '' : 's'})`][i] : '';
      return [`${k} “${m[2]}”: ${m[3]} track${m[3] === '1' ? '' : 's'} added${sk}`, `${k} “${m[2]}”: ${m[3]} canci${m[3] === '1' ? 'ón' : 'ones'} en la lista${sk}`][i];
    }],
    [/^Procurando “(.+)”…$/, (m, i) => [`Searching “${m[1]}”…`, `Buscando “${m[1]}”…`][i]],
    [/^Resultados para “(.+)”: clique em Converter$/, (m, i) => [`Results for “${m[1]}”: click Convert`, `Resultados para “${m[1]}”: haz clic en Convertir`][i]],
    [/^Nada encontrado para “(.+)”$/, (m, i) => [`Nothing found for “${m[1]}”`, `No se encontró nada para “${m[1]}”`][i]],
    [/^“(.+)” no deck A e “(.+)” no deck B\. Use o SYNC e o crossfader\.$/, (m, i) => [`“${m[1]}” on deck A and “${m[2]}” on deck B. Use SYNC and the crossfader.`, `“${m[1]}” en el deck A y “${m[2]}” en el deck B. Usa el SYNC y el crossfader.`][i]],
    [/^✨ Saiu a versão (.+) do Lorota! Clique em “Atualizar” lá em cima\.$/, (m, i) => [`✨ Lorota ${m[1]} is out! Click “Update” at the top.`, `✨ ¡Salió la versión ${m[1]} de Lorota! Haz clic en “Actualizar” arriba.`][i]],
    [/^Os próximos arquivos vão para (.+)$/, (m, i) => [`Next files go to ${m[1]}`, `Los próximos archivos van a ${m[1]}`][i]],
    [/^(.+) \(clique para abrir\)$/, (m, i) => [`${m[1]} (click to open)`, `${m[1]} (clic para abrir)`][i]],
    [/^(YouTube|O site) pediu pausa, tentando de novo em (\d+ min|\d+s)$/, (m, i) => { const n = m[1] === 'YouTube' ? m[1] : ['The site', 'El sitio'][i]; return [`${n} asked for a break, retrying in ${m[2]}`, `${n} pidió una pausa, reintentando en ${m[2]}`][i]; }],
    [/^Novidades da v$/, (m, i) => ["What's new in v", 'Novedades de la v'][i]],
    [/^Tudo pronto: (\d+) arquivos?$/, (m, i) => [`All done: ${m[1]} file${m[1] === '1' ? '' : 's'}`, `Todo listo: ${m[1]} archivo${m[1] === '1' ? '' : 's'}`][i]],
  ];

  // a mesma palavra muda de sentido conforme o lugar
  const CTX = [['#tabDJ', { 'Tom': ['Key', 'Tono'], 'Corte': ['Gate', 'Corte'] }]];

  const ORIG = new WeakMap();   // nó de texto -> texto em PT
  const ORIGA = new WeakMap();  // elemento -> { atributo: texto em PT }
  const ATTRS = ['placeholder', 'title', 'aria-label'];
  let idx = -1;                 // -1 = português; 0 = inglês; 1 = espanhol
  function tr1(pt, i) { const t = D[pt]; return t ? t[i] : pt; }
  function tr(pt, el) {
    const core = pt.trim();
    if (!core || idx < 0) return null;
    let t = D[core];
    for (const [sel, map] of CTX) if (map[core] && el?.closest?.(sel)) t = map[core];
    let out = t ? t[idx] : null;
    if (out == null) {
      for (const [re, fn] of P) { const m = core.match(re); if (m) { out = fn(m, idx); if (out != null) break; } }
    }
    if (out == null) return null;
    return pt.replace(core, () => out);  // mantém os espaços em volta
  }
  const skip = el => !el || el.closest('script, style, textarea, [data-no-tr], #prLib .pl-t, #list .ttl');
  function doText(n) {
    if (skip(n.parentElement)) return;
    const cur = n.nodeValue;
    let pt = ORIG.get(n);
    if (pt == null || (cur !== pt && cur !== n.__tr)) { pt = cur; ORIG.set(n, pt); }  // o app escreveu um texto novo
    const out = idx < 0 ? pt : (tr(pt, n.parentElement) ?? pt);
    n.__tr = out;
    if (cur !== out) n.nodeValue = out;
  }
  function doAttrs(el) {
    if (skip(el)) return;
    let o = ORIGA.get(el);
    for (const a of ATTRS) {
      if (!el.hasAttribute(a)) continue;
      const cur = el.getAttribute(a);
      o ??= {}; const tk = '__tr_' + a;
      if (o[a] == null || (cur !== o[a] && cur !== el[tk])) o[a] = cur;
      const out = idx < 0 ? o[a] : (tr(o[a], el) ?? o[a]);
      el[tk] = out;
      if (cur !== out) el.setAttribute(a, out);
    }
    if (o) ORIGA.set(el, o);
  }
  function walk(root) {
    if (root.nodeType === 3) return doText(root);
    if (root.nodeType !== 1) return;
    doAttrs(root);
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    let n;
    while ((n = w.nextNode())) n.nodeType === 3 ? doText(n) : doAttrs(n);
  }
  const mo = new MutationObserver(recs => {
    for (const r of recs) {
      if (r.type === 'characterData') doText(r.target);
      else if (r.type === 'attributes') doAttrs(r.target);
      else r.addedNodes.forEach(walk);
    }
    mo.takeRecords();  // o que a tradução acabou de mudar não precisa ser visto de novo
  });
  const LANGS = { pt: -1, en: 0, es: 1 };
  window.setLang = l => {
    idx = LANGS[l] ?? -1;
    document.documentElement.lang = { pt: 'pt-BR', en: 'en', es: 'es' }[l] || 'pt-BR';
    walk(document.body);
    mo.takeRecords();
    if (idx >= 0) mo.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    else mo.disconnect();
    window.dispatchEvent(new Event('resize'));  // os seletores medem o texto novo
  };
  window.trText = s => (idx < 0 ? s : (tr(s) ?? s));  // para confirm()/prompt()
  try {
    const l = JSON.parse(localStorage.getItem('lorotaPrefs') || '{}').lang;
    if (l && l !== 'pt') document.addEventListener('DOMContentLoaded', () => window.setLang(l));
  } catch {}
})();
