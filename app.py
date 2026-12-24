"""Lorota Converter — extrator de MP3/WAV pessoal, roda em http://127.0.0.1:5000"""
import html
import json
import math
import re
import shutil
import socket
import time
import urllib.request
import subprocess
import sys
import threading
import uuid
import webbrowser
import zipfile
from pathlib import Path

import logging

from flask import Flask, jsonify, request, send_file, send_from_directory

# o yt-dlp é pesado de carregar (~1s); só é importado na primeira conversão
yt_dlp = None


def get_ytdlp():
    global yt_dlp
    if yt_dlp is None:
        import yt_dlp as _y
        yt_dlp = _y
    return yt_dlp


def new_ydl(opts: dict):
    """YoutubeDL com o JavaScript liberado (Deno ou Node, o que existir no PC).
    O YouTube exige isso para liberar todos os formatos."""
    deno = RES_DIR / ("deno.exe" if IS_WIN else "deno")  # vai embutido no app pronto (build.bat)
    base = {"js_runtimes": {"deno": {"path": str(deno) if deno.exists() else None}, "node": {"path": None}}}
    if yt_cookie_file().exists():  # entrou no YouTube pelo app: os pedidos vão logados
        base["cookiefile"] = str(yt_cookie_file())
    return _ydl_class()({**base, **opts})


_cookie_lock = threading.Lock()
_YDL = None


def _ydl_class():
    """YoutubeDL que grava o arquivo de login um de cada vez (até 3 downloads rodam juntos)."""
    global _YDL
    if _YDL is None:
        class LockedYDL(get_ytdlp().YoutubeDL):
            def save_cookies(self):
                with _cookie_lock:
                    super().save_cookies()
        _YDL = LockedYDL
    return _YDL


def yt_cookie_file() -> Path:
    return DOWNLOADS / "youtube_login.txt"


YT_LOGIN_COOKIES = ("SAPISID", "__Secure-3PAPISID", "__Secure-1PSID", "__Secure-3PSID", "LOGIN_INFO")


def save_yt_cookies(cookies) -> bool:
    """Guarda os cookies do YouTube (formato Netscape, o que o yt-dlp lê). Devolve True se está logado."""
    rows, names = [], set()
    far = int(time.time()) + 365 * 86400
    for c in cookies:
        for name, m in c.items():
            domain = m["domain"] or ".youtube.com"
            if "youtube.com" not in domain:
                continue
            names.add(name)
            rows.append("\t".join([domain, "TRUE" if domain.startswith(".") else "FALSE", m["path"] or "/",
                                   "TRUE" if m["secure"] else "FALSE", str(far), name, m.value]))
    if not names & set(YT_LOGIN_COOKIES):
        return False
    with _cookie_lock:
        yt_cookie_file().write_text("# Netscape HTTP Cookie File\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return True


# Sem janela de console (.exe ou pythonw) não existe stdout/stderr — evita erro nos prints do Flask
import os
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

APP_VERSION = "2.0.4"
REPO = "lcsmcm/lorota-converter"
FROZEN = getattr(sys, "frozen", False)  # rodando como .exe/.app (PyInstaller)
IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"
APP_DIR = Path(sys.executable).parent if FROZEN else Path(__file__).parent
RES_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR))  # onde ficam os arquivos embutidos (static/)
# instalado pelo "Lorota Instalador" (Windows): a pasta do programa é trocada a cada atualização,
# então a lista e as configurações ficam em AppData e as músicas na pasta Música
INSTALLED = FROZEN and IS_WIN and (APP_DIR / "instalado.json").exists()
if INSTALLED:
    DOWNLOADS = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "Lorota Converter"
    DEFAULT_SAVE = Path.home() / "Music" / "Lorota Converter"
elif FROZEN and IS_MAC:
    # dentro do Lorota Converter.app não dá pra gravar nada: a lista e os temporários
    # ficam em Application Support e as músicas vão para a pasta Música
    DOWNLOADS = Path.home() / "Library" / "Application Support" / "Lorota Converter"
    DEFAULT_SAVE = Path.home() / "Music" / "Lorota Converter"
else:
    DOWNLOADS = APP_DIR / "downloads"  # lista, configurações e temporários
    DEFAULT_SAVE = DOWNLOADS           # pasta padrão dos arquivos prontos
DOWNLOADS.mkdir(parents=True, exist_ok=True)

BROWSER_MODE = "--browser" in sys.argv  # modo antigo: abre no navegador, porta fixa 5000
MINIMIZED = "--minimizado" in sys.argv  # aberto junto com o Windows: começa escondido, perto do relógio

def find_ffmpeg() -> str | None:
    """ffmpeg ao lado do .exe (ou dentro do .app) tem prioridade; senão, o do PATH."""
    exe = "ffmpeg.exe" if IS_WIN else "ffmpeg"
    for folder in (APP_DIR, RES_DIR):
        if (folder / exe).exists():
            return str(folder / exe)
    found = shutil.which("ffmpeg")
    if found:
        return found
    # aberto pelo Finder, o app não enxerga o PATH do Terminal (Homebrew)
    for folder in ("/opt/homebrew/bin", "/usr/local/bin"):
        if (Path(folder) / "ffmpeg").exists():
            return str(Path(folder) / "ffmpeg")
    return None


FFMPEG = find_ffmpeg()

VIDEO_FORMATS = {"mp4", "mov", "mkv", "webm", "avi"}
DOWNLOAD_AUDIO = {"mp3", "wav", "flac", "m4a"}

app = Flask(__name__, static_folder=str(RES_DIR / "static"))
logging.getLogger("werkzeug").setLevel(logging.ERROR)  # não registra cada pedido da página (menos trabalho à toa)
jobs: dict[str, dict] = {}
lock = threading.RLock()

# Quantas conversões rodam ao mesmo tempo. Os outros links esperam "na fila" e
# entram assim que abre vaga — dá pra colar quantos links quiser.
MAX_PARALLEL = 3
slots = threading.Semaphore(MAX_PARALLEL)
START_GAP = 1.5  # segundos entre o início de cada download (muitos pedidos juntos o YouTube barra)
_start_lock = threading.Lock()
_last_start = [0.0]

JOBS_FILE = DOWNLOADS / "lista.json"       # a lista sobrevive quando o app é fechado
SETTINGS_FILE = DOWNLOADS / "config.json"  # última pasta escolhida em "Baixar"


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return default


# Itens cujo arquivo não foi achado ao abrir (ex.: HD externo/pendrive desconectado, pasta
# movida). Não aparecem na lista, mas continuam guardados no lista.json e voltam
# sozinhos quando o arquivo estiver no lugar de novo.
missing_jobs: list[dict] = []


