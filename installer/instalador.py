"""Lorota Instalador: instala, atualiza e desinstala o Lorota Converter no Windows.

Baixa a versão mais nova direto da última release do GitHub, então o instalador é pequeno
e sempre entrega a versão atual. Instala só para o usuário (sem pedir administrador) em
%LOCALAPPDATA%\\Programs\\Lorota Converter.

Modos:
  Lorota Instalador.exe                         instalar (ou atualizar, se já estiver instalado)
  Lorota Instalador.exe --atualizar <pasta> <pid>   chamado pelo app: espera ele fechar e atualiza
  Lorota Instalador.exe --desinstalar           remove o programa (as músicas ficam)
"""
import ctypes
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

REPO = "lcsmcm/lorota-converter"
BASE = os.environ.get("LOROTA_RELEASE_URL") or f"https://github.com/{REPO}/releases/latest/download"
TEST = os.environ.get("LOROTA_TESTE", "")  # nos testes, outro nome de atalho e de registro
APP_NAME = "Lorota Converter" + (f" ({TEST})" if TEST else "")
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\LorotaConverter" + TEST
EXE_NAME = "Lorota Converter.exe"
SELF_NAME = "Lorota Instalador.exe"
LOCAL = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
DEFAULT_DIR = LOCAL / "Programs" / APP_NAME
DATA_DIR = LOCAL / "Lorota Converter"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
FROZEN = getattr(sys, "frozen", False)
RES = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
UA = "LorotaInstalador/1.0"


def fetch(url: str, timeout: int = 20) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout) as r:
        return r.read()


def read_marker(folder: Path) -> dict:
    try:
        return json.loads((folder / "instalado.json").read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}


def app_running(folder: Path) -> bool:
    """Um .exe aberto no Windows não deixa ninguém escrever nele."""
    exe = folder / EXE_NAME
    if not exe.exists():
        return False
    try:
        with open(exe, "r+b"):
            return False
    except PermissionError:
        return True
    except OSError:
        return False


def wait_pid(pid: int, timeout: float = 30) -> None:
    if not pid or os.name != "nt":
        return
    SYNCHRONIZE = 0x00100000
    h = ctypes.windll.kernel32.OpenProcess(SYNCHRONIZE, False, pid)
    if h:
        ctypes.windll.kernel32.WaitForSingleObject(h, int(timeout * 1000))
        ctypes.windll.kernel32.CloseHandle(h)


def ps_quote(s) -> str:
    return "'" + str(s).replace("'", "''") + "'"


def make_shortcuts(folder: Path, desktop: bool) -> None:
    exe = folder / EXE_NAME
    lines = ["$sh = New-Object -ComObject WScript.Shell",
             f"$targets = @([IO.Path]::Combine([Environment]::GetFolderPath('Programs'), {ps_quote(APP_NAME + '.lnk')}))"]
    if desktop:
        lines.append(f"$targets += [IO.Path]::Combine([Environment]::GetFolderPath('Desktop'), {ps_quote(APP_NAME + '.lnk')})")
    lines.append("foreach ($t in $targets) { $s = $sh.CreateShortcut($t); "
                 f"$s.TargetPath = {ps_quote(exe)}; $s.WorkingDirectory = {ps_quote(folder)}; "
                 f"$s.IconLocation = {ps_quote(str(exe) + ',0')}; $s.Description = 'Converta, edite e mixe'; $s.Save() }}")
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", "; ".join(lines)],
                   creationflags=NO_WINDOW, capture_output=True, timeout=60)


def remove_shortcuts() -> None:
    cmd = (f"foreach ($f in 'Programs','Desktop') {{ $p = [IO.Path]::Combine([Environment]::GetFolderPath($f), "
           f"{ps_quote(APP_NAME + '.lnk')}); if (Test-Path -LiteralPath $p) {{ Remove-Item -LiteralPath $p -Force }} }}")
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd],
                   creationflags=NO_WINDOW, capture_output=True, timeout=60)


def register(folder: Path, version: str) -> None:
    """Aparece em Configurações > Aplicativos, com o botão Desinstalar."""
    import winreg

    size_kb = sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) // 1024
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_KEY) as k:
        for name, val in {"DisplayName": APP_NAME, "DisplayVersion": version, "Publisher": "Lorota Corp",
                          "DisplayIcon": str(folder / EXE_NAME), "InstallLocation": str(folder),
                          "UninstallString": f'"{folder / SELF_NAME}" --desinstalar',
                          "URLInfoAbout": f"https://github.com/{REPO}"}.items():
            winreg.SetValueEx(k, name, 0, winreg.REG_SZ, val)
        for name, val in {"NoModify": 1, "NoRepair": 1, "EstimatedSize": size_kb}.items():
            winreg.SetValueEx(k, name, 0, winreg.REG_DWORD, val)


def unregister() -> None:
    import winreg

    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REG_KEY)
    except OSError:
        pass


def registered_dir() -> Path | None:
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY) as k:
            return Path(winreg.QueryValueEx(k, "InstallLocation")[0])
    except OSError:
        return None