def save_jobs():
    """Grava os itens prontos para a lista voltar na próxima vez que abrir o app."""
    with lock:
        done = [j for j in jobs.values() if j.get("status") == "pronto"]
        keep = done + [j for j in missing_jobs if j["id"] not in jobs]
    tmp = JOBS_FILE.with_suffix(".tmp")
    try:
        # grava num arquivo temporário e troca: se o PC desligar no meio, a lista não corrompe
        tmp.write_text(json.dumps(keep, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(JOBS_FILE)
    except OSError:
        pass


def fix_mojibake(text):
    """Conserta acentos lidos errado ("MarÃ© Alta" -> "Maré Alta"): versões antigas liam as etiquetas
    do ffmpeg (que fala UTF-8) com a codificação do Windows."""
    if not isinstance(text, str) or not re.search(r"[ÃÂ][\x80-\xbf\u0152-\u2122]", text):
        return text
    try:
        return text.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def load_jobs():
    for j in read_json(JOBS_FILE, []):
        if not j.get("file") or not j.get("id"):
            continue
        for k in ("title", "uploader"):
            j[k] = fix_mojibake(j.get(k))
        if job_path(j).exists():
            jobs[j["id"]] = j
        else:
            missing_jobs.append(j)


def job_path(job: dict) -> Path:
    # arquivos novos guardam o caminho completo (ficam na pasta escolhida pelo usuário);
    # os antigos ficavam em downloads/<id>/
    return Path(job["path"]) if job.get("path") else DOWNLOADS / job["id"] / job["file"]


# ---------- pasta onde os arquivos prontos são salvos ----------
def load_settings() -> dict:
    return read_json(SETTINGS_FILE, {})


def save_settings(settings: dict):
    try:
        SETTINGS_FILE.write_text(json.dumps(settings, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass


OPTS_DEFAULT = {"playlist_folder": True, "number": True, "normalize": False, "lyrics": True, "skip_dupes": True}


def conv_opts() -> dict:
    return {**OPTS_DEFAULT, **{k: bool(v) for k, v in (load_settings().get("opts") or {}).items() if k in OPTS_DEFAULT}}


def save_dir() -> Path:
    """Pasta escolhida pelo usuário; se não existir mais (ex.: pendrive tirado), volta pra padrão."""
    folder = load_settings().get("save_folder")
    if folder and Path(folder).is_dir():
        return Path(folder)
    DEFAULT_SAVE.mkdir(parents=True, exist_ok=True)
    return DEFAULT_SAVE


def show_in_folder(path: Path, select: bool = False):
    """Abre a pasta no Explorer (Windows) ou no Finder (Mac); com select, marca o arquivo."""
    if IS_WIN:
        cmd = ["explorer", "/select,", str(path)] if select else ["explorer", str(path)]
    elif IS_MAC:
        cmd = ["open", "-R", str(path)] if select else ["open", str(path)]
    else:
        cmd = ["xdg-open", str(path.parent if select else path)]
    subprocess.Popen(cmd)


def update(job_id, **kw):
    with lock:
        if job_id not in jobs:  # removido da lista enquanto convertia
            return
        jobs[job_id].update(kw)
    if kw.get("status") == "pronto":
        save_jobs()


# ---------- Spotify ----------
# O áudio do Spotify é protegido, então não dá pra baixar de lá. O Lorota lê o nome,
# artista, álbum e capa da página pública da música, acha a mesma faixa no YouTube,
# baixa de lá e grava as informações do Spotify no arquivo.
SPOTIFY_TRACK = re.compile(r"https?://open\.spotify\.com/(?:intl-[a-z-]+/)?track/([A-Za-z0-9]+)")
SPOTIFY_ANY = re.compile(r"https?://(?:open\.)?spotify\.com/|https?://spotify\.link/")
# User-Agent simples: com um de navegador completo o Spotify devolve a página sem as tags com os dados
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def _fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read()


SPOTIFY_COLLECTION = re.compile(r"https?://open\.spotify\.com/(?:intl-[a-z-]+/)?(playlist|album)/([A-Za-z0-9]+)")


BEATPORT_ANY = re.compile(r"https?://(?:[\w-]+\.)?beatport\.com(?:/|$)", re.I)


def resolve_spotify_link(url: str) -> str:
    """Links curtos (spotify.link/..., on.soundcloud.com/...) redirecionam pro link completo."""
    if "spotify.link/" in url or "on.soundcloud.com/" in url:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.geturl()
        except Exception:  # noqa: BLE001
            pass
    return url


def spotify_collection(url: str) -> dict | None:
    """Playlist ou álbum do Spotify -> nome + lista de faixas (lida da página pública de "incorporar").

    Essa página mostra até ~100 faixas; playlists maiores vêm só com as primeiras.
    """
    m = SPOTIFY_COLLECTION.search(url)
    if not m:
        return None
    kind, cid = m.groups()
    page = _fetch(f"https://open.spotify.com/embed/{kind}/{cid}").decode("utf-8", "replace")
    nd = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', page, re.S)
    if not nd:
        raise RuntimeError("Não consegui ler essa playlist do Spotify. Ela é pública?")
    entity = json.loads(nd.group(1))["props"]["pageProps"]["state"]["data"]["entity"]
    tracks = []
    for t in entity.get("trackList") or []:
        tid = (t.get("uri") or "").rsplit(":", 1)[-1]
        if not tid or (t.get("entityType") not in (None, "track")):
            continue
        artist = (t.get("subtitle") or "").replace("\xa0", " ")
        tracks.append({"url": f"https://open.spotify.com/track/{tid}",
                       "title": f"{artist} - {t.get('title')}" if artist else t.get("title") or tid})
    if not tracks:
        raise RuntimeError("Essa playlist está vazia ou não pôde ser lida.")
    name = (entity.get("name") or entity.get("title") or "Playlist").replace("\xa0", " ")
    return {"kind": "álbum" if kind == "album" else "playlist", "name": name, "tracks": tracks}


MAX_COLLECTION = 500  # itens por playlist (as do YouTube podem ter milhares)
COLLECTION_URL = re.compile(
    r"youtube\.com/playlist\?|music\.youtube\.com/browse/MPREb|soundcloud\.com/[^/?#]+/sets/[^/?#]+"
    r"|bandcamp\.com/album/|vimeo\.com/(?:showcase|album)/|mixcloud\.com/[^/?#]+/playlists/", re.I)


def is_collection(url: str) -> bool:
    """Playlist ou álbum de outro site (YouTube, SoundCloud, Bandcamp...). Um vídeo aberto "dentro"
    de uma playlist do YouTube (watch?v=...&list=...) conta como um vídeo só, e mixes (RD...) também."""
    if COLLECTION_URL.search(url):
        return True
    m = re.search(r"youtube\.com/.*[?&]list=([\w-]+)", url)
    return bool(m and not re.search(r"[?&]v=", url) and not m.group(1).startswith(("RD", "UL")))


def expand_collection(url: str) -> dict:
    """Lê só a lista de faixas (sem baixar nada) para virar um item por música."""
    opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist", "skip_download": True,
            "playlistend": MAX_COLLECTION}
    with new_ydl(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    tracks = []
    for e in info.get("entries") or []:
        link = (e or {}).get("webpage_url") or (e or {}).get("url") or ""
        title = (e or {}).get("title") or ""
        if not link.startswith("http") or title in ("[Private video]", "[Deleted video]"):
            continue
        if not title:  # o SoundCloud não manda o nome aqui; usa o fim do link até baixar
            title = link.rstrip("/").rsplit("/", 1)[-1].replace("-", " ").replace("_", " ").title()
        tracks.append({"url": link, "title": title})
    if not tracks:
        raise RuntimeError("Essa playlist está vazia, é privada ou não pôde ser lida.")
    album = "bandcamp.com/album/" in url or "MPREb" in url or "/album/" in url
    return {"kind": "álbum" if album else "playlist", "name": info.get("title") or "Playlist", "tracks": tracks}


def spotify_meta(url: str) -> dict:
    m = SPOTIFY_TRACK.search(url)
    if not m:
        raise RuntimeError("Do Spotify funcionam links de música, playlist e álbum (não de artista ou podcast).")
    page = _fetch(f"https://open.spotify.com/track/{m.group(1)}").decode("utf-8", "replace")

    def meta(prop):
        mm = re.search(r'<meta[^>]+(?:property|name)="%s"[^>]+content="([^"]*)"' % re.escape(prop), page)
        return html.unescape(mm.group(1)).strip() if mm else ""

    title = meta("og:title")
    parts = [p.strip() for p in meta("og:description").split("·")]  # "Artista · Álbum · Song · Ano"
    artist = meta("music:musician_description") or (parts[0] if parts else "")
    album = parts[1] if len(parts) > 1 else ""
    if not title or not artist:
        raise RuntimeError("Não consegui ler os dados dessa música no Spotify.")
    return {"title": title, "artist": artist, "album": album, "cover": meta("og:image")}


def safe_name(s: str) -> str:
    return re.sub(r'[\\/:*?"<>|]+', "", s).strip()[:150] or "musica"


def retag_mp3(path: Path, sp: dict):
    """Troca capa e informações do MP3 pelas do Spotify."""
    cover = path.with_name("spotify-cover.jpg")
    tmp = path.with_name("retag.mp3")
    try:
        cover.write_bytes(_fetch(sp["cover"])) if sp.get("cover") else None
    except Exception:  # noqa: BLE001
        pass
    cmd = [FFMPEG or "ffmpeg", "-y", "-v", "error", "-i", str(path)]
    if cover.exists():
        cmd += ["-i", str(cover), "-map", "0:a", "-map", "1:v", "-c", "copy", "-disposition:v", "attached_pic",
                "-metadata:s:v", "title=Album cover", "-metadata:s:v", "comment=Cover (front)"]
    else:
        cmd += ["-map", "0", "-c", "copy"]
    cmd += ["-map_metadata", "-1", "-id3v2_version", "3",
            "-metadata", f"title={sp['title']}", "-metadata", f"artist={sp['artist']}",
            "-metadata", f"album={sp['album']}", str(tmp)]
    flags = subprocess.CREATE_NO_WINDOW if IS_WIN else 0
    if subprocess.run(cmd, creationflags=flags).returncode == 0:
        tmp.replace(path)
    cover.unlink(missing_ok=True)


def is_block(msg: str) -> bool:
    """O site barrou por excesso de pedidos (passa sozinho depois de um tempo)."""
    low = msg.lower()
    return any(k in low for k in ("not a bot", "http error 429", "too many requests"))


def friendly_error(msg: str) -> str:
    low = msg.lower()
    if is_block(msg):
        return ("O YouTube pediu para confirmar que não é um robô. Clique em Entrar no YouTube (embaixo da caixa do link) e depois em Tentar de novo."
                if not yt_cookie_file().exists() else
                "O YouTube barrou mesmo com o login. Clique em Sair do YouTube, entre de novo e clique em Tentar de novo.")
    if "members-only" in low or "channel's members" in low:
        return ("Esse vídeo é só para membros do canal. Clique em Entrar no YouTube (embaixo da caixa do link), entre com a conta que é membro e depois em Tentar de novo."
                if not yt_cookie_file().exists() else
                "Esse vídeo é só para membros, e a conta que está no Lorota não tem acesso. Confira o nível de membro ou clique em Sair do YouTube e entre com a conta que é membro.")
    if "private video" in low:
        return "Esse vídeo é privado."
    if "video unavailable" in low or "not available" in low:
        return "Esse conteúdo não está disponível (removido ou bloqueado na sua região)."
    if "unsupported url" in low:
        return "Esse site ou link não é suportado."
    return msg


# Quando um site barra, insistir só aumenta o bloqueio. A pausa vale para todos os itens daquele
# site, cresce a cada nova recusa e, na volta, vai um item por vez até um dar certo.
PAUSES = (60, 180, 300)  # segundos
_pauses: dict[str, dict] = {}
_pause_lock = threading.Lock()


def pause_of(url: str) -> dict:
    site = source_of(url)
    if site == "Spotify":  # o áudio é procurado no YouTube
        site = "YouTube"
    with _pause_lock:
        return _pauses.setdefault(site, {"until": 0.0, "strikes": 0, "probe": threading.Lock(),
                                         "name": "YouTube" if site == "YouTube" else "O site"})


def wait_pause(job_id: str, p: dict) -> bool:
    """Espera a pausa do site acabar, com contagem na lista. False se o item foi removido."""
    while (left := p["until"] - time.time()) > 0:
        if job_id not in jobs:
            return False
        txt = f"{math.ceil(left / 60)} min" if left > 60 else f"{math.ceil(left)}s"
        update(job_id, status=f"{p['name']} pediu pausa, tentando de novo em {txt}", error=None, progress=0)
        time.sleep(min(1, left))
    return job_id in jobs


def run_job(*args):
    job_id, url = args[:2]
    p = pause_of(url)
    tries = 0
    while wait_pause(job_id, p):
        probing = p["strikes"] > 0
        if probing:
            update(job_id, status="na fila")
            p["probe"].acquire()
        try:
            with slots:  # espera vaga (no máximo MAX_PARALLEL ao mesmo tempo)
                if p["until"] > time.time():  # outro item foi barrado enquanto este esperava
                    continue
                with _start_lock:  # espaça o início dos downloads
                    wait = _last_start[0] + START_GAP - time.time()
                    if wait > 0:
                        time.sleep(wait)
                    _last_start[0] = time.time()
                if job_id not in jobs:
                    return
                began = time.time()
                blocked = _run_job(*args)
        finally:
            if probing:
                p["probe"].release()
        if not blocked:
            if (jobs.get(job_id) or {}).get("status") == "pronto":
                with _pause_lock:
                    p["strikes"] = 0
            return
        if p["name"] == "YouTube" and "not a bot" in blocked.lower() and not yt_cookie_file().exists():
            # sem login, esperar não adianta: mostra logo o caminho (Entrar no YouTube)
            update(job_id, status="erro", error=friendly_error(blocked))
            return
        with _pause_lock:
            if began >= p["until"]:  # recusas de itens que já estavam rodando juntos contam como uma
                p["until"] = time.time() + PAUSES[min(p["strikes"], len(PAUSES) - 1)]
                p["strikes"] += 1
        tries += 1
        if tries > len(PAUSES):
            update(job_id, status="erro", error=friendly_error(blocked) if p["name"] == "YouTube"
                   else "O site pediu uma pausa (muitos pedidos seguidos). Espere um pouco e clique em Tentar de novo.")
            return


def _run_job(job_id: str, url: str, quality: str, fmt: str, res: str = "1080") -> str | None:
    """Baixa e converte. Devolve o erro só quando o site barrou por excesso de pedidos (run_job espera e repete)."""
    job_dir = DOWNLOADS / job_id
    job_dir.mkdir(exist_ok=True)

    sp = None
    if SPOTIFY_ANY.match(url):
        try:
            update(job_id, status="lendo o Spotify")
            sp = spotify_meta(url)
            update(job_id, title=f"{sp['artist']} - {sp['title']}", thumbnail=sp["cover"],
                   status="procurando no YouTube")
            kind = "official video" if fmt in VIDEO_FORMATS else "audio"
            url = f"ytsearch1:{sp['artist']} - {sp['title']} {kind}"
        except Exception as e:  # noqa: BLE001
            update(job_id, status="erro", error=str(e))
            return

    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            pct = (d.get("downloaded_bytes", 0) / total * 100) if total else 0
            update(job_id, status="baixando", progress=round(pct, 1))
        elif d["status"] == "finished":
            update(job_id, status="convertendo", progress=100)

    opts = {
        "format": "bestaudio/best",
        "format_sort": ["abr", "asr"],  # prioriza a faixa de áudio de maior bitrate
        "outtmpl": str(job_dir / (safe_name(f"{sp['artist']} - {sp['title']}") + ".%(ext)s" if sp else "%(title)s.%(ext)s")),
        "noplaylist": True,
        "concurrent_fragment_downloads": 4,
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [hook],
    }
    if fmt in VIDEO_FORMATS:
        # Vídeo + áudio juntos. Prefere H.264 + AAC (abre em qualquer player);
        # acima de 1080p o YouTube só tem VP9/AV1. WEBM prefere VP9 + Opus.
        res_sort = [f"res:{res}"] if res != "max" else ["res"]
        codecs = ["vcodec:vp9", "acodec:opus"] if fmt == "webm" else ["vcodec:h264", "acodec:aac"]
        opts["format"] = "bv*+ba/b"
        opts["format_sort"] = res_sort + codecs
        pps = [{"key": "FFmpegMetadata"}]
        if fmt == "avi":
            # AVI é um formato antigo: precisa recodificar (mais lento)
            opts["merge_output_format"] = "mkv"
            pps.append({"key": "FFmpegVideoConvertor", "preferedformat": "avi"})
        elif fmt == "webm":
            opts["merge_output_format"] = "webm"
            pps.append({"key": "FFmpegVideoConvertor", "preferedformat": "webm"})  # só recodifica se não vier webm
        else:
            # MP4 / MOV / MKV: só troca o "envelope", sem perder qualidade
            opts["merge_output_format"] = fmt
            pps.append({"key": "FFmpegVideoRemuxer", "preferedformat": fmt})
        if fmt in {"mp4", "mov", "mkv"}:
            opts["writethumbnail"] = True
            pps.append({"key": "EmbedThumbnail"})
        opts["postprocessors"] = pps
    elif fmt == "wav":
        # WAV 24-bit, mantendo a taxa de amostragem original (sem reamostrar).
        # O áudio decodificado da fonte vai direto pro WAV, sem arredondar pra 16-bit.
        # Não suporta capa embutida.
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "wav"},
        ]
        opts["postprocessor_args"] = {"extractaudio": ["-c:a", "pcm_s24le"]}
    elif fmt == "flac":
        # FLAC: sem perda, com capa e etiquetas (menor que o WAV)
        opts["writethumbnail"] = True
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "flac"},
            {"key": "FFmpegMetadata"},
            {"key": "EmbedThumbnail"},
        ]
    else:
        # MP3 ou M4A (AAC, o preferido do iPhone/Apple Music), com capa
        opts["writethumbnail"] = True
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": fmt, "preferredquality": quality},
            {"key": "FFmpegMetadata"},
            {"key": "EmbedThumbnail"},
        ]
    if FFMPEG:
        opts["ffmpeg_location"] = str(Path(FFMPEG).parent)

    try:
        with new_ydl(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        if info.get("entries"):  # resultado de busca (Spotify)
            info = info["entries"][0] or {}
        mp3s = list(job_dir.glob(f"*.{fmt}"))
        if not mp3s:
            raise RuntimeError(f"Nenhum {fmt.upper()} foi gerado.")
        if sp and fmt == "mp3":
            update(job_id, status="colocando capa do Spotify")
            retag_mp3(mp3s[0], sp)
        cfg, extra = conv_opts(), dict(jobs.get(job_id) or {})
        if fmt in DOWNLOAD_AUDIO:
            artist, title = song_names(info, sp)
            if cfg["normalize"]:
                update(job_id, status="acertando o volume")
                normalize_audio(mp3s[0], fmt, quality)
            lyrics = ""
            if cfg["lyrics"] and fmt != "wav":
                update(job_id, status="procurando a letra")
                lyrics = fetch_lyrics(artist, title, info.get("duration") or 0)
            try:
                sp_done = bool(sp) and fmt == "mp3"  # o MP3 do Spotify já ganhou as etiquetas certas
                write_song_tags(mp3s[0], fmt, artist="" if sp_done else artist, title="" if sp_done else title,
                                album=extra.get("album", ""), track=extra.get("track", 0) if extra.get("album") else 0, lyrics=lyrics)
            except Exception:  # noqa: BLE001  (etiqueta é bônus)
                pass
            if lyrics:
                update(job_id, lyrics=True)
        # move o arquivo pronto pra pasta escolhida (sem sobrescrever nada que já esteja lá);
        # música de playlist pode ir para uma pasta com o nome dela, numerada na ordem
        dest_dir = save_dir()
        name = mp3s[0].name
        if extra.get("folder") and cfg["playlist_folder"]:
            dest_dir = dest_dir / safe_name(extra["folder"])[:80].rstrip(" .")
            dest_dir.mkdir(parents=True, exist_ok=True)
        if extra.get("track") and cfg["number"]:
            name = f"{int(extra['track']):02d} - {name}"
        dest = dest_dir / unique_name(name, set(), dest_dir)
        shutil.move(str(mp3s[0]), dest)
        shutil.rmtree(job_dir, ignore_errors=True)
        update(
            job_id,
            status="pronto",
            progress=100,
            file=dest.name,
            path=str(dest),
            title=sp["title"] if sp else (info.get("title") or mp3s[0].stem),
            uploader=f"{sp['artist']} · via Spotify" if sp else (info.get("uploader") or info.get("extractor_key")),
            thumbnail=sp["cover"] if sp else info.get("thumbnail"),
            size=dest.stat().st_size,
            format=fmt,
        )
        log_history(job_id)
    except Exception as e:  # noqa: BLE001
        msg = str(e).replace("\x1b[0;31m", "").replace("\x1b[0m", "").replace("ERROR: ", "")
        if is_block(msg):
            return msg
        update(job_id, status="erro", error=friendly_error(msg))
    return None


def song_names(info: dict, sp: dict | None) -> tuple[str, str]:
    """Artista e nome da música (para etiquetas e letra)."""
    if sp:
        return sp["artist"], sp["title"]
    artist = info.get("artist") or info.get("creator") or ""
    title = info.get("track") or info.get("title") or ""
    if not artist and " - " in title:  # "Artista - Música (Official Video)"
        artist, title = title.split(" - ", 1)
    artist = artist or info.get("uploader") or ""
    artist = re.sub(r"\s*-\s*Topic$|VEVO$", "", artist).strip()
    return artist.split(",")[0].strip(), title.strip()


def clean_title(t: str) -> str:
    t = re.sub(r"[\(\[][^)\]]*(official|video|lyric|letra|audio|clipe|visualizer|hd|4k|remaster)[^)\]]*[\)\]]", "", t, flags=re.I)
    t = re.sub(r"\s+(ft\.?|feat\.?|part\.?)\s.*$", "", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip(" -")


def fetch_lyrics(artist: str, title: str, duration: float = 0) -> str:
    """Letra pelo LRCLIB (base aberta e gratuita de letras). Vazio se não achar."""
    from urllib.parse import urlencode

    title = clean_title(title)
    if not title:
        return ""
    ua = {"User-Agent": f"LorotaConverter/{APP_VERSION} (https://github.com/{REPO})"}
    tries = []
    if artist:
        q = {"artist_name": artist, "track_name": title}
        if duration:
            q["duration"] = int(duration)
        tries.append("https://lrclib.net/api/get?" + urlencode(q))
    tries.append("https://lrclib.net/api/search?" + urlencode({"q": f"{artist} {title}".strip()}))
    for url in tries:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=8) as r:
                data = json.loads(r.read())
        except Exception:  # noqa: BLE001
            continue
        if isinstance(data, list):  # busca: a primeira com letra e duração parecida
            data = next((d for d in data if d.get("plainLyrics") and (not duration or abs((d.get("duration") or 0) - duration) < 8)), None)
        if data and data.get("plainLyrics") and not data.get("instrumental"):
            return data["plainLyrics"].strip()[:20000]
    return ""


def write_song_tags(path: Path, fmt: str, artist: str = "", title: str = "", album: str = "", track: int = 0, lyrics: str = ""):
    """Artista/título limpos, álbum e número da playlist e letra (aparece no celular e nos players)."""
    import mutagen

    title = clean_title(title) if title else ""
    if fmt in ("mp3", "wav"):
        from mutagen.id3 import ID3, TALB, TIT2, TPE1, TRCK, USLT

        f = mutagen.File(path)
        if f is None:
            return
        if f.tags is None:
            f.add_tags()
        t = f.tags
        if not isinstance(t, ID3):
            return
        if artist and not t.get("TPE1"):
            t.setall("TPE1", [TPE1(encoding=3, text=[artist])])
        if title:
            t.setall("TIT2", [TIT2(encoding=3, text=[title])])
        if album:
            t.setall("TALB", [TALB(encoding=3, text=[album])])
        if track:
            t.setall("TRCK", [TRCK(encoding=3, text=[str(track)])])
        if lyrics:
            t.setall("USLT", [USLT(encoding=3, lang="por", desc="", text=lyrics)])
        f.save(v2_version=3) if fmt == "mp3" else f.save()
    elif fmt == "flac":
        f = mutagen.File(path)
        if artist and not f.get("ARTIST"):
            f["ARTIST"] = artist
        if title:
            f["TITLE"] = title
        if album:
            f["ALBUM"] = album
        if track:
            f["TRACKNUMBER"] = str(track)
        if lyrics:
            f["LYRICS"] = lyrics
        f.save()
    elif fmt == "m4a":
        f = mutagen.File(path)
        if artist and not f.get("\xa9ART"):
            f["\xa9ART"] = [artist]
        if title:
            f["\xa9nam"] = [title]
        if album:
            f["\xa9alb"] = [album]
        if track:
            f["trkn"] = [(track, 0)]
        if lyrics:
            f["\xa9lyr"] = [lyrics]
        f.save()


def loudness(path: Path) -> tuple[float, float]:
    """Volume médio (LUFS, como as plataformas medem) e pico real (dBTP)."""
    err = run_ffmpeg(["-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                     capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    return (float(i[-1]) if i else 0.0), (float(pk[-1]) if pk else 0.0)


NORM_TARGET = -11.0  # LUFS: forte como música de festa/streaming, sem achatar demais


def normalize_audio(path: Path, fmt: str, quality: str = "320") -> float:
    """Deixa a música no mesmo volume das outras (-11 LUFS). Se for preciso subir mais do que
    cabe, um limitador segura os picos. Devolve o ganho aplicado em dB."""
    lufs, peak = loudness(path)
    if not lufs or lufs < -60:
        return 0.0
    gain = NORM_TARGET - lufs
    if abs(gain) < 0.5:
        return 0.0
    af = f"volume={gain:.2f}dB"
    if peak + gain > -1:
        af += ",alimiter=limit=0.891:level=false:attack=3:release=60"
    codec = {"mp3": ["-c:a", "libmp3lame", "-b:a", f"{quality}k"], "m4a": ["-c:a", "aac", "-b:a", f"{quality}k"],
             "flac": ["-c:a", "flac"], "wav": ["-c:a", "pcm_s24le"]}[fmt]
    tmp = path.with_name(f".norm{path.suffix}")
    cover = ["-map", "0:v?", "-c:v", "copy"] if fmt in ("mp3", "m4a", "flac") else []
    args = ["-y", "-v", "error", "-i", str(path), "-map", "0:a:0", *cover, "-af", af, *codec, "-map_metadata", "0"]
    if fmt == "mp3":
        args += ["-id3v2_version", "3"]
    if fmt == "m4a":
        args += ["-disposition:v", "attached_pic"]
    r = run_ffmpeg([*args, str(tmp)], capture_output=True)
    if r.returncode == 0 and tmp.exists() and tmp.stat().st_size > 1000:
        tmp.replace(path)
        return gain
    tmp.unlink(missing_ok=True)
    return 0.0


def find_done(url: str, fmt: str) -> dict | None:
    """Já baixou esse mesmo link nesse formato (e o arquivo ainda existe)?"""
    with lock:
        # só downloads de verdade: cópias editadas (toque, trecho, sem voz…) guardam o link do original
        cands = [j for j in jobs.values() if j.get("url") == url and j.get("format") == fmt and j.get("status") == "pronto"
                 and not j.get("edited_from") and not j.get("imported")]
    return next((j for j in cands if job_path(j).exists()), None)


@app.get("/api/search")
def search():
    """Busca pelo nome (YouTube): devolve as 6 primeiras para escolher."""
    q = (request.args.get("q") or "").strip()[:200]
    if not q:
        return jsonify(results=[])
    try:
        with new_ydl({"quiet": True, "no_warnings": True, "extract_flat": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(f"ytsearch6:{q}", download=False)
    except Exception:  # noqa: BLE001
        return jsonify(error="A busca não respondeu. Confira a internet."), 502
    out = []
    for e in info.get("entries") or []:
        if not e or not e.get("id"):
            continue
        thumbs = e.get("thumbnails") or []
        out.append({"url": f"https://www.youtube.com/watch?v={e['id']}", "title": e.get("title") or "",
                    "channel": e.get("channel") or e.get("uploader") or "", "duration": e.get("duration") or 0,
                    "views": e.get("view_count") or 0, "thumb": (thumbs[0]["url"] if thumbs else f"https://i.ytimg.com/vi/{e['id']}/mqdefault.jpg")})
    return jsonify(results=out)


HISTORY_FILE = DOWNLOADS / "historico.jsonl"
_hist_lock = threading.Lock()


def source_of(url: str) -> str:
    u = (url or "").lower()
    for key, name in (("spotify", "Spotify"), ("youtu", "YouTube"), ("soundcloud", "SoundCloud"), ("bandcamp", "Bandcamp"),
                      ("instagram", "Instagram"), ("tiktok", "TikTok"), ("twitter", "X/Twitter"), ("x.com", "X/Twitter"),
                      ("facebook", "Facebook"), ("vimeo", "Vimeo")):
        if key in u:
            return name
    return "Outros"


def history_row(j: dict) -> dict:
    up = (j.get("uploader") or "").replace(" · via Spotify", "")
    return {"t": round(j.get("created") or time.time()), "title": (j.get("title") or j.get("file") or "")[:200],
            "artist": up[:100], "format": j.get("format") or "mp3", "size": j.get("size") or 0,
            "url": j.get("url") or "", "src": source_of(j.get("url") or ""), "thumb": j.get("thumbnail") or ""}


def log_history(job_id: str):
    """Guarda cada conversão (mesmo se depois sair da lista) para o histórico e os números."""
    j = dict(jobs.get(job_id) or {})
    if not j.get("url"):
        return
    try:
        with _hist_lock, HISTORY_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(history_row(j), ensure_ascii=False) + "\n")
    except OSError:
        pass


def read_history() -> list[dict]:
    with _hist_lock:
        if not HISTORY_FILE.exists():
            # primeira vez: começa com o que já está na lista
            with lock:
                seed = [history_row(j) for j in jobs.values() if j.get("status") == "pronto" and j.get("url") and not j.get("imported")
                        and not j.get("edited_from")]
            seed.sort(key=lambda r: r["t"])
            try:
                HISTORY_FILE.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in seed), encoding="utf-8")
            except OSError:
                return seed
        rows = []
        for line in HISTORY_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
        return rows


@app.get("/api/history")
def history():
    rows = read_history()
    by = lambda key: sorted(((k, sum(1 for r in rows if r.get(key) == k)) for k in {r.get(key) for r in rows}), key=lambda x: -x[1])
    artists: dict = {}
    for r in rows:
        a = (r.get("artist") or "").strip()
        if a and a not in ("Do computador",):
            artists[a] = artists.get(a, 0) + 1
    now = time.localtime()
    months = []
    for i in range(5, -1, -1):  # últimos 6 meses
        y, m = now.tm_year, now.tm_mon - i
        while m <= 0:
            y, m = y - 1, m + 12
        n = sum(1 for r in rows if time.localtime(r.get("t", 0))[:2] == (y, m))
        months.append({"y": y, "m": m, "n": n})
    stats = {"total": len(rows), "bytes": sum(r.get("size") or 0 for r in rows), "formats": by("format"), "sources": by("src"),
             "artists": sorted(artists.items(), key=lambda x: -x[1])[:5], "months": months,
             "since": min((r.get("t", 0) for r in rows), default=0)}
    return jsonify(stats=stats, items=rows[::-1][:3000])


@app.delete("/api/history")
def clear_history():
    if request.headers.get("X-Lorota") != "1":
        return jsonify(error="Pedido inválido."), 400
    with _hist_lock:
        HISTORY_FILE.write_text("", encoding="utf-8")
    return jsonify(ok=True)


# ---------- aviso do sistema (notificação) ----------
def notify_os(title: str, body: str):
    """Notificação do Windows (ou do Mac) — por exemplo, quando a playlist inteira terminou."""
    title, body = title[:80], body[:200]
    try:
        if IS_WIN:
            icon = (RES_DIR / "docs" / "icon.ico")
            esc = lambda x: html.escape(x).replace("'", "''")
            script = (
                # registra o nome e o ícone do app para o Windows mostrar o aviso (sem precisar de atalho)
                f"$k = 'HKCU:\\Software\\Classes\\AppUserModelId\\{APP_ID}'; "
                "if (-not (Test-Path $k)) { New-Item -Path $k -Force | Out-Null }; "
                "Set-ItemProperty -Path $k -Name DisplayName -Value 'Lorota Converter'; "
                + (f"Set-ItemProperty -Path $k -Name IconUri -Value '{str(icon)}'; " if icon.exists() else "")
                + "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null; "
                "[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null; "
                "$x = New-Object Windows.Data.Xml.Dom.XmlDocument; "
                f"$x.LoadXml('<toast><visual><binding template=\"ToastGeneric\"><text>{esc(title)}</text><text>{esc(body)}</text></binding></visual></toast>'); "
                f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{APP_ID}').Show([Windows.UI.Notifications.ToastNotification]::new($x))"
            )
            subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                           creationflags=subprocess.CREATE_NO_WINDOW, timeout=20, capture_output=True)
        elif IS_MAC:
            q = lambda x: x.replace("\\", "").replace('"', "'")
            subprocess.run(["osascript", "-e", f'display notification "{q(body)}" with title "{q(title)}"'], timeout=10)
    except Exception:  # noqa: BLE001
        pass


@app.post("/api/notify")
def notify():
    data = request.get_json(force=True)
    threading.Thread(target=notify_os, args=(str(data.get("title") or "Lorota Converter"), str(data.get("body") or "")), daemon=True).start()
    return jsonify(ok=True)


# ---------- abrir junto com o Windows ----------
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def autostart_cmd() -> str:
    return f'"{sys.executable}" --minimizado'


@app.get("/api/autostart")
def get_autostart():
    if not (IS_WIN and FROZEN):
        return jsonify(supported=False, on=False)
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            val, _ = winreg.QueryValueEx(k, "Lorota Converter")
        return jsonify(supported=True, on=bool(val))
    except OSError:
        return jsonify(supported=True, on=False)


@app.post("/api/autostart")
def set_autostart():
    if not (IS_WIN and FROZEN):
        return jsonify(error="Só funciona no app instalado no Windows."), 400
    import winreg
    on = bool(request.get_json(force=True).get("on"))
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
        if on:
            winreg.SetValueEx(k, "Lorota Converter", 0, winreg.REG_SZ, autostart_cmd())
        else:
            try:
                winreg.DeleteValue(k, "Lorota Converter")
            except OSError:
                pass
    return get_autostart()


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/download")
def start_download():
    data = request.get_json(force=True)
    url = (data.get("url") or "").strip()
    quality = str(data.get("quality") or "320")
    if quality not in {"128", "192", "256", "320"}:
        quality = "320"
    fmt = data.get("format") if data.get("format") in {*DOWNLOAD_AUDIO, *VIDEO_FORMATS} else "mp3"
    res = str(data.get("res") or "1080")
    if res not in {"max", "1080", "720", "480"}:
        res = "1080"
    if not url.startswith(("http://", "https://")):
        return jsonify(error="Cole um link válido (http/https)."), 400

    if BEATPORT_ANY.match(url):  # de lá só viria a prévia; a aba Converter busca a música pelo nome
        return jsonify(error="Links do Beatport funcionam na aba Converter: cole lá e escolha a música."), 400

    # Playlist/álbum do Spotify: vira um item por música
    url = resolve_spotify_link(url)
    try:
        coll = spotify_collection(url)
    except Exception as e:  # noqa: BLE001
        return jsonify(error=str(e) if isinstance(e, RuntimeError) else "Não consegui abrir essa playlist do Spotify."), 400
    if not coll and is_collection(url):  # playlist/álbum do YouTube, SoundCloud, Bandcamp...
        try:
            coll = expand_collection(url)
        except Exception as e:  # noqa: BLE001
            if isinstance(e, RuntimeError) and not str(e).startswith("ERROR"):
                return jsonify(error=str(e)), 400
            return jsonify(error="Não consegui abrir essa playlist. Confira se o link está certo e se ela é pública."), 400
    skip = conv_opts()["skip_dupes"] and not data.get("force")
    if coll:
        created, skipped = [], 0
        for i, t in enumerate(coll["tracks"]):
            if skip and find_done(t["url"], fmt):
                skipped += 1
                continue
            created.append(new_job(t["url"], quality, fmt, res, title=t["title"],
                                   extra={"folder": coll["name"], "album": coll["name"], "track": i + 1}))
        return jsonify(playlist=coll["name"], kind=coll["kind"], jobs=created, skipped=skipped)

    dup = find_done(url, fmt) if skip else None
    if dup:
        return jsonify(duplicate={k: dup.get(k) for k in ("id", "title", "file", "path")})
    return jsonify(new_job(url, quality, fmt, res))


def new_job(url: str, quality: str, fmt: str, res: str, title: str | None = None, extra: dict | None = None) -> dict:
    job_id = uuid.uuid4().hex[:10]
    with lock:
        jobs[job_id] = {"id": job_id, "url": url, "status": "na fila", "progress": 0, "title": title or url,
                        "format": fmt, "quality": quality, "res": res, "created": time.time(), "downloaded": False, **(extra or {})}
        job = dict(jobs[job_id])
    threading.Thread(target=run_job, args=(job_id, url, quality, fmt, res), daemon=True).start()
    return job


@app.post("/api/retry/<job_id>")
def retry_job(job_id):
    with lock:
        job = jobs.get(job_id)
        if not job or job.get("status") != "erro":
            return jsonify(error="Nada pra tentar de novo."), 400
        job.update(status="na fila", error=None, progress=0)
    shutil.rmtree(DOWNLOADS / job_id, ignore_errors=True)
    args = (job_id, job["url"], job.get("quality", "320"), job.get("format", "mp3"), job.get("res", "1080"))
    threading.Thread(target=run_job, args=args, daemon=True).start()
    return jsonify(job)


@app.get("/api/jobs")
def list_jobs():
    with lock:
        return jsonify(sorted(jobs.values(), key=lambda j: j.get("created", 0)))


@app.get("/api/jobs/<job_id>")
def job_status(job_id):
    with lock:
        job = jobs.get(job_id)
    return (jsonify(job), 200) if job else (jsonify(error="não encontrado"), 404)


@app.delete("/api/jobs/<job_id>")
def delete_job(job_id):
    """Tira o item da lista. O arquivo pronto continua na pasta (só some o temporário)."""
    with lock:
        job = jobs.pop(job_id, None)
        missing_jobs[:] = [j for j in missing_jobs if j["id"] != job_id]
    if job:
        shutil.rmtree(DOWNLOADS / job_id, ignore_errors=True)
        save_jobs()
    return jsonify(ok=True)


@app.get("/api/settings")
def get_settings():
    folder = save_dir()
    return jsonify(save_folder=str(folder), is_default=(folder == DEFAULT_SAVE), opts=conv_opts(),
                   yt_login=yt_cookie_file().exists())


@app.post("/api/youtube-logout")
def youtube_logout():
    with _cookie_lock:
        yt_cookie_file().unlink(missing_ok=True)
    return jsonify(ok=True)


@app.post("/api/settings")
def set_settings():
    data = request.get_json(force=True)
    settings = load_settings()
    if data.get("seen_version"):  # viu as Novidades desta versão
        settings["seen_version"] = APP_VERSION
        save_settings(settings)
        return jsonify(ok=True)
    if isinstance(data.get("opts"), dict):  # só as opções do Converter
        settings["opts"] = {**conv_opts(), **{k: bool(v) for k, v in data["opts"].items() if k in OPTS_DEFAULT}}
        save_settings(settings)
        return get_settings()
    if data.get("reset"):
        settings.pop("save_folder", None)
    else:
        folder = Path(data.get("save_folder") or "")
        if not folder.is_dir():
            return jsonify(error="Pasta não encontrada."), 400
        settings["save_folder"] = str(folder)
    save_settings(settings)
    return get_settings()


def ready_jobs(ids) -> list[dict]:
    with lock:
        return [jobs[i] for i in ids if i in jobs and jobs[i].get("status") == "pronto" and job_path(jobs[i]).exists()]


def unique_name(name: str, used: set, folder: Path | None = None) -> str:
    """Evita sobrescrever: "Música.mp3" -> "Música (2).mp3"."""
    stem, ext = os.path.splitext(name)
    n, cand = 1, name
    while cand.lower() in used or (folder and (folder / cand).exists()):
        n += 1
        cand = f"{stem} ({n}){ext}"
    used.add(cand.lower())
    return cand


def mark_downloaded(items):
    with lock:
        for j in items:
            j["downloaded"] = True
    save_jobs()


@app.post("/api/export")
def export_files():
    """Janela do app: copia os arquivos escolhidos para uma pasta de uma vez só."""
    data = request.get_json(force=True)
    dest = Path(data.get("dest") or "")
    items = ready_jobs(data.get("ids") or [])
    if not items:
        return jsonify(error="Nenhum arquivo pronto selecionado."), 400
    if not dest.is_dir():
        return jsonify(error="Pasta de destino não encontrada."), 400
    used: set = set()
    for j in items:
        shutil.copy2(job_path(j), dest / unique_name(j["file"], used, dest))
    mark_downloaded(items)
    show_in_folder(dest)
    return jsonify(ok=True, count=len(items), dest=str(dest))


@app.get("/api/zip")
def zip_files():
    """Modo navegador: entrega os arquivos escolhidos num .zip só."""
    items = ready_jobs((request.args.get("ids") or "").split(","))
    if not items:
        return jsonify(error="Nenhum arquivo pronto selecionado."), 400
    zdir = DOWNLOADS / "_zips"
    shutil.rmtree(zdir, ignore_errors=True)  # limpa zips de vezes anteriores
    zdir.mkdir()
    zpath = zdir / f"Lorota-{time.strftime('%Y-%m-%d_%H-%M')}.zip"
    used: set = set()
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as z:  # áudio/vídeo já é comprimido
        for j in items:
            z.write(job_path(j), unique_name(j["file"], used))
    mark_downloaded(items)
    return send_file(zpath, as_attachment=True, download_name=zpath.name)


@app.get("/api/file/<job_id>")
def get_file(job_id):
    job = jobs.get(job_id)
    if not job or job.get("status") != "pronto":
        return jsonify(error="Arquivo não disponível"), 404
    mark_downloaded([job])
    return send_file(job_path(job), as_attachment=True, download_name=job["file"])


@app.post("/api/reveal/<job_id>")
def reveal(job_id):
    """Mostra o arquivo na pasta (ou abre a pasta onde os arquivos são salvos)."""
    job = jobs.get(job_id)
    if job and job.get("status") == "pronto" and job_path(job).exists():
        show_in_folder(job_path(job), select=True)
    else:
        show_in_folder(save_dir())
    return jsonify(ok=True)



# ---------- editor de áudio ----------
AUDIO_FORMATS = {"mp3", "wav", "flac", "m4a"}
PEAK_RATE = 16000          # amostras por segundo usadas só para desenhar a onda
_peaks_cache: dict = {}    # (id, mtime) -> {"duration", "peaks"}


def run_ffmpeg(args: list, **kw) -> subprocess.CompletedProcess:
    flags = subprocess.CREATE_NO_WINDOW if IS_WIN else 0
    return subprocess.run([FFMPEG or "ffmpeg", "-hide_banner", *args], creationflags=flags, **kw)


def media_duration(path: Path) -> float:
    """Duração em segundos, lida do cabeçalho pelo ffmpeg."""
    err = run_ffmpeg(["-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", err)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0


def audio_peaks(path: Path, n: int) -> dict:
    """Mínimo e máximo de cada pedacinho do áudio (n pedaços) para desenhar a onda."""
    from array import array

    est = max(media_duration(path), 0.1)
    bucket = max(1, int(est * PEAK_RATE / n))
    flags = subprocess.CREATE_NO_WINDOW if IS_WIN else 0
    proc = subprocess.Popen(
        [FFMPEG or "ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(PEAK_RATE), "-f", "s16le", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=flags)
    peaks, total, rest = [], 0, b""
    size = bucket * 2
    while True:
        chunk = proc.stdout.read(size * 64)
        if not chunk:
            break
        data = rest + chunk
        cut = len(data) - len(data) % size
        rest = data[cut:]
        for i in range(0, cut, size):
            a = array("h", data[i:i + size])
            peaks += (min(a) >> 8, max(a) >> 8)
            total += len(a)
    if len(rest) >= 2:
        a = array("h", rest[:len(rest) - len(rest) % 2])
        peaks += (min(a) >> 8, max(a) >> 8)
        total += len(a)
    proc.wait()
    if not total:
        return {"duration": round(est, 3), "peaks": []}
    return {"duration": round(total / PEAK_RATE, 3), "peaks": peaks}


def editable_job(job_id: str) -> dict | None:
    with lock:
        job = jobs.get(job_id)
    if job and job.get("status") == "pronto" and job_path(job).exists():
        return job
    return None


@app.get("/api/media/<job_id>")
def media(job_id):
    """Entrega o arquivo para tocar dentro do app (aceita pedaços, então dá pra pular no meio)."""
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    return send_file(job_path(job), conditional=True)


@app.get("/api/peaks/<job_id>")
def peaks(job_id):
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    n = min(max(int(request.args.get("n", 4000)), 100), 20000)
    path = job_path(job)
    key = (job_id, path.stat().st_mtime, n)
    if key not in _peaks_cache:
        while len(_peaks_cache) >= 4:  # guarda só as últimas ondas (os dois decks do DJ + o editor)
            _peaks_cache.pop(next(iter(_peaks_cache)))
        _peaks_cache[key] = audio_peaks(path, n)
    return jsonify(_peaks_cache[key])


def edit_filter(dur: float, start: float, end: float, mode: str, fade_in: float, fade_out: float) -> tuple[str, float]:
    """Monta o filtro do ffmpeg (corte + fades). Devolve o filtro e a duração final."""
    start, end = max(0.0, min(start, dur)), max(0.0, min(end, dur))
    if end < start:
        start, end = end, start
    has_sel = end - start >= 0.05
    if mode == "keep" and has_sel:
        graph, new = f"[0:a]atrim=start={start:.4f}:end={end:.4f},asetpts=PTS-STARTPTS", end - start
    elif mode == "delete" and has_sel:
        before, after = start > 0.02, dur - end > 0.02
        if before and after:
            xf = 0.015  # emenda com um crossfade curtinho para não dar estalo
            graph = (f"[0:a]asplit=2[p][q];[p]atrim=end={start:.4f},asetpts=PTS-STARTPTS[a];"
                     f"[q]atrim=start={end:.4f},asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d={xf}:c1=tri:c2=tri")
            new = dur - (end - start) - xf
        elif before:
            graph, new = f"[0:a]atrim=end={start:.4f},asetpts=PTS-STARTPTS", start
        elif after:
            graph, new = f"[0:a]atrim=start={end:.4f},asetpts=PTS-STARTPTS", dur - end
        else:
            raise ValueError("Não dá para apagar a música inteira.")
    else:
        graph, new = "[0:a]anull", dur
    fade_in, fade_out = min(max(fade_in, 0), new / 2), min(max(fade_out, 0), new / 2)
    if fade_in > 0:
        graph += f",afade=t=in:st=0:d={fade_in:.3f}"
    if fade_out > 0:
        graph += f",afade=t=out:st={new - fade_out:.4f}:d={fade_out:.3f}"
    return graph, new


_has_rubberband: list = []


def has_rubberband() -> bool:
    """O ffmpeg tem o rubberband (muda tom/velocidade com mais qualidade)?"""
    if not _has_rubberband:
        out = run_ffmpeg(["-hide_banner", "-filters"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
        _has_rubberband.append(" rubberband " in out)
    return _has_rubberband[0]


def audio_specs(path: Path) -> tuple[int, int]:
    """Taxa de amostragem e número de canais do primeiro áudio."""
    a = probe(path)["audio"]
    sr = re.search(r"(\d+) Hz", a)
    ch = 1 if re.search(r"\bmono\b", a) else 2
    return (int(sr[1]) if sr else 44100), ch


def fx_chain(graph: str, path: Path, pitch: float = 0, tempo: float = 1, karaoke: bool = False) -> str:
    """Acrescenta ao filtro: tirar a voz (karaokê), mudar o tom (semitons) e a velocidade sem virar esquilo."""
    if karaoke:
        # a voz costuma estar no meio do estéreo: cancela o meio (L-R) e devolve o grave, que também fica no meio
        graph += ("[kin];[kin]asplit=2[kl][kh];[kl]lowpass=f=170,lowpass=f=170[klo];"
                  "[kh]highpass=f=170,highpass=f=170,pan=stereo|c0=c0-c1|c1=c1-c0[khi];[klo][khi]amix=inputs=2:normalize=0")
    if pitch or abs(tempo - 1) > 0.001:
        k = 2 ** (pitch / 12)
        if has_rubberband():
            graph += f",rubberband=pitch={k:.6f}:tempo={tempo:.4f}:formant=preserved:pitchq=quality"
        else:
            sr, _ = audio_specs(path)
            if pitch:
                graph += f",asetrate={sr * k:.0f},aresample={sr}"
            t = tempo / k if pitch else tempo  # o asetrate também mudou a velocidade: compensa
            while t > 2:
                graph += ",atempo=2"; t /= 2
            while t < 0.5:
                graph += ",atempo=0.5"; t /= 0.5
            graph += f",atempo={t:.5f}"
    return graph


@app.post("/api/edit/<job_id>")
def edit_audio(job_id):
    """Salva uma cópia editada (corte, fades, volume) ao lado do original. O original não muda."""
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    fmt = job.get("format", "mp3")
    if fmt not in AUDIO_FORMATS:
        return jsonify(error="O editor de áudio funciona com MP3, WAV, FLAC e M4A."), 400
    data = request.get_json(force=True)
    src = job_path(job)
    dur = media_duration(src)
    try:
        graph, _ = edit_filter(dur, float(data.get("start") or 0), float(data.get("end") or dur),
                               data.get("mode", "keep"), float(data.get("fade_in") or 0), float(data.get("fade_out") or 0))
        gain = max(-24.0, min(24.0, float(data.get("gain") or 0)))
        pitch = max(-12.0, min(12.0, float(data.get("pitch") or 0)))
        tempo = max(0.5, min(2.0, float(data.get("tempo") or 1)))
    except ValueError as e:
        return jsonify(error=str(e) if "música" in str(e) else "Valores de edição inválidos."), 400
    karaoke = bool(data.get("karaoke"))
    if karaoke and audio_specs(src)[1] < 2:
        return jsonify(error="Para tirar a voz a música precisa ser estéreo (esta é mono)."), 400
    graph = fx_chain(graph, src, pitch, tempo, karaoke)

    if data.get("normalize"):
        # 1ª passada: mede o pico do resultado; 2ª: sobe/desce o volume para o pico ficar em -0,3 dB
        err = run_ffmpeg(["-i", str(src), "-filter_complex", graph + ",volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
        m = re.search(r"max_volume: (-?[\d.]+) dB", err)
        gain = -0.3 - float(m[1]) if m else 0.0
    if abs(gain) >= 0.05:
        graph += f",volume={gain:.2f}dB"
    graph += "[out]"

    folder = src.parent
    what = "sem voz" if karaoke else "editado"
    out = folder / unique_name(f"{src.stem} ({what}){src.suffix}", set(), folder)
    tmp = folder / f".{out.stem}.editando{out.suffix}"
    args = ["-y", "-v", "error", "-i", str(src), "-filter_complex", graph, "-map", "[out]"]
    if fmt == "mp3":
        args += ["-map", "0:v?", "-c:v", "copy", "-disposition:v", "attached_pic",
                 "-c:a", "libmp3lame", "-b:a", f"{job.get('quality') or '320'}k",
                 "-map_metadata", "0", "-id3v2_version", "3"]
    elif fmt == "m4a":
        args += ["-map", "0:v?", "-c:v", "copy", "-disposition:v", "attached_pic",
                 "-c:a", "aac", "-b:a", f"{job.get('quality') or '256'}k", "-map_metadata", "0"]
    elif fmt == "flac":
        args += ["-map", "0:v?", "-c:v", "copy", "-disposition:v", "attached_pic", "-c:a", "flac", "-map_metadata", "0"]
    else:
        args += ["-c:a", "pcm_s24le", "-map_metadata", "0"]
    result = run_ffmpeg(args + [str(tmp)], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if result.returncode != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        return jsonify(error="Não deu para salvar a edição. " + (result.stderr.strip().splitlines() or [""])[-1][:200]), 500
    tmp.replace(out)

    new_id = uuid.uuid4().hex[:10]
    new = {**job, "id": new_id, "file": out.name, "path": str(out), "size": out.stat().st_size,
           "title": f"{job.get('title') or src.stem} ({what})", "created": time.time(),
           "downloaded": False, "edited_from": job_id}
    with lock:
        jobs[new_id] = new
    save_jobs()
    return jsonify(new)


@app.post("/api/ringtone/<job_id>")
def ringtone(job_id):
    """Toque de celular: trecho de até 40 s com entrada/saída suaves. iPhone = .m4r (AAC), Android = .mp3."""
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    data = request.get_json(force=True)
    src = job_path(job)
    dur = media_duration(src)
    try:
        start = max(0.0, min(float(data.get("start") or 0), dur))
        end = float(data.get("end") or 0) or min(dur, start + 30)
    except ValueError:
        return jsonify(error="Trecho inválido."), 400
    end = max(start + 1, min(end, dur, start + 40))
    length = end - start
    iphone = data.get("target") != "android"
    fi, fo = min(0.4, length / 4), min(1.5, length / 3)
    af = f"afade=t=in:st=0:d={fi:.2f},afade=t=out:st={length - fo:.3f}:d={fo:.2f}"
    folder = src.parent
    ext = ".m4r" if iphone else ".mp3"
    out = folder / unique_name(f"{src.stem} (toque){ext}", set(), folder)
    tmp = folder / f".{out.stem}.editando{'.m4a' if iphone else ext}"
    args = ["-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", str(src), "-map", "0:a:0", "-af", af]
    args += (["-c:a", "aac", "-b:a", "256k", "-f", "ipod"] if iphone else ["-c:a", "libmp3lame", "-b:a", "256k", "-id3v2_version", "3"])
    args += ["-metadata", f"title={(job.get('title') or src.stem)[:80]} (toque)", str(tmp)]
    r = run_ffmpeg(args, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if r.returncode != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        return jsonify(error="Não deu para fazer o toque. " + (r.stderr.strip().splitlines() or [""])[-1][:200]), 500
    tmp.replace(out)
    new_id = uuid.uuid4().hex[:10]
    new = {**job, "id": new_id, "file": out.name, "path": str(out), "size": out.stat().st_size,
           "title": f"{job.get('title') or src.stem} (toque)", "format": "m4r" if iphone else "mp3",
           "created": time.time(), "downloaded": False, "edited_from": job_id}
    for k in ("cues", "bpm", "beat", "key", "camelot", "energy", "duration"):
        new.pop(k, None)
    with lock:
        jobs[new_id] = new
    save_jobs()
    return jsonify(new)


# ---------- editor de vídeo ----------
_thumb_cache: dict = {}
_proxy_lock = threading.Lock()
PROXY_DIR = DOWNLOADS / "_previa"
shutil.rmtree(PROXY_DIR, ignore_errors=True)  # prévias de vezes anteriores

# codificadores de cada formato de vídeo (quando precisa recodificar)
VIDEO_CODECS = {
    "mp4": ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"],
    "mov": ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"],
    "mkv": ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k"],
    "webm": ["-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", "-deadline", "realtime", "-cpu-used", "8", "-row-mt", "1",
             "-c:a", "libopus", "-b:a", "160k"],
    "avi": ["-c:v", "mpeg4", "-q:v", "2", "-c:a", "libmp3lame", "-b:a", "192k"],
}
ASPECTS = {"9:16": "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)'", "1:1": "crop='min(iw,ih)':'min(iw,ih)'",
           # vídeo inteiro no meio, com ele mesmo desfocado preenchendo o fundo (nada é cortado)
           "9:16b": ("[vb];[vb]split=2[vb1][vb2];[vb1]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                     "boxblur=24:2,eq=brightness=-0.08[vbg];[vb2]scale=1080:1920:force_original_aspect_ratio=decrease[vfg];"
                     "[vbg][vfg]overlay=(W-w)/2:(H-h)/2")}
ROTATIONS = {90: "transpose=1", 180: "transpose=1,transpose=1", 270: "transpose=2"}


def media_info(path: Path) -> dict:
    err = run_ffmpeg(["-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", err)
    dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0
    streams = [l for l in err.splitlines() if l.strip().startswith("Stream #")]
    return {
        "duration": dur,
        "has_audio": any("Audio:" in l for l in streams),
        "has_video": any("Video:" in l and "attached pic" not in l for l in streams),
    }


@app.get("/api/thumb/<job_id>/<int:i>")
def thumb(job_id, i):
    """Miniatura i (de n) do vídeo, para a linha do tempo."""
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    n = min(max(int(request.args.get("n", 16)), 1), 60)
    key = (job_id, i, n)
    if key not in _thumb_cache:
        src = job_path(job)
        dur = max(media_duration(src), 0.1)
        t = (min(i, n - 1) + 0.5) * dur / n
        out = run_ffmpeg(["-v", "error", "-ss", f"{t:.3f}", "-i", str(src), "-map", "0:v:0", "-frames:v", "1",
                          "-vf", "scale=-2:90", "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "5", "-"],
                         capture_output=True).stdout
        if len(_thumb_cache) > 400:
            _thumb_cache.clear()
        _thumb_cache[key] = out
    data = _thumb_cache[key]
    if not data:
        return jsonify(error="Sem imagem"), 404
    return app.response_class(data, mimetype="image/jpeg")


@app.get("/api/proxy/<job_id>")
def proxy(job_id):
    """Prévia leve em MP4 para vídeos que a janela não consegue tocar direto (AVI, alguns MKV/WEBM)."""
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    out = PROXY_DIR / f"{job_id}.mp4"
    with _proxy_lock:
        if not out.exists():
            PROXY_DIR.mkdir(parents=True, exist_ok=True)
            tmp = PROXY_DIR / f"{job_id}.tmp.mp4"
            r = run_ffmpeg(["-y", "-v", "error", "-i", str(job_path(job)), "-map", "0:v:0", "-map", "0:a:0?",
                            "-vf", "scale=-2:'min(480,ih)':flags=fast_bilinear,format=yuv420p",
                            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30", "-c:a", "aac", "-b:a", "128k",
                            "-movflags", "+faststart", str(tmp)], capture_output=True)
            if r.returncode != 0 or not tmp.exists():
                tmp.unlink(missing_ok=True)
                return jsonify(error="Não deu para preparar a prévia."), 500
            tmp.replace(out)
    return send_file(out, conditional=True, mimetype="video/mp4")


def kept_segments(dur: float, start: float, end: float, mode: str) -> list[tuple[float, float]]:
    """Pedaços do arquivo que ficam depois do corte."""
    start, end = max(0.0, min(start, dur)), max(0.0, min(end, dur))
    if end < start:
        start, end = end, start
    if end - start < 0.05:
        return [(0.0, dur)]
    if mode == "keep":
        return [(start, end)]
    segs = [(a, b) for a, b in ((0.0, start), (end, dur)) if b - a > 0.02]
    if not segs:
        raise ValueError("Não dá para apagar o vídeo inteiro.")
    return segs


def cut_graph(segs, video: bool, audio: bool) -> tuple[str, str, str]:
    """Filtro de corte. Devolve (filtros iniciais, cadeia do vídeo, cadeia do áudio)."""
    if len(segs) == 1:
        a, b = segs[0]
        v = f"[0:v:0]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS" if video else ""
        au = f"[0:a:0]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS" if audio else ""
        return "", v, au
    n, pre, ins = len(segs), [], ""
    if video:
        pre.append(f"[0:v:0]split={n}" + "".join(f"[v{i}]" for i in range(n)))
    if audio:
        pre.append(f"[0:a:0]asplit={n}" + "".join(f"[a{i}]" for i in range(n)))
    for i, (a, b) in enumerate(segs):
        if video:
            pre.append(f"[v{i}]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[vs{i}]")
            ins += f"[vs{i}]"
        if audio:
            pre.append(f"[a{i}]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS[as{i}]")
            ins += f"[as{i}]"
    pre.append(f"{ins}concat=n={n}:v={int(video)}:a={int(audio)}" + ("[vc]" if video else "") + ("[ac]" if audio else ""))
    return ";".join(pre), ("[vc]null" if video else ""), ("[ac]anull" if audio else "")


def _render(new_id: str, args: list, out: Path, tmp: Path, length: float, fail: str = "Não deu para salvar a edição.",
            done: dict | None = None, cleanup: Path | None = None):
    """Roda o ffmpeg em segundo plano, atualizando a porcentagem do item."""
    try:
        _render_run(new_id, args, out, tmp, length, fail, done or {})
    finally:
        if cleanup:
            cleanup.unlink(missing_ok=True)


def _render_run(new_id, args, out, tmp, length, fail, done):
    flags = subprocess.CREATE_NO_WINDOW if IS_WIN else 0
    try:
        proc = subprocess.Popen([FFMPEG or "ffmpeg", "-hide_banner", "-progress", "pipe:1", "-nostats", *args],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="ignore",
                                creationflags=flags)
        err_lines: list = []
        threading.Thread(target=lambda: err_lines.extend(proc.stderr), daemon=True).start()
        last = 0.0
        for line in proc.stdout:
            if line.startswith("out_time_us=") and line[12:].strip().isdigit() and time.time() - last > 0.4:
                last = time.time()
                update(new_id, progress=max(1, min(99, int(int(line[12:]) / 1e6 / max(length, 0.1) * 100))))
        proc.wait()
        if proc.returncode != 0 or not tmp.exists():
            msg = (err_lines[-1].strip() if err_lines else "")[:200]
            raise RuntimeError(msg or "o ffmpeg parou no meio")
        tmp.replace(out)
        update(new_id, status="pronto", progress=100, path=str(out), size=out.stat().st_size, **done)
    except Exception as e:  # noqa: BLE001
        tmp.unlink(missing_ok=True)
        update(new_id, status="erro", error=f"{fail} {e}")


@app.post("/api/edit-video/<job_id>")
def edit_video(job_id):
    """Salva uma cópia editada do vídeo (ou só o áudio do trecho em MP3). Roda em segundo plano."""
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    fmt = job.get("format", "mp4")
    if fmt not in VIDEO_FORMATS:
        return jsonify(error="O editor de vídeo funciona com MP4, MOV, MKV, WEBM e AVI."), 400
    data = request.get_json(force=True)
    src = job_path(job)
    info = media_info(src)
    dur = info["duration"]
    audio_only = bool(data.get("audio_only"))
    try:
        segs = kept_segments(dur, float(data.get("start") or 0), float(data.get("end") or dur), data.get("mode", "keep"))
        fade_in, fade_out = float(data.get("fade_in") or 0), float(data.get("fade_out") or 0)
        gain = max(-24.0, min(24.0, float(data.get("gain") or 0)))
        rotate = int(data.get("rotate") or 0) % 360
    except ValueError as e:
        return jsonify(error=str(e) if "vídeo" in str(e) else "Valores de edição inválidos."), 400
    aspect = data.get("aspect") if data.get("aspect") in ASPECTS else "orig"
    mute, normalize = bool(data.get("mute")), bool(data.get("normalize"))
    has_audio = info["has_audio"] and not (mute and not audio_only)
    if audio_only and not info["has_audio"]:
        return jsonify(error="Este vídeo não tem som."), 400
    length = sum(b - a for a, b in segs)
    fade_in, fade_out = min(max(fade_in, 0), length / 2), min(max(fade_out, 0), length / 2)

    folder = src.parent
    if audio_only:
        out = folder / unique_name(f"{src.stem} (trecho).mp3", set(), folder)
    else:
        out = folder / unique_name(f"{src.stem} (editado){src.suffix}", set(), folder)
    tmp = folder / f".{out.stem}.editando{out.suffix}"

    simple = (len(segs) == 1 and rotate == 0 and aspect == "orig" and not fade_in and not fade_out
              and not gain and not normalize)
    if data.get("fast") and simple and not audio_only:
        # corte rápido: copia sem recodificar (corta no quadro-chave mais próximo)
        a, b = segs[0]
        args = ["-y", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src), "-map", "0:v:0"]
        args += ["-an"] if mute else ["-map", "0:a:0?"]
        args += ["-c", "copy", "-avoid_negative_ts", "make_zero", "-map_metadata", "0", str(tmp)]
    else:
        pre, vchain, achain = cut_graph(segs, video=not audio_only, audio=has_audio)
        if vchain:
            if rotate in ROTATIONS:
                vchain += "," + ROTATIONS[rotate]
            if aspect in ASPECTS:
                f = ASPECTS[aspect]
                vchain += f if f.startswith("[") else "," + f
            vchain += ",scale=trunc(iw/2)*2:trunc(ih/2)*2"
            if fade_in:
                vchain += f",fade=t=in:st=0:d={fade_in:.3f}"
            if fade_out:
                vchain += f",fade=t=out:st={length - fade_out:.4f}:d={fade_out:.3f}"
            vchain += ",format=yuv420p[vout]"
        if achain:
            if fade_in:
                achain += f",afade=t=in:st=0:d={fade_in:.3f}"
            if fade_out:
                achain += f",afade=t=out:st={length - fade_out:.4f}:d={fade_out:.3f}"
            if normalize:
                # mede o pico do som já cortado e ajusta para ficar em -0,3 dB
                apre, _, ameas = cut_graph(segs, video=False, audio=True)
                graph = ";".join(x for x in (apre, ameas + ",volumedetect") if x)
                err = run_ffmpeg(["-i", str(src), "-filter_complex", graph, "-f", "null", "-"],
                                 capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
                m = re.search(r"max_volume: (-?[\d.]+) dB", err)
                gain = -0.3 - float(m[1]) if m else 0.0
            if abs(gain) >= 0.05:
                achain += f",volume={gain:.2f}dB"
            achain += "[aout]"
        graph = ";".join(x for x in (pre, vchain, achain) if x)
        args = ["-y", "-v", "error", "-i", str(src), "-filter_complex", graph]
        if vchain:
            args += ["-map", "[vout]"]
        if achain:
            args += ["-map", "[aout]"]
        if audio_only:
            args += ["-c:a", "libmp3lame", "-b:a", "320k", "-id3v2_version", "3", "-map_metadata", "0"]
        else:
            args += VIDEO_CODECS[fmt] + ["-map_metadata", "0"]
        args.append(str(tmp))

    new_id = uuid.uuid4().hex[:10]
    new = {**job, "id": new_id, "file": out.name, "path": str(out), "size": 0, "status": "editando", "progress": 0,
           "title": f"{job.get('title') or src.stem} ({'trecho' if audio_only else 'editado'})",
           "format": "mp3" if audio_only else fmt, "quality": "320" if audio_only else job.get("quality"),
           "created": time.time(), "downloaded": False, "edited_from": job_id, "error": None}
    with lock:
        jobs[new_id] = new
    threading.Thread(target=_render, args=(new_id, args, out, tmp, length), daemon=True).start()
    return jsonify(new)


@app.post("/api/gif/<job_id>")
def make_gif(job_id):
    """GIF do trecho marcado (até 20 s), com paleta própria para ficar bonito e leve."""
    job = editable_job(job_id)
    if not job or job.get("format") not in VIDEO_FORMATS:
        return jsonify(error="O GIF sai de um vídeo."), 400
    data = request.get_json(force=True)
    src = job_path(job)
    dur = media_duration(src)
    try:
        start = max(0.0, min(float(data.get("start") or 0), dur))
        end = float(data.get("end") or 0) or min(dur, start + 5)
        width = int(data.get("width") or 480)
        fps = int(data.get("fps") or 12)
        rotate = int(data.get("rotate") or 0) % 360
    except ValueError:
        return jsonify(error="Trecho inválido."), 400
    if end - start > 20.05:
        return jsonify(error="O GIF pode ter no máximo 20 segundos: marque um trecho menor."), 400
    end = max(start + 0.3, min(end, dur))
    width, fps = max(160, min(width, 720)), max(5, min(fps, 24))
    aspect = data.get("aspect") if data.get("aspect") in ("9:16", "1:1") else "orig"
    chain = f"fps={fps}"
    if rotate in ROTATIONS:
        chain += "," + ROTATIONS[rotate]
    if aspect in ASPECTS:
        chain += "," + ASPECTS[aspect]
    chain += f",scale={width}:-2:flags=lanczos,split[g1][g2];[g1]palettegen=max_colors=192:stats_mode=diff[pal];[g2][pal]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"
    folder = src.parent
    out = folder / unique_name(f"{src.stem} (gif).gif", set(), folder)
    tmp = folder / f".{out.stem}.editando.gif"
    r = run_ffmpeg(["-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(src),
                    "-filter_complex", f"[0:v:0]{chain}", "-loop", "0", str(tmp)], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if r.returncode != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        return jsonify(error="Não deu para fazer o GIF. " + (r.stderr.strip().splitlines() or [""])[-1][:200]), 500
    tmp.replace(out)
    new_id = uuid.uuid4().hex[:10]
    new = {**job, "id": new_id, "file": out.name, "path": str(out), "size": out.stat().st_size,
           "title": f"{job.get('title') or src.stem} (GIF)", "format": "gif",
           "created": time.time(), "downloaded": False, "edited_from": job_id}
    with lock:
        jobs[new_id] = new
    save_jobs()
    return jsonify(new)


# ---------- arquivos do computador ----------
# MP3, WAV e os vídeos que o app já edita entram direto. Os outros formatos viram uma cópia
# que o editor entende: sem perdas vira WAV 24-bit, áudio comprimido vira MP3 320 e vídeo vira MP4.
IMPORT_NATIVE = {"mp3", "wav", *VIDEO_FORMATS}
IMPORT_CONVERT = {"flac": "wav", "aiff": "wav", "aif": "wav", "m4a": "mp3", "aac": "mp3", "ogg": "mp3", "oga": "mp3",
                  "opus": "mp3", "wma": "mp3", "m4v": "mp4", "wmv": "mp4", "flv": "mp4", "3gp": "mp4", "mpg": "mp4",
                  "mpeg": "mp4", "ts": "mp4", "mts": "mp4", "m2ts": "mp4", "vob": "mp4"}
IMPORT_EXTS = IMPORT_NATIVE | set(IMPORT_CONVERT)
IMPORT_TMP = DOWNLOADS / "_import"
shutil.rmtree(IMPORT_TMP, ignore_errors=True)  # envios que ficaram pela metade
_cover_cache: dict = {}


def probe(path: Path) -> dict:
    """Lê do cabeçalho: duração, o que o arquivo tem (som, imagem, capa), codecs e as etiquetas."""
    err = run_ffmpeg(["-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", err)
    streams = [ln for ln in err.splitlines() if ln.strip().startswith("Stream #")]
    audio = next((ln for ln in streams if "Audio:" in ln), "")
    video = next((ln for ln in streams if "Video:" in ln and "attached pic" not in ln), "")
    tags = {}
    for key, val in re.findall(r"^ {4}(title|artist|album_artist)\s*: (.+)$", err, re.M):
        tags.setdefault(key, val.strip())
    br = re.search(r"(\d+) kb/s", audio)
    return {"duration": int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0,
            "audio": audio, "video": video, "cover": any("attached pic" in ln for ln in streams),
            "tags": tags, "kbps": int(br[1]) if br else 0}


def clean_name(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", Path(name).name).strip(" .")
    return name or "arquivo"


def import_file(src: Path, temp: bool = False, name: str = "") -> dict:
    """Coloca um arquivo do computador na lista. Se o formato já é editável, usa o próprio
    arquivo, no lugar onde ele está; senão, converte uma cópia para a pasta escolhida."""
    name = name or src.name  # nome original (o envio fica guardado com outro nome até converter)
    stem, ext = Path(name).stem, src.suffix.lower().lstrip(".")
    if ext not in IMPORT_EXTS:
        raise ValueError(f"{name}: formato não suportado.")
    info = probe(src)
    target = IMPORT_CONVERT.get(ext, ext)
    is_video = target in VIDEO_FORMATS
    if not info["audio"] and not (is_video and info["video"]):
        raise ValueError(f"{name}: não tem som nem imagem que dê para abrir.")
    if is_video and not info["video"]:
        target, is_video = "mp3", False  # "vídeo" que só tem som (ex.: .m4v de áudio)
    job_id = uuid.uuid4().hex[:10]
    has_pic = info["cover"] or bool(info["video"])
    job = {"id": job_id, "url": "", "status": "pronto", "progress": 100,
           "title": info["tags"].get("title") or stem,
           "uploader": info["tags"].get("artist") or info["tags"].get("album_artist") or "Do computador",
           "format": target, "quality": "", "res": "", "created": time.time(), "downloaded": True,
           "file": src.name, "path": str(src), "size": src.stat().st_size, "imported": True}
    if target == "mp3":
        job["quality"] = str(min([128, 192, 256, 320], key=lambda q: abs(q - (info["kbps"] or 320))))
    thumb = {"thumbnail": f"/api/cover/{job_id}"} if has_pic else {}

    if ext == target:
        job.update(thumb)
        with lock:
            jobs[job_id] = job
        save_jobs()
        return job

    # formato que o editor não abre: converte uma cópia em segundo plano
    folder = save_dir()
    out = folder / unique_name(f"{stem}.{target}", set(), folder)
    tmp = folder / f".{out.stem}.importando{out.suffix}"
    args = ["-y", "-v", "error", "-i", str(src)]
    if target == "wav":
        args += ["-map", "0:a:0", "-c:a", "pcm_s24le", "-map_metadata", "0"]
    elif target == "mp3":
        if info["cover"] and not info["video"]:
            args += ["-map", "0:v:0", "-c:v", "mjpeg", "-disposition:v:0", "attached_pic"]
        args += ["-map", "0:a:0", "-c:a", "libmp3lame", "-b:a", "320k", "-map_metadata", "0", "-id3v2_version", "3"]
        job["quality"] = "320"
    else:
        vcopy = re.search(r"Video: h264\b", info["video"]) is not None
        args += ["-map", "0:v:0", "-map", "0:a:0?",
                 *(["-c:v", "copy"] if vcopy else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]),
                 *(["-c:a", "copy"] if re.search(r"Audio: (aac|mp3)\b", info["audio"]) else ["-c:a", "aac", "-b:a", "192k"]),
                 "-movflags", "+faststart"]
    args.append(str(tmp))
    job.update(status="convertendo", progress=0, file=out.name, path=str(out), size=0)
    with lock:
        jobs[job_id] = job
    threading.Thread(target=_render, args=(job_id, args, out, tmp, info["duration"]),
                     kwargs={"fail": "Não deu para converter o arquivo.", "done": thumb, "cleanup": src if temp else None},
                     daemon=True).start()
    return dict(job)


def import_guard():
    # o cabeçalho próprio obriga o navegador a pedir licença antes (CORS): um site qualquer
    # aberto no navegador não consegue mandar arquivos para o Lorota sozinho
    return request.headers.get("X-Lorota") == "1"


@app.post("/api/import")
def import_upload():
    """Recebe arquivos enviados pela página (arrastados ou escolhidos) e guarda na pasta escolhida."""
    if not import_guard():
        return jsonify(error="Pedido inválido"), 403
    files = request.files.getlist("files")
    if not files:
        return jsonify(error="Nenhum arquivo recebido."), 400
    folder = save_dir()
    out, errors = [], []
    for f in files:
        name = clean_name(f.filename or "arquivo")
        ext = Path(name).suffix.lower().lstrip(".")
        if ext not in IMPORT_EXTS:
            errors.append(f"{name}: formato não suportado.")
            continue
        native = ext in IMPORT_NATIVE
        if native:
            dest = folder / unique_name(name, set(), folder)
        else:
            IMPORT_TMP.mkdir(parents=True, exist_ok=True)
            dest = IMPORT_TMP / f"{uuid.uuid4().hex[:8]}_{name}"
        f.save(dest)
        try:
            out.append(import_file(dest, temp=not native, name=name))
        except ValueError as e:
            dest.unlink(missing_ok=True)
            errors.append(str(e))
    return jsonify(jobs=out, errors=errors), (200 if out else 400)


@app.post("/api/import-path")
def import_paths():
    """Na janela do app: usa os arquivos onde eles já estão, sem copiar."""
    if not import_guard() or not request.is_json:
        return jsonify(error="Pedido inválido"), 403
    out, errors = [], []
    for raw in (request.get_json().get("paths") or [])[:200]:
        p = Path(str(raw))
        if not p.is_file():
            errors.append(f"{p.name}: arquivo não encontrado.")
            continue
        with lock:
            same = next((j for j in jobs.values() if j.get("imported") and j.get("path") and Path(j["path"]) == p), None)
        if same:  # já está na lista
            out.append(same)
            continue
        try:
            out.append(import_file(p))
        except ValueError as e:
            errors.append(str(e))
    return jsonify(jobs=out, errors=errors), (200 if out else 400)


@app.get("/api/cover/<job_id>")
def cover(job_id):
    """Capa da música (a imagem guardada no arquivo) ou um quadro do vídeo."""
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    src = job_path(job)
    key = (job_id, str(src))
    if key not in _cover_cache:
        info = probe(src)
        seek = ["-ss", f"{info['duration'] * 0.1:.2f}"] if info["video"] else []
        r = run_ffmpeg(["-v", "error", *seek, "-i", str(src), "-map", "0:v:0", "-frames:v", "1", "-vf", "scale=-2:160",
                        "-f", "image2pipe", "-c:v", "mjpeg", "-q:v", "4", "-"], capture_output=True)
        if len(_cover_cache) > 300:
            _cover_cache.clear()
        _cover_cache[key] = r.stdout if r.returncode == 0 else b""
    data = _cover_cache[key]
    if not data:
        return jsonify(error="Sem capa"), 404
    return app.response_class(data, mimetype="image/jpeg", headers={"Cache-Control": "max-age=86400"})

# ---------- DJ ----------
BPM_RATE, BPM_FPS = 8000, 100  # som reduzido só para achar as batidas; 100 quadros por segundo


def detect_bpm(path: Path) -> dict:
    """Acha o BPM e onde cai a primeira batida (grade de batidas), sem bibliotecas extras."""
    import math
    from array import array
    from operator import mul

    flags = subprocess.CREATE_NO_WINDOW if IS_WIN else 0
    raw = subprocess.run(
        [FFMPEG or "ffmpeg", "-v", "error", "-t", "420", "-i", str(path), "-ac", "1", "-ar", str(BPM_RATE),
         "-af", "highpass=f=30,lowpass=f=4000", "-f", "s16le", "-"],
        capture_output=True, creationflags=flags).stdout
    a = array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    hop = BPM_RATE // BPM_FPS
    n = len(a) // hop
    if n < BPM_FPS * 8:  # menos de 8 segundos: não dá pra medir direito
        return {"bpm": 0, "beat": 0}
    # força de cada pedacinho (em escala de log, que segue melhor o ouvido) e quanto ela sobe
    env = [math.log1p(max(a[i * hop:(i + 1) * hop]) - min(a[i * hop:(i + 1) * hop])) for i in range(n)]
    onset = [0.0] + [max(0.0, env[i] - env[i - 1]) for i in range(1, n)]
    mean = sum(onset) / n
    o = [x - mean for x in onset]

    def ac(lag: int) -> float:
        return sum(map(mul, o, o[lag:])) / (n - lag) if 0 < lag < n else 0.0

    # 1) período aproximado entre 70 e 180 BPM, preferindo a faixa comum (~120)
    best_lag, best = 0, -1e18
    cache: dict = {}
    for lag in range(round(60 * BPM_FPS / 180), round(60 * BPM_FPS / 70) + 1):
        cache[lag] = v = ac(lag)
        bpm = 60 * BPM_FPS / lag
        score = v * math.exp(-0.5 * (math.log2(bpm / 120) / 0.9) ** 2)
        if score > best:
            best_lag, best = lag, score
    # 2) refina: acha o pico "entre" dois quadros e confirma olhando 2, 3 e 4 batidas adiante
    def vertex(vals: dict, peak: int) -> float:
        if peak - 1 not in vals or peak + 1 not in vals:
            return float(peak)
        y0, y1, y2 = vals[peak - 1], vals[peak], vals[peak + 1]
        den = y0 - 2 * y1 + y2
        return peak + (max(-0.5, min(0.5, 0.5 * (y0 - y2) / den)) if den else 0.0)

    period = vertex({L: cache.get(L, ac(L)) for L in (best_lag - 1, best_lag, best_lag + 1)}, best_lag)
    for m in (2, 3, 4):
        center = round(period * m)
        vals = {L: cache[L] if L in cache else ac(L) for L in range(center - 3, center + 4)}
        peak = max(vals, key=vals.get)
        if abs(peak - center) < 3:  # pico dentro da janela (não na borda)
            period = vertex(vals, peak) / m
    bpm = 60 * BPM_FPS / period
    while bpm < 70:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    period = 60 * BPM_FPS / bpm
    # 3) onde cai a batida: a fase em que as batidas mais "batem" com o som
    best_phase, best_sum = 0, -1.0
    for ph in range(int(period) + 1):
        s, k = 0.0, 0
        while True:
            idx = int(round(ph + k * period))
            if idx >= n:
                break
            s += onset[idx]
            k += 1
        if s > best_sum:
            best_phase, best_sum = ph, s
    return {"bpm": round(bpm, 1), "beat": round(best_phase / BPM_FPS, 3)}


@app.route("/api/bpm/<job_id>", methods=["GET", "POST"])
def bpm(job_id):
    job = editable_job(job_id)
    if not job:
        return jsonify(error="Arquivo não disponível"), 404
    if request.method == "POST":  # BPM acertado na mão (TAP, ×2, ÷2)
        data = request.get_json(force=True)
        try:
            value, beat = float(data.get("bpm")), float(data.get("beat") or 0)
        except (TypeError, ValueError):
            return jsonify(error="BPM inválido"), 400
        if not 20 <= value <= 300:
            return jsonify(error="BPM inválido"), 400
        info = {"bpm": round(value, 1), "beat": round(beat, 3)}
    elif job.get("bpm"):
        return jsonify(bpm=job["bpm"], beat=job.get("beat", 0))
    else:
        info = detect_bpm(job_path(job))
    with lock:
        if job_id in jobs:
            jobs[job_id].update(info)
    save_jobs()
    return jsonify(info)


@app.post("/api/mix")
def save_mix():
    """Recebe o mix gravado na aba DJ e salva em MP3 na pasta escolhida."""
    data = request.get_data()
    if len(data) < 2000:
        return jsonify(error="A gravação ficou vazia."), 400
    ctype = request.content_type or ""
    ext = ".webm" if "webm" in ctype else ".m4a" if "mp4" in ctype else ".ogg"
    raw = DOWNLOADS / f"_mix_{uuid.uuid4().hex[:8]}{ext}"
    raw.write_bytes(data)
    folder = save_dir()
    name = time.strftime("Mix Lorota %Y-%m-%d %Hh%M")
    out = folder / unique_name(f"{name}.mp3", set(), folder)
    r = run_ffmpeg(["-y", "-v", "error", "-i", str(raw), "-c:a", "libmp3lame", "-b:a", "320k",
                    "-metadata", f"title={name}", "-metadata", "artist=Lorota DJ", str(out)], capture_output=True)
    raw.unlink(missing_ok=True)
    if r.returncode != 0 or not out.exists():
        return jsonify(error="Não deu para salvar o mix."), 500
    job_id = uuid.uuid4().hex[:10]
    job = {"id": job_id, "url": "", "status": "pronto", "progress": 100, "title": name, "uploader": "Gravado no DJ",
           "format": "mp3", "quality": "320", "res": "", "created": time.time(), "downloaded": False,
           "file": out.name, "path": str(out), "size": out.stat().st_size, "edited_from": "mix"}
    with lock:
        jobs[job_id] = job
    save_jobs()
    return jsonify(job)

# ---------- preparar sets (aba DJ) ----------
# Como no Rekordbox/Serato: analisa BPM, tom e energia, marca cues, organiza sets em ordem e
# copia para o pendrive com os arquivos numerados (os CDJs e players mostram na ordem do nome),
# mais uma playlist .m3u8, um rekordbox.xml (com cues e grade de batidas) e as etiquetas
# (BPM, tom, cues do Serato) gravadas nas cópias.
SETS_FILE = DOWNLOADS / "sets.json"
MAJOR_NAMES = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
MINOR_NAMES = ["Cm", "C#m", "Dm", "Ebm", "Em", "Fm", "F#m", "Gm", "G#m", "Am", "Bbm", "Bm"]
# perfis de tom de Temperley (corpus Kostka-Payne): quanto cada nota "pesa" em cada tom
KEY_MAJOR = [0.748, 0.060, 0.488, 0.082, 0.670, 0.460, 0.096, 0.715, 0.104, 0.366, 0.057, 0.400]
KEY_MINOR = [0.712, 0.084, 0.474, 0.618, 0.049, 0.460, 0.105, 0.747, 0.404, 0.067, 0.133, 0.330]
CUE_COLORS = ["#e5354f", "#ff9a3c", "#ffd23c", "#b8ff5c", "#3de0ff", "#4c7dff", "#8b5cff", "#ff3d8b"]
TRACK_FIELDS = {"cues", "rating", "color", "comment", "energy", "key", "camelot"}


def camelot(pc: int, minor: bool) -> str:
    """Roda de Camelot: tons vizinhos (mesmo número, ±1, ou A↔B) combinam na mixagem."""
    n = (8 + 7 * (pc - (9 if minor else 0))) % 12 or 12
    return f"{n}{'A' if minor else 'B'}"


def analyze_track(path: Path) -> dict:
    """Tom (nome e Camelot) e energia de 1 a 10, a partir de até 6 minutos de som."""
    import numpy as np

    rate = 11025
    raw = run_ffmpeg(["-v", "error", "-t", "360", "-i", str(path), "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"],
                     capture_output=True).stdout
    x = np.frombuffer(raw[: len(raw) // 2 * 2], dtype=np.int16).astype(np.float32) / 32768
    if len(x) < rate * 8:
        return {}
    size, hop = 8192, 4096
    count = 1 + (len(x) - size) // hop
    frames = np.lib.stride_tricks.as_strided(x, (count, size), (x.strides[0] * hop, x.strides[0]))
    spec = np.abs(np.fft.rfft(frames * np.hanning(size), axis=1))
    freqs = np.fft.rfftfreq(size, 1 / rate)

    # cromagrama: a força de cada uma das 12 notas, de 60 a 2000 Hz. Cada nota da escala vale
    # o pico dela (e não a soma dos pontos): as notas agudas de cada oitava têm mais pontos na
    # análise e, somando, puxariam o resultado sempre para Bb/B
    sel = (freqs >= 60) & (freqs <= 2000)
    midi = 69 + 12 * np.log2(freqs[sel] / 440)
    near = np.abs(midi - np.round(midi)) < 0.35
    notes = np.round(midi).astype(int)
    sub = spec[:, sel]
    chroma_f = np.zeros((count, 12), np.float32)
    for m in np.unique(notes[near]):
        cols = near & (notes == m)
        chroma_f[:, m % 12] += np.sqrt(sub[:, cols].max(axis=1))
    loud = chroma_f.sum(axis=1)
    keep = loud > np.percentile(loud, 30)  # ignora silêncios e partes muito baixas
    chroma = (chroma_f[keep] / loud[keep, None]).sum(axis=0)

    best, best_r = (0, True), -2.0
    for minor, prof in ((False, KEY_MAJOR), (True, KEY_MINOR)):
        for pc in range(12):
            r = float(np.corrcoef(chroma, np.roll(prof, pc))[0, 1])
            if r > best_r:
                best, best_r = (pc, minor), r
    pc, minor = best

    # energia: volume (RMS das partes fortes) + quanto o som "bate" (fluxo espectral)
    rms = np.sqrt((frames ** 2).mean(axis=1))
    top = np.sort(rms)[len(rms) // 2:]
    db = 20 * np.log10(max(float(top.mean()), 1e-6))
    flux = np.maximum(np.diff(np.log1p(spec[:, freqs > 2000].sum(axis=1))), 0).mean()
    score = 0.65 * np.clip((db + 24) / 16, 0, 1) + 0.35 * np.clip(flux / 0.35, 0, 1)
    return {"key": (MINOR_NAMES if minor else MAJOR_NAMES)[pc], "camelot": camelot(pc, minor),
            "energy": int(np.clip(round(1 + 9 * score), 1, 10)), "key_conf": round(best_r, 2)}


@app.get("/api/analyze/<job_id>")
def analyze(job_id):
    """BPM, grade de batidas, tom e energia (fica guardado na lista)."""
    job = editable_job(job_id)
    if not job or job.get("format", "mp3") in VIDEO_FORMATS:
        return jsonify(error="Arquivo não disponível"), 404
    info = {}
    if not job.get("duration"):
        info["duration"] = round(media_duration(job_path(job)), 2)
    if not job.get("bpm"):
        info.update(detect_bpm(job_path(job)))
    if not job.get("camelot"):
        try:
            info.update(analyze_track(job_path(job)))
        except Exception:  # noqa: BLE001  (arquivo estranho: fica sem tom)
            pass
    with lock:
        if job_id in jobs:
            jobs[job_id].update(info)
            job = dict(jobs[job_id])
    if info:
        save_jobs()
    return jsonify({k: job.get(k) for k in ("bpm", "beat", "key", "camelot", "energy", "duration")})


@app.post("/api/track/<job_id>")
def track_prep(job_id):
    """Guarda a preparação da música: cues, nota, cor, comentário, energia, tom."""
    data = request.get_json(force=True) or {}
    clean = {}
    if "cues" in data:
        cues = []
        for c in (data["cues"] or [])[:8]:
            try:
                n, t = int(c["n"]), float(c["t"])
            except (KeyError, TypeError, ValueError):
                continue
            if 0 <= n < 8 and t >= 0:
                color = str(c.get("color") or CUE_COLORS[n])
                cues.append({"n": n, "t": round(t, 3), "name": str(c.get("name") or "")[:40],
                             "color": color if re.fullmatch(r"#[0-9a-fA-F]{6}", color) else CUE_COLORS[n]})
        clean["cues"] = sorted(cues, key=lambda c: c["n"])
    if "rating" in data:
        clean["rating"] = max(0, min(5, int(data.get("rating") or 0)))
    if "energy" in data:
        clean["energy"] = max(1, min(10, int(data.get("energy") or 5)))
    if "color" in data:
        color = str(data.get("color") or "")
        clean["color"] = color if re.fullmatch(r"#[0-9a-fA-F]{6}", color) else ""
    if "comment" in data:
        clean["comment"] = str(data.get("comment") or "")[:200]
    if "camelot" in data and re.fullmatch(r"(1[0-2]|[1-9])[AB]", str(data["camelot"])):
        num, letter = int(data["camelot"][:-1]), data["camelot"][-1]
        minor = letter == "A"
        pc = next(p for p in range(12) if camelot(p, minor) == f"{num}{letter}")
        clean.update(camelot=f"{num}{letter}", key=(MINOR_NAMES if minor else MAJOR_NAMES)[pc])
    with lock:
        if job_id not in jobs:
            return jsonify(error="Música não encontrada"), 404
        jobs[job_id].update(clean)
    save_jobs()
    return jsonify(clean)


def load_sets() -> list:
    data = read_json(SETS_FILE, [])
    return data if isinstance(data, list) else []


@app.get("/api/sets")
def get_sets():
    return jsonify(sets=load_sets())


@app.put("/api/sets")
def put_sets():
    """A página manda a lista inteira de sets (é pequena): nome, cor e as músicas em ordem."""
    raw = (request.get_json(force=True) or {}).get("sets")
    if not isinstance(raw, list):
        return jsonify(error="Lista inválida"), 400
    sets = []
    for s in raw[:200]:
        if not isinstance(s, dict) or not re.fullmatch(r"[\w-]{1,20}", str(s.get("id", ""))):
            continue
        tracks = [str(t) for t in (s.get("tracks") or []) if re.fullmatch(r"[\w-]{1,20}", str(t))][:1000]
        sets.append({"id": s["id"], "name": str(s.get("name") or "Set")[:60], "tracks": tracks,
                     "created": float(s.get("created") or time.time())})
    SETS_FILE.write_text(json.dumps(sets, ensure_ascii=False, indent=1), encoding="utf-8")
    return jsonify(ok=True)


def list_drives() -> list[dict]:
    """Pendrives e HDs externos (no Windows, também os discos internos, menos o do sistema)."""
    out = []
    if IS_WIN:
        import ctypes
        import string

        k32 = ctypes.windll.kernel32
        mask, sysdrive = k32.GetLogicalDrives(), os.environ.get("SystemDrive", "C:").upper()
        for i, letter in enumerate(string.ascii_uppercase):
            if not mask >> i & 1:
                continue
            root = f"{letter}:\\"
            kind = k32.GetDriveTypeW(root)
            if kind not in (2, 3) or f"{letter}:" == sysdrive:  # 2 = removível, 3 = disco
                continue
            label = ctypes.create_unicode_buffer(261)
            fs = ctypes.create_unicode_buffer(261)
            if not k32.GetVolumeInformationW(root, label, 261, None, None, None, fs, 261):
                continue
            try:
                usage = shutil.disk_usage(root)
            except OSError:
                continue
            out.append({"path": root, "name": label.value or ("Pendrive" if kind == 2 else "Disco"), "letter": letter,
                        "removable": kind == 2, "fs": fs.value, "free": usage.free, "total": usage.total})
    elif IS_MAC:
        for vol in Path("/Volumes").iterdir() if Path("/Volumes").exists() else []:
            if vol.is_symlink() or not vol.is_dir():
                continue  # o disco do sistema aparece como atalho
            try:
                usage = shutil.disk_usage(vol)
            except OSError:
                continue
            out.append({"path": str(vol), "name": vol.name, "letter": "", "removable": True, "fs": "",
                        "free": usage.free, "total": usage.total})
    return sorted(out, key=lambda d: (not d["removable"], d["path"]))


@app.get("/api/drives")
def drives():
    return jsonify(drives=list_drives())


def usb_name(s: str, limit: int = 110) -> str:
    """Nome que qualquer pendrive (FAT32/exFAT) e CDJ aceitam."""
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", s)
    s = re.sub(r"\s+", " ", s).strip(" .")
    return s[:limit].rstrip(" .") or "Faixa"


def track_label(job: dict) -> str:
    artist = (job.get("uploader") or "").strip()
    title = (job.get("title") or Path(job.get("file") or "faixa").stem).strip()
    # sem artista, ou o título já traz "Artista - Música" (comum em músicas de selos e do SoundCloud)
    if not artist or artist in ("Do computador", "Gravado no DJ") or artist.lower() in title.lower() or " - " in title:
        return title
    return f"{artist} - {title}"


def serato_markers2(cues: list, color: str = "") -> bytes:
    """Cues no formato do Serato (etiqueta 'Serato Markers2'): o Serato DJ lê direto do arquivo."""
    import base64
    import struct

    def rgb(hexcolor: str) -> bytes:
        return bytes.fromhex(hexcolor.lstrip("#")) if re.fullmatch(r"#?[0-9a-fA-F]{6}", hexcolor or "") else b"\xcc\x00\x00"

    payload = b"\x01\x01"
    if color:
        payload += b"COLOR\x00" + struct.pack(">I", 4) + b"\x00" + rgb(color)
    for c in cues:
        name = (c.get("name") or "").encode("utf-8")
        data = b"\x00" + bytes([c["n"]]) + struct.pack(">I", int(c["t"] * 1000)) + b"\x00" + rgb(c.get("color", "")) + b"\x00\x00" + name + b"\x00"
        payload += b"CUE\x00" + struct.pack(">I", len(data)) + data
    payload += b"\x00"
    b64 = base64.b64encode(payload).rstrip(b"=")
    b64 = b"\n".join(b64[i:i + 72] for i in range(0, len(b64), 72))
    data = b"\x01\x01" + b64
    return data + b"\x00" * max(0, 470 - len(data))


def write_dj_tags(path: Path, job: dict) -> None:
    """BPM, tom e comentário ("8A · Energia 7 · ...") nas etiquetas; cues do Serato no MP3."""
    import mutagen

    bpm = job.get("bpm")
    key = job.get("key") or ""
    note = " · ".join(x for x in (job.get("camelot"), f"Energia {job['energy']}" if job.get("energy") else "",
                                    job.get("comment")) if x)
    ext = path.suffix.lower()
    if ext in (".mp3", ".wav", ".aiff", ".aif"):
        from mutagen.id3 import COMM, GEOB, ID3, POPM, TBPM, TKEY

        f = mutagen.File(path)
        if f is None:
            return
        if f.tags is None:
            f.add_tags()
        tags = f.tags if isinstance(f.tags, ID3) else None
        if tags is None:
            return
        if bpm:
            tags.setall("TBPM", [TBPM(encoding=3, text=[str(round(bpm))])])
        if key:
            tags.setall("TKEY", [TKEY(encoding=3, text=[key])])
        if note:
            tags.setall("COMM", [COMM(encoding=3, lang="eng", desc="", text=[note])])
        if job.get("rating"):
            tags.setall("POPM", [POPM(email="Lorota", rating=[0, 1, 64, 128, 196, 255][job["rating"]], count=0)])
        if ext == ".mp3" and (job.get("cues") or job.get("color")):
            tags.delall("GEOB:Serato Markers2")
            tags.add(GEOB(encoding=0, mime="application/octet-stream", filename="", desc="Serato Markers2",
                          data=serato_markers2(job.get("cues") or [], job.get("color") or "")))
        f.save(v2_version=3) if ext == ".mp3" else f.save()
    elif ext == ".flac":
        f = mutagen.File(path)
        if bpm:
            f["BPM"] = str(round(bpm))
        if key:
            f["INITIALKEY"] = key
        if note:
            f["COMMENT"] = note
        f.save()
    elif ext in (".m4a", ".mp4", ".aac"):
        from mutagen.mp4 import MP4FreeForm

        f = mutagen.File(path)
        if bpm:
            f["tmpo"] = [int(round(bpm))]
        if key:
            f["----:com.apple.iTunes:initialkey"] = [MP4FreeForm(key.encode())]
        if note:
            f["\xa9cmt"] = [note]
        f.save()


def rekordbox_xml(entries: list[tuple[str, list[tuple[dict, Path]]]]) -> str:
    """rekordbox.xml: no Rekordbox, em Preferências > Avançado > rekordbox xml, aponte para este
    arquivo; os sets aparecem com BPM, tom, cues e grade, prontos para exportar pro pendrive."""
    from urllib.parse import quote
    from xml.sax.saxutils import quoteattr

    kinds = {".mp3": "MP3 File", ".wav": "WAV File", ".flac": "FLAC File", ".m4a": "M4A File", ".aiff": "AIFF File"}
    ids, tracks, playlists = {}, [], []
    for set_name, items in entries:
        keys = []
        for job, dest in items:
            if str(dest) not in ids:
                tid = ids[str(dest)] = len(ids) + 1
                loc = "file://localhost/" + quote(dest.as_posix().lstrip("/"), safe="/:")
                a = {"TrackID": tid, "Name": job.get("title") or dest.stem, "Artist": job.get("uploader") or "",
                     "Kind": kinds.get(dest.suffix.lower(), "MP3 File"), "Size": dest.stat().st_size if dest.exists() else 0,
                     "TotalTime": int(job.get("duration") or 0), "AverageBpm": f"{float(job.get('bpm') or 0):.2f}",
                     "Tonality": job.get("key") or "", "Rating": [0, 51, 102, 153, 204, 255][job.get("rating") or 0],
                     "Comments": " · ".join(x for x in (job.get("camelot"), job.get("comment")) if x), "Location": loc}
                if job.get("color"):
                    a["Colour"] = "0x" + job["color"].lstrip("#").upper()
                inner = ""
                if job.get("bpm"):
                    inner += f'<TEMPO Inizio="{float(job.get("beat") or 0):.3f}" Bpm="{float(job["bpm"]):.2f}" Metro="4/4" Battito="1"/>'
                for c in job.get("cues") or []:
                    r, g, b = bytes.fromhex(c["color"].lstrip("#"))
                    for num in (c["n"], -1):  # hot cue + memory cue no mesmo ponto
                        inner += (f'<POSITION_MARK Name={quoteattr(c.get("name") or "")} Type="0" Start="{c["t"]:.3f}" Num="{num}"'
                                  + (f' Red="{r}" Green="{g}" Blue="{b}"' if num >= 0 else "") + "/>")
                attrs = " ".join(f"{k}={quoteattr(str(v))}" for k, v in a.items())
                tracks.append(f"<TRACK {attrs}>{inner}</TRACK>")
            keys.append(ids[str(dest)])
        playlists.append(f'<NODE Name={quoteattr(set_name)} Type="1" KeyType="0" Entries="{len(keys)}">'
                         + "".join(f'<TRACK Key="{k}"/>' for k in keys) + "</NODE>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<DJ_PLAYLISTS Version="1.0.0">'
            f'<PRODUCT Name="Lorota Converter" Version="{APP_VERSION}" Company="Lorota"/>'
            f'<COLLECTION Entries="{len(tracks)}">' + "".join(tracks) + "</COLLECTION>"
            f'<PLAYLISTS><NODE Type="0" Name="ROOT" Count="{len(playlists)}">' + "".join(playlists) + "</NODE></PLAYLISTS></DJ_PLAYLISTS>\n")


exports: dict[str, dict] = {}


def _export_sets(eid: str, chosen: list[dict], dest: Path, opts: dict):
    st = exports[eid]
    try:
        plan = []  # (nome do set, pasta, [(job, origem, nome final)])
        with lock:
            snapshot = {k: dict(v) for k, v in jobs.items()}
        for s in chosen:
            folder = dest / usb_name(s["name"], 60) if (len(chosen) > 1 or opts.get("subfolder", True)) else dest
            items, used = [], set()
            for i, tid in enumerate(t for t in s["tracks"] if t in snapshot):
                job = snapshot[tid]
                src = job_path(job)
                if job.get("status") != "pronto" or not src.exists():
                    continue
                if not job.get("duration"):
                    job["duration"] = media_duration(src)
                base = usb_name(track_label(job))
                name = f"{len(items) + 1:02d} - {base}" if opts.get("number", True) else base
                final = name + src.suffix.lower()
                while final.lower() in used:
                    final = f"{name} ({len(used)}){src.suffix.lower()}"
                used.add(final.lower())
                items.append((job, src, final))
            plan.append((s["name"], folder, items))
        total = sum(src.stat().st_size for _, _, items in plan for _, src, _ in items)
        if total > shutil.disk_usage(dest).free:
            raise RuntimeError(f"Não cabe: precisa de {total / 1e9:.1f} GB e o destino tem {shutil.disk_usage(dest).free / 1e9:.1f} GB livres.")
        st.update(total=total, count=sum(len(i) for _, _, i in plan))
        done_bytes, xml_entries = 0, []
        for set_name, folder, items in plan:
            folder.mkdir(parents=True, exist_ok=True)
            manifest = folder / ".lorota-set.json"
            old = set(read_json(manifest, {}).get("files", []))
            written = []
            for job, src, final in items:
                out = folder / final
                st.update(step=final)
                tmp = folder / f".copiando - {final}"  # mantém a extensão: as etiquetas dependem dela
                with open(src, "rb") as fi, open(tmp, "wb") as fo:
                    while chunk := fi.read(1 << 20):
                        fo.write(chunk)
                        done_bytes += len(chunk)
                        st["done"] = done_bytes
                if opts.get("tags", True):
                    try:
                        write_dj_tags(tmp, job)
                    except Exception:  # noqa: BLE001  (etiqueta é bônus: o arquivo vai mesmo assim)
                        pass
                os.replace(tmp, out)
                written.append(final)
                st["copied"] = st.get("copied", 0) + 1
            for stale in old - set(written):  # músicas que saíram do set ou mudaram de posição
                (folder / stale).unlink(missing_ok=True)
            if opts.get("m3u", True):
                lines = ["#EXTM3U", f"#PLAYLIST:{set_name}"]
                for (job, _, final) in items:
                    lines += [f"#EXTINF:{int(job.get('duration') or 0)},{track_label(job)}", final]
                (folder / f"00 - {usb_name(set_name, 60)}.m3u8").write_text("\n".join(lines) + "\n", encoding="utf-8")
            manifest.unlink(missing_ok=True)  # oculto: o Windows não deixa sobrescrever, só apagar e criar de novo
            manifest.write_text(json.dumps({"set": set_name, "files": written, "date": time.strftime("%Y-%m-%d %H:%M")},
                                           ensure_ascii=False), encoding="utf-8")
            if IS_WIN:
                subprocess.run(["attrib", "+h", str(manifest)], creationflags=subprocess.CREATE_NO_WINDOW, capture_output=True)
            xml_entries.append((set_name, [(job, folder / final) for job, _, final in items]))
        if opts.get("rekordbox", True):
            (dest / "rekordbox - Lorota.xml").write_text(rekordbox_xml(xml_entries), encoding="utf-8")
        st.update(status="pronto", step="", folder=str(plan[0][1] if len(plan) == 1 else dest))
    except Exception as e:  # noqa: BLE001
        st.update(status="erro", error=str(e) if isinstance(e, RuntimeError) else f"Não deu para copiar: {e}")


@app.post("/api/sets/export")
def export_sets():
    data = request.get_json(force=True) or {}
    dest = Path(str(data.get("dest") or ""))
    if not str(dest) or not dest.is_dir():
        return jsonify(error="Escolha um pendrive ou uma pasta."), 400
    wanted = set(data.get("sets") or [])
    chosen = [s for s in load_sets() if s["id"] in wanted]
    if not chosen or not any(s["tracks"] for s in chosen):
        return jsonify(error="O set está vazio."), 400
    if data.get("folder") and len(chosen) == 1:
        chosen = [{**chosen[0], "name": str(data["folder"])}]
    eid = uuid.uuid4().hex[:8]
    exports[eid] = {"status": "copiando", "done": 0, "total": 0, "copied": 0, "count": 0, "step": "", "error": ""}
    threading.Thread(target=_export_sets, args=(eid, chosen, dest, data.get("options") or {}), daemon=True).start()
    return jsonify(id=eid)


@app.get("/api/sets/export/<eid>")
def export_status(eid):
    st = exports.get(eid)
    return jsonify(st) if st else (jsonify(error="?"), 404)


@app.post("/api/sets/export/<eid>/open")
def export_open(eid):
    st = exports.get(eid)
    if not st or not st.get("folder"):
        return jsonify(error="?"), 404
    show_in_folder(Path(st["folder"]))
    return jsonify(ok=True)


@app.post("/api/import-folder")
def import_folder():
    """Na janela do app: traz todas as músicas de uma pasta (e subpastas) para a biblioteca."""
    if not import_guard() or not request.is_json:
        return jsonify(error="Pedido inválido"), 403
    root = Path(str(request.get_json().get("path") or ""))
    if not root.is_dir():
        return jsonify(error="Pasta não encontrada."), 400
    audio = {e for e in IMPORT_EXTS if e not in VIDEO_FORMATS and e not in ("wmv", "flv", "m4v", "3gp", "mpg", "ts")}
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower().lstrip(".") in audio and not p.name.startswith("."))[:2000]
    with lock:
        known = {Path(j["path"]): j for j in jobs.values() if j.get("path")}
    out, errors = [], []
    for p in files:
        if p in known:
            out.append(known[p])
            continue
        try:
            out.append(import_file(p))
        except ValueError as e:
            errors.append(str(e))
    return jsonify(jobs=out, errors=errors[:20], found=len(files)), (200 if out else 400)


# ---------- apoie o projeto (Pix) ----------
# "Pix copia e cola" no padrão do Banco Central (BR Code), montado aqui mesmo: sem internet e sem
# serviço de pagamento no meio. Quem apoia lê o QR no app do banco, confere o nome e confirma.
PIX_KEY = "f5166e8e-f569-47c1-81df-83e49bbca011"  # chave aleatória
PIX_NAME = "Lucas Mendes C Martins"               # o padrão aceita até 25 letras, sem acento
PIX_CITY = "Rio de Janeiro"                       # até 15 letras
PIX_NOTE = "Apoio Lorota Converter"


def _crc16(data: str) -> str:
    """CRC16-CCITT (polinômio 0x1021, começa em 0xFFFF), o que o BR Code usa no fim do código."""
    crc = 0xFFFF
    for byte in data.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else crc << 1
            crc &= 0xFFFF
    return f"{crc:04X}"


def pix_code(amount: float = 0.0, key: str = PIX_KEY, name: str = PIX_NAME, city: str = PIX_CITY,
             note: str = PIX_NOTE, txid: str = "***") -> str:
    def field(tag: str, value: str) -> str:
        return f"{tag}{len(value):02d}{value}"

    account = field("00", "br.gov.bcb.pix") + field("01", key) + (field("02", note) if note else "")
    code = (field("00", "01") + field("26", account) + field("52", "0000") + field("53", "986")
            + (field("54", f"{amount:.2f}") if amount > 0 else "")
            + field("58", "BR") + field("59", name[:25]) + field("60", city[:15])
            + field("62", field("05", txid)) + "6304")
    return code + _crc16(code)


def pix_svg(code: str) -> str:
    try:
        import qrcode
        import qrcode.image.svg
    except ImportError:  # sem a biblioteca, fica só o "copia e cola"
        return ""
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2,
                       image_factory=qrcode.image.svg.SvgPathImage)
    qr.add_data(code)
    qr.make(fit=True)
    return qr.make_image().to_string(encoding="unicode")


@app.get("/api/pix")
def pix():
    try:
        amount = round(float(str(request.args.get("valor") or 0).replace(",", ".")), 2)
    except ValueError:
        amount = 0.0
    if not 0 < amount <= 100000:
        amount = 0.0
    code = pix_code(amount)
    return jsonify(code=code, svg=pix_svg(code), amount=amount, name="Lucas Mendes Cardoso Martins")

# ---------- versão e atualização ----------
_latest: dict = {}


def version_tuple(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:3]) or (0,)


def latest_release() -> dict:
    """Lê a versão mais nova publicada (arquivo versao.json da última release). Guarda por 1 hora."""
    if _latest.get("at", 0) > time.time() - 3600:
        return _latest
    try:
        base = os.environ.get("LOROTA_RELEASE_URL") or f"https://github.com/{REPO}/releases/latest/download"  # outro endereço só nos testes
        data = json.loads(_fetch(f"{base}/versao.json"))
        _latest.update(version=str(data.get("version") or ""), notes=str(data.get("notes") or "")[:400], at=time.time())
    except Exception:  # noqa: BLE001  (sem internet, ou release antiga sem o arquivo)
        _latest.update(version="", notes="", at=time.time() - 3000)  # tenta de novo daqui a 10 minutos
    return _latest


@app.get("/api/version")
def version_info():
    import platform

    settings = load_settings()
    # "Novidades" abre sozinho uma vez depois de atualizar (quem já usava o app tem config.json)
    news = SETTINGS_FILE.exists() and settings.get("seen_version") != APP_VERSION
    info = {"version": APP_VERSION, "installed": INSTALLED, "page": f"https://github.com/{REPO}/releases/latest",
            "news": news, "os": f"{platform.system()} {platform.release()} ({platform.version()})", "repo": REPO}
    if request.args.get("check"):
        latest = latest_release()
        info.update(latest=latest["version"], notes=latest["notes"],
                    update=bool(latest["version"]) and version_tuple(latest["version"]) > version_tuple(APP_VERSION))
    return jsonify(info)


@app.post("/api/update")
def start_update():
    """Abre o instalador no modo de atualização (ele espera o app fechar, troca os arquivos e abre de novo)."""
    if request.headers.get("X-Lorota") != "1":
        return jsonify(error="Pedido inválido"), 403
    updater = APP_DIR / "Lorota Instalador.exe"
    if not (INSTALLED and updater.exists()):
        return jsonify(open=f"https://github.com/{REPO}/releases/latest")
    # roda uma cópia fora da pasta do programa, para ela poder trocar todos os arquivos
    tmp = Path(os.environ.get("TEMP") or DOWNLOADS) / "Lorota Instalador (atualizacao).exe"
    shutil.copy2(updater, tmp)
    subprocess.Popen([str(tmp), "--atualizar", str(APP_DIR), str(os.getpid())], close_fds=True,
                     creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    return jsonify(ok=True)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def lorota_running(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/settings", timeout=2) as r:
            return "save_folder" in r.read().decode("utf-8", "ignore")
    except Exception:  # noqa: BLE001
        return False


def run_browser():
    port = 5000
    with socket.socket() as s:
        busy = s.connect_ex(("127.0.0.1", port)) == 0
    if busy and lorota_running(port):  # já está rodando
        webbrowser.open(f"http://127.0.0.1:{port}")
        return
    if busy:  # porta ocupada por outro programa (no Mac, o AirPlay usa a 5000)
        port = free_port()
    url = f"http://127.0.0.1:{port}"
    print(f"Lorota Converter rodando em {url} — feche esta janela para desligar.")
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host="127.0.0.1", port=port, debug=False)


class WindowApi:
    """Funções que a página chama dentro da janela do app (window.pywebview.api).

    IMPORTANTE: tudo que for público aqui o pywebview varre ao abrir a janela. A janela
    fica em `_window` (com _) — se ficasse pública, ele entraria no objeto nativo do
    Windows e ficaria varrendo sem fim, travando o app na abertura.
    """

    def __init__(self):
        self._window = None

    def choose_folder(self, start=None):
        """Abre a janela do sistema pra escolher uma pasta. Devolve o caminho ou None."""
        import webview

        settings = load_settings()
        start = start or settings.get("last_folder")
        if not start or not Path(start).is_dir():
            start = str(Path.home() / "Downloads")
        folder_dialog = getattr(getattr(webview, "FileDialog", None), "FOLDER", None) or webview.FOLDER_DIALOG
        result = self._window.create_file_dialog(folder_dialog, directory=start)
        if not result:
            return None
        folder = result[0] if isinstance(result, (list, tuple)) else result
        settings = load_settings()
        settings["last_folder"] = folder
        save_settings(settings)
        return folder

    def quit(self):
        """Fecha o app (usado na atualização)."""
        threading.Timer(0.2, self._window.destroy).start()

    def open_url(self, url):
        if str(url).startswith("https://github.com/"):
            webbrowser.open(url)

    def youtube_login(self):
        """Abre uma janela para a pessoa entrar no YouTube. Quando ela entra, guarda o login e fecha.
        Devolve True se entrou, False se fechou a janela antes."""
        import webview

        win = webview.create_window(
            "Entrar no YouTube — Lorota Converter",
            html="<body style='background:#0d0716'></body>", width=520, height=720)
        closed = threading.Event()
        win.events.closed += lambda: closed.set()
        # começa sem conta nenhuma: senão a janela reaproveita a última e não dá para trocar
        win.clear_cookies()
        win.load_url("https://accounts.google.com/ServiceLogin?service=youtube&continue=https%3A%2F%2Fwww.youtube.com%2F")
        while not closed.wait(2):
            try:
                url = win.get_current_url() or ""
                if not url.startswith("https://www.youtube.com"):
                    continue
                if save_yt_cookies(win.get_cookies() or []):
                    threading.Timer(0.5, win.destroy).start()
                    closed.wait(5)
                    return True
            except Exception:  # noqa: BLE001
                continue
        return yt_cookie_file().exists()

    def choose_files(self):
        """Abre a janela do sistema pra escolher músicas ou vídeos. Devolve a lista de caminhos."""
        import webview

        settings = load_settings()
        start = settings.get("last_import")
        if not start or not Path(start).is_dir():
            start = str(Path.home() / ("Music" if (Path.home() / "Music").is_dir() else ""))
        open_dialog = getattr(getattr(webview, "FileDialog", None), "OPEN", None) or webview.OPEN_DIALOG
        pattern = ";".join(f"*.{e}" for e in sorted(IMPORT_EXTS))
        result = self._window.create_file_dialog(open_dialog, directory=start, allow_multiple=True,
                                                 file_types=(f"Músicas e vídeos ({pattern})", "Todos os arquivos (*.*)"))
        if not result:
            return []
        paths = [str(x) for x in (result if isinstance(result, (list, tuple)) else [result])]
        settings = load_settings()
        settings["last_import"] = str(Path(paths[0]).parent)
        save_settings(settings)
        return paths


APP_ID = "LorotaCorp.LorotaConverter"
ICON_FILE = RES_DIR / "docs" / "icon.ico"


def set_taskbar_identity():
    """Faz o Windows tratar o app como "Lorota Converter", e não como Python, na barra de tarefas."""
    if not IS_WIN:
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except Exception:  # noqa: BLE001
        pass


def set_window_icon(title: str):
    """Troca o ícone da janela (barra de tarefas e Alt+Tab) pelo do Lorota."""
    if not IS_WIN or not ICON_FILE.exists():
        return None
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    user32.LoadImageW.restype = wintypes.HANDLE
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW.restype = wintypes.LPARAM
    IMAGE_ICON, LR_LOADFROMFILE, WM_SETICON, ICON_SMALL, ICON_BIG = 1, 0x10, 0x80, 0, 1

    # acha a janela deste processo pelo título
    pid, found = os.getpid(), []
    EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def check(hwnd, _):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(hwnd):
            buf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, buf, 256)
            if buf.value == title:
                found.append(hwnd)
        return True

    user32.EnumWindows(EnumProc(check), 0)
    for hwnd in found:
        for size, kind in ((16, ICON_SMALL), (32, ICON_BIG)):
            hicon = user32.LoadImageW(None, str(ICON_FILE), IMAGE_ICON, size, size, LR_LOADFROMFILE)
            if hicon:
                user32.SendMessageW(hwnd, WM_SETICON, kind, hicon)
    return found


def start_tray(window):
    """Ícone perto do relógio (quando o app abre junto com o Windows): clicar abre a janela."""
    try:
        import pystray
        from PIL import Image
    except Exception:  # noqa: BLE001
        window.show()  # sem o ícone, não deixa a janela escondida para sempre
        return None
    img = Image.open(ICON_FILE) if ICON_FILE.exists() else Image.new("RGB", (64, 64), "#ff3d8b")

    def show(*_):
        window.show()
        window.restore()

    icon = pystray.Icon("Lorota Converter", img, "Lorota Converter",
                        menu=pystray.Menu(pystray.MenuItem("Abrir o Lorota", show, default=True),
                                          pystray.MenuItem("Sair", lambda *_: (icon.stop(), window.destroy()))))
    threading.Thread(target=icon.run, daemon=True).start()
    return icon


def run_window():
    import webview  # pywebview: janela nativa (WebView2 no Windows, WebKit no Mac)

    set_taskbar_identity()
    port = free_port()
    threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False),
        daemon=True,
    ).start()
    api = WindowApi()
    window = api._window = webview.create_window(
        "Lorota Converter",
        f"http://127.0.0.1:{port}/?app=1",
        js_api=api,
        width=1120,
        height=860,
        min_size=(420, 600),
        background_color="#0d0716",
        hidden=MINIMIZED,
    )
    def on_shown():
        set_window_icon("Lorota Converter")  # sem retornar nada: o pywebview não aceita lista aqui

    window.events.shown += on_shown
    tray = start_tray(window) if MINIMIZED else None
    if tray:
        window.events.closed += lambda: tray.stop()
    # private_mode=False + pasta fixa: o que a página guarda (aba, cues, set, tema, idioma) continua depois de fechar
    webview.start(private_mode=False, storage_path=str(DOWNLOADS / "_janela"))


load_jobs()

if __name__ == "__main__":
    run_browser() if BROWSER_MODE else run_window()