class NeedClose(Exception):
    pass


class Installer:
    """Faz o trabalho em segundo plano; a janela só pergunta o andamento (status)."""

    def __init__(self, mode: str, folder: Path, pid: int = 0):
        self.mode, self.folder, self.pid = mode, folder, pid
        self.state = {"phase": "idle", "step": "", "detail": "", "pct": 0, "steps": {}, "error": ""}
        self.latest: dict = {}
        self.thread: threading.Thread | None = None

    # ---- informações para a primeira tela ----
    def info(self) -> dict:
        marker = read_marker(self.folder)
        return {"mode": self.mode, "dir": str(self.folder), "installed": marker.get("version", ""),
                "default_dir": str(DEFAULT_DIR), "data_dir": str(DATA_DIR)}

    def check_latest(self) -> dict:
        try:
            self.latest = json.loads(fetch(f"{BASE}/versao.json", timeout=12))
            mb = int(self.latest.get("app_mb") or 0)
            if not (self.folder / "ffmpeg.exe").exists() or read_marker(self.folder).get("ffmpeg") != self.latest.get("ffmpeg"):
                mb += int(self.latest.get("ffmpeg_mb") or 0)
            return {"ok": True, "version": self.latest.get("version", ""), "notes": self.latest.get("notes", ""), "mb": mb}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": f"Sem conexão com o GitHub ({e.__class__.__name__}). Confira a internet."}

    # ---- andamento ----
    def _set(self, **kw):
        self.state.update(kw)

    def _step(self, key: str, status: str):
        self.state["steps"] = {**self.state["steps"], key: status}

    def _download(self, url: str, dest: Path, key: str, label: str, share: tuple):
        """Baixa mostrando MB e velocidade. `share` = pedaço da barra total (início, fim) em %."""
        self._step(key, "doing")
        self._set(step=label)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as out:
            total = int(r.headers.get("Content-Length") or 0)
            done, t0, last = 0, time.time(), 0.0
            while True:
                chunk = r.read(256 * 1024)
                if not chunk:
                    break
                out.write(chunk)
                done += len(chunk)
                now = time.time()
                if now - last > 0.15:
                    last = now
                    speed = done / max(now - t0, 0.01)
                    frac = done / total if total else 0
                    self._set(pct=share[0] + (share[1] - share[0]) * frac,
                              detail=f"{done / 1048576:.1f} de {total / 1048576:.1f} MB · {speed / 1048576:.1f} MB/s" if total
                              else f"{done / 1048576:.1f} MB")
        self._step(key, "done")

    def _extract(self, zpath: Path, dest: Path, share: tuple):
        with zipfile.ZipFile(zpath) as z:
            names = z.infolist()
            for i, info in enumerate(names):
                z.extract(info, dest)
                if i % 20 == 0:
                    self._set(pct=share[0] + (share[1] - share[0]) * (i / max(len(names), 1)))

    # ---- instalar / atualizar ----
    def start(self, desktop: bool = True, folder: str = "", force_close: bool = False):
        if self.thread and self.thread.is_alive():
            return
        if folder:
            self.folder = Path(folder)
        self.state = {"phase": "working", "step": "Começando…", "detail": "", "pct": 0, "steps": {}, "error": ""}
        target = self._uninstall if self.mode == "desinstalar" else self._install
        self.thread = threading.Thread(target=self._run, args=(target, desktop, force_close), daemon=True)
        self.thread.start()

    def _run(self, target, desktop, force_close):
        try:
            target(desktop, force_close)
        except NeedClose:
            self._set(phase="needclose")
        except Exception as e:  # noqa: BLE001
            self._set(phase="error", error=str(e) or e.__class__.__name__)

    def _close_app(self, force: bool):
        if self.mode == "atualizar":
            self._set(step="Esperando o Lorota fechar…")
            wait_pid(self.pid)
        for _ in range(20):
            if not app_running(self.folder):
                return
            if not force and self.mode != "atualizar":
                raise NeedClose()
            subprocess.run(["taskkill", "/IM", EXE_NAME, "/F"], creationflags=NO_WINDOW, capture_output=True)
            time.sleep(0.5)
        raise RuntimeError("O Lorota Converter continua aberto. Feche ele e tente de novo.")

    def _install(self, desktop: bool, force_close: bool):
        folder = self.folder
        self._step("check", "doing")
        self._set(step="Conferindo a versão mais nova…")
        if not self.latest:
            res = self.check_latest()
            if not res["ok"]:
                raise RuntimeError(res["error"])
        version = self.latest.get("version", "")
        self._step("check", "done")
        self._close_app(force_close)

        prev = read_marker(folder)
        need_ff = not (folder / "ffmpeg.exe").exists() or prev.get("ffmpeg") != self.latest.get("ffmpeg")
        tmp = Path(tempfile.mkdtemp(prefix="lorota-"))
        try:
            app_zip, ff_zip = tmp / "app.zip", tmp / "ffmpeg.zip"
            self._download(f"{BASE}/lorota-app.zip", app_zip, "app", f"Baixando o Lorota {version}…", (2, 40 if need_ff else 80))
            if need_ff:
                self._download(f"{BASE}/lorota-ffmpeg.zip", ff_zip, "ffmpeg", "Baixando o FFmpeg (o motor de conversão)…", (40, 80))
            else:
                self._step("ffmpeg", "skip")

            self._step("files", "doing")
            self._set(step="Instalando…", detail="")
            folder.mkdir(parents=True, exist_ok=True)
            shutil.rmtree(folder / "_internal", ignore_errors=True)  # tira arquivos da versão antiga
            self._extract(app_zip, folder, (80, 92 if need_ff else 96))
            if need_ff:
                self._extract(ff_zip, folder, (92, 96))
            me = Path(sys.executable)
            if FROZEN and not (folder / SELF_NAME).exists() and me.resolve() != (folder / SELF_NAME).resolve():
                shutil.copy2(me, folder / SELF_NAME)  # fica junto para atualizar e desinstalar depois
            (folder / "instalado.json").write_text(json.dumps(
                {"version": version, "ffmpeg": self.latest.get("ffmpeg", ""), "date": time.strftime("%Y-%m-%d %H:%M")},
                ensure_ascii=False), encoding="utf-8")
            self._step("files", "done")

            self._step("links", "doing")
            self._set(step="Criando atalhos…", pct=97)
            if self.mode != "atualizar" or not prev:
                make_shortcuts(folder, desktop)
            register(folder, version)
            self._step("links", "done")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self._set(phase="done", pct=100, step="Tudo pronto!", detail="", version=version)

    # ---- desinstalar ----
    def _uninstall(self, wipe_data: bool, force_close: bool):
        folder = self.folder
        self._close_app(force_close)
        self._set(step="Removendo atalhos…", pct=20)
        remove_shortcuts()
        unregister()
        self._set(step="Apagando os arquivos do programa…", pct=50)
        if (folder / "instalado.json").exists():  # só apaga se for mesmo a pasta instalada pelo Lorota
            shutil.rmtree(folder, ignore_errors=True)
        if wipe_data:
            shutil.rmtree(DATA_DIR, ignore_errors=True)
        self._set(phase="done", pct=100, step="Desinstalado.")

    def launch(self):
        exe = self.folder / EXE_NAME
        if exe.exists():
            subprocess.Popen([str(exe)], cwd=str(self.folder), close_fds=True)


class Api:
    """Funções chamadas pela página do instalador (window.pywebview.api). A janela fica em _window."""

    def __init__(self, inst: Installer):
        self._inst = inst
        self._window = None

    def info(self):
        return self._inst.info()

    def latest(self):
        return self._inst.check_latest()

    def start(self, opts=None):
        opts = opts or {}
        self._inst.start(bool(opts.get("desktop", True)), opts.get("dir", ""), bool(opts.get("force")))
        return True

    def status(self):
        return self._inst.state

    def choose_dir(self):
        import webview

        dialog = getattr(getattr(webview, "FileDialog", None), "FOLDER", None) or webview.FOLDER_DIALOG
        res = self._window.create_file_dialog(dialog, directory=str(self._inst.folder.parent))
        if not res:
            return ""
        chosen = Path(res[0] if isinstance(res, (list, tuple)) else res)
        if chosen.name != "Lorota Converter":
            chosen = chosen / "Lorota Converter"
        self._inst.folder = chosen
        return str(chosen)

    def launch(self):
        self._inst.launch()
        threading.Timer(0.6, self._window.destroy).start()

    def close(self):
        self._window.destroy()

    def minimize(self):
        self._window.minimize()


def relaunch_from_temp(args: list) -> bool:
    """Para atualizar ou desinstalar, o instalador não pode estar dentro da pasta que vai apagar."""
    if not FROZEN:
        return False
    me = Path(sys.executable)
    tmp_dir = Path(tempfile.gettempdir())
    if me.parent == tmp_dir:
        return False
    copy = tmp_dir / "Lorota Instalador (temp).exe"
    shutil.copy2(me, copy)
    subprocess.Popen([str(copy), *args], close_fds=True)
    return True


def main():
    import webview

    args = sys.argv[1:]
    if args[:1] == ["--atualizar"]:
        mode, folder, pid = "atualizar", Path(args[1]), int(args[2]) if len(args) > 2 else 0
    elif args[:1] == ["--desinstalar"]:
        if relaunch_from_temp(args):
            return
        mode, folder, pid = "desinstalar", registered_dir() or (Path(sys.executable).parent if FROZEN else DEFAULT_DIR), 0
    else:
        mode, folder, pid = "instalar", registered_dir() or DEFAULT_DIR, 0

    inst = Installer(mode, folder, pid)
    api = Api(inst)
    api._window = webview.create_window(
        "Lorota Instalador", str(RES / "instalador.html"), js_api=api, width=580, height=660,
        resizable=False, frameless=True, easy_drag=False, background_color="#0d0716")
    webview.start()


if __name__ == "__main__":
    main()
