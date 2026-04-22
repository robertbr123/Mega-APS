"""
MegaAPS Launcher — compilado com PyInstaller como MegaAPS.exe

Comportamento:
  - Primeira execução: instala Python deps + faz npm build (silencioso)
  - Execuções seguintes: sobe API + Frontend sem nenhuma janela
  - Duplo clique se já estiver rodando: apenas abre o navegador
  - Mostra notificação no balão do Windows com o status
"""
import ctypes
import os
import subprocess
import sys
import time
import webbrowser
from datetime import datetime
from pathlib import Path

# ----------------------------------------------------------------
# Caminhos
# ----------------------------------------------------------------
ROOT = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
LOGS       = ROOT / "logs"
PID_FILE   = ROOT / "mega-aps.pid"
API_LOG    = LOGS / "api.log"
FRONT_LOG  = LOGS / "frontend.log"
INICIO_LOG = LOGS / "inicio.log"
SETUP_FLAG = ROOT / "licenca.setup"          # criado após cadastro — indica setup feito

# ----------------------------------------------------------------
# Flags Windows: sem janela, processo desacoplado
# ----------------------------------------------------------------
CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008
FLAGS = CREATE_NO_WINDOW | DETACHED_PROCESS


# ----------------------------------------------------------------
# Notificação balão Windows (sem dependências externas)
# ----------------------------------------------------------------
def _notificar(titulo: str, mensagem: str, icone: int = 1) -> None:
    """Exibe balão na barra de tarefas usando a API Windows nativa.
    icone: 1=info  2=aviso  3=erro
    """
    try:
        NIF_MESSAGE = 0x01
        NIF_ICON    = 0x02
        NIF_TIP     = 0x04
        NIF_INFO    = 0x10
        NIIF_INFO   = 0x01
        NIIF_WARNING= 0x02
        NIIF_ERROR  = 0x03
        WM_USER     = 0x400
        IDI_MAP     = {1: NIIF_INFO, 2: NIIF_WARNING, 3: NIIF_ERROR}

        shell32 = ctypes.windll.shell32
        user32  = ctypes.windll.user32

        class NOTIFYICONDATA(ctypes.Structure):
            _fields_ = [
                ("cbSize",           ctypes.c_ulong),
                ("hWnd",             ctypes.c_void_p),
                ("uID",              ctypes.c_uint),
                ("uFlags",           ctypes.c_uint),
                ("uCallbackMessage", ctypes.c_uint),
                ("hIcon",            ctypes.c_void_p),
                ("szTip",            ctypes.c_wchar * 128),
                ("dwState",          ctypes.c_ulong),
                ("dwStateMask",      ctypes.c_ulong),
                ("szInfo",           ctypes.c_wchar * 256),
                ("uVersion",         ctypes.c_uint),
                ("szInfoTitle",      ctypes.c_wchar * 64),
                ("dwInfoFlags",      ctypes.c_ulong),
            ]

        nid = NOTIFYICONDATA()
        nid.cbSize    = ctypes.sizeof(NOTIFYICONDATA)
        nid.uFlags    = NIF_ICON | NIF_TIP | NIF_MESSAGE | NIF_INFO
        nid.szTip     = "Mega APS"
        nid.szInfo    = mensagem[:255]
        nid.szInfoTitle = titulo[:63]
        nid.dwInfoFlags = IDI_MAP.get(icone, NIIF_INFO)
        nid.hIcon     = user32.LoadIconW(None, ctypes.c_wchar_p(32512))  # IDI_APPLICATION

        shell32.Shell_NotifyIconW(0, ctypes.byref(nid))  # NIM_ADD
        time.sleep(3)
        shell32.Shell_NotifyIconW(2, ctypes.byref(nid))  # NIM_DELETE
    except Exception:
        pass  # notificação é opcional — falha silenciosa


# ----------------------------------------------------------------
# Utilitários
# ----------------------------------------------------------------
def _log(msg: str) -> None:
    LOGS.mkdir(exist_ok=True)
    with open(INICIO_LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n")


def _porta_em_uso(porta: int) -> bool:
    try:
        r = subprocess.run(
            ["netstat", "-ano"],
            capture_output=True, text=True,
            creationflags=CREATE_NO_WINDOW,
        )
        return f":{porta} " in r.stdout and "LISTENING" in r.stdout
    except Exception:
        return False


def _run_silencioso(cmd: list[str], cwd: Path, log: Path, timeout: int | None = None) -> int:
    """Roda comando e aguarda finalizar. Retorna código de saída."""
    LOGS.mkdir(exist_ok=True)
    with open(log, "a", encoding="utf-8") as lf:
        proc = subprocess.run(
            cmd, cwd=str(cwd),
            stdout=lf, stderr=lf, stdin=subprocess.DEVNULL,
            creationflags=CREATE_NO_WINDOW,
            timeout=timeout,
        )
    return proc.returncode


def _iniciar_background(cmd: list[str], cwd: Path, log: Path) -> subprocess.Popen:
    """Inicia processo em background sem janela. Retorna Popen."""
    LOGS.mkdir(exist_ok=True)
    lf = open(log, "a", encoding="utf-8")
    return subprocess.Popen(
        cmd, cwd=str(cwd),
        stdout=lf, stderr=lf, stdin=subprocess.DEVNULL,
        creationflags=FLAGS,
    )


def _npm(args: list[str], cwd: Path, log: Path, aguardar: bool = True):
    """Chama npm via cmd /c (necessário no Windows)."""
    cmd = ["cmd", "/c", "npm"] + args
    if aguardar:
        return _run_silencioso(cmd, cwd, log)
    else:
        return _iniciar_background(cmd, cwd, log)


# ----------------------------------------------------------------
# Setup de primeira execução
# ----------------------------------------------------------------
SETUP_DONE_FILE = ROOT / ".mega-setup-ok"


def _precisa_setup() -> bool:
    return not SETUP_DONE_FILE.exists()


def _cmd_existe(nome: str) -> bool:
    """Verifica se um comando está disponível no PATH (excluindo stubs da Microsoft Store)."""
    try:
        r = subprocess.run(["where", nome], capture_output=True, text=True,
                           creationflags=CREATE_NO_WINDOW)
        if r.returncode != 0:
            return False
        # Ignora o stub da Microsoft Store (abre a loja, não roda de verdade)
        paths = [p.strip() for p in r.stdout.strip().splitlines() if p.strip()]
        real_paths = [p for p in paths if "WindowsApps" not in p]
        return len(real_paths) > 0
    except Exception:
        return False


def _python_exe() -> str:
    """Retorna o caminho completo do python.exe real (não o stub da Store).
    Tenta: where python → filtra WindowsApps → testa --version.
    Fallback: caminhos padrão de instalação.
    """
    # 1. Procura via where, excluindo stubs
    try:
        r = subprocess.run(["where", "python"], capture_output=True, text=True,
                           creationflags=CREATE_NO_WINDOW)
        if r.returncode == 0:
            for p in r.stdout.strip().splitlines():
                p = p.strip()
                if not p or "WindowsApps" in p:
                    continue
                # Verifica que roda de verdade
                try:
                    v = subprocess.run([p, "--version"], capture_output=True,
                                       creationflags=CREATE_NO_WINDOW, timeout=10)
                    if v.returncode == 0:
                        return p
                except Exception:
                    pass
    except Exception:
        pass

    # 2. Caminhos padrão de instalação
    candidatos = [
        r"C:\Program Files\Python312\python.exe",
        r"C:\Program Files\Python311\python.exe",
        r"C:\Program Files\Python313\python.exe",
    ]
    # Instalação por usuário
    appdata = os.environ.get("LOCALAPPDATA", "")
    if appdata:
        for v in ("Python312", "Python311", "Python313"):
            candidatos.append(os.path.join(appdata, "Programs", "Python", v, "python.exe"))

    for c in candidatos:
        if Path(c).exists():
            try:
                r = subprocess.run([c, "--version"], capture_output=True,
                                   creationflags=CREATE_NO_WINDOW, timeout=10)
                if r.returncode == 0:
                    return c
            except Exception:
                pass

    # 3. Último recurso: espera estar no PATH mesmo assim
    return "python"


def _instalar_python() -> bool:
    """Baixa e instala Python 3.12 silenciosamente."""
    _log("Python não encontrado — baixando instalador...")
    _notificar("Mega APS — Instalação", "Baixando Python 3.12... aguarde.", 1)

    url = "https://www.python.org/ftp/python/3.12.9/python-3.12.9-amd64.exe"
    installer = Path(os.environ.get("TEMP", "C:\\Temp")) / "python_installer.exe"

    ret = _run_silencioso(
        ["curl", "-L", "-o", str(installer), url],
        cwd=ROOT, log=LOGS / "setup.log",
    )
    if ret != 0 or not installer.exists():
        _log("ERRO: falha ao baixar Python")
        _notificar("Mega APS — Erro", "Falha ao baixar Python.\nVerifique a conexão com a internet.", 3)
        return False

    _log("Instalando Python 3.12...")
    _notificar("Mega APS — Instalação", "Instalando Python 3.12... aguarde.", 1)
    ret = _run_silencioso(
        [str(installer), "/quiet", "InstallAllUsers=1", "PrependPath=1", "Include_pip=1"],
        cwd=ROOT, log=LOGS / "setup.log", timeout=300,
    )
    try:
        installer.unlink()
    except Exception:
        pass

    if ret != 0:
        _log(f"ERRO: instalação Python retornou {ret}")
        _notificar("Mega APS — Erro", "Falha ao instalar Python.", 3)
        return False

    _log("Python instalado com sucesso.")
    return True


def _instalar_nodejs() -> bool:
    """Baixa e instala Node.js 22 LTS silenciosamente."""
    _log("Node.js não encontrado — baixando instalador...")
    _notificar("Mega APS — Instalação", "Baixando Node.js 22 LTS... aguarde.", 1)

    url = "https://nodejs.org/dist/v22.14.0/node-v22.14.0-x64.msi"
    installer = Path(os.environ.get("TEMP", "C:\\Temp")) / "node_installer.msi"

    ret = _run_silencioso(
        ["curl", "-L", "-o", str(installer), url],
        cwd=ROOT, log=LOGS / "setup.log",
    )
    if ret != 0 or not installer.exists():
        _log("ERRO: falha ao baixar Node.js")
        _notificar("Mega APS — Erro", "Falha ao baixar Node.js.\nVerifique a conexão com a internet.", 3)
        return False

    _log("Instalando Node.js 22...")
    _notificar("Mega APS — Instalação", "Instalando Node.js 22... aguarde.", 1)
    ret = _run_silencioso(
        ["msiexec", "/i", str(installer), "/quiet", "/norestart"],
        cwd=ROOT, log=LOGS / "setup.log", timeout=300,
    )
    try:
        installer.unlink()
    except Exception:
        pass

    if ret != 0:
        _log(f"ERRO: instalação Node.js retornou {ret}")
        _notificar("Mega APS — Erro", "Falha ao instalar Node.js.", 3)
        return False

    _log("Node.js instalado com sucesso.")
    return True


def _recarregar_path() -> None:
    """Recarrega o PATH do registro do Windows para o processo atual."""
    try:
        import winreg
        chaves = [
            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
            (winreg.HKEY_CURRENT_USER,  r"Environment"),
        ]
        caminhos = []
        for hive, subkey in chaves:
            try:
                with winreg.OpenKey(hive, subkey) as k:
                    val, _ = winreg.QueryValueEx(k, "Path")
                    caminhos.append(val)
            except Exception:
                pass
        if caminhos:
            os.environ["PATH"] = ";".join(caminhos) + ";" + os.environ.get("PATH", "")
    except Exception:
        pass


def _garantir_dependencias_sistema() -> bool:
    """Verifica e instala Python e Node.js se necessário. Retorna True se OK."""
    precisa_python = not _cmd_existe("python")
    precisa_node   = not _cmd_existe("node")

    if not precisa_python and not precisa_node:
        return True  # tudo já instalado

    _log("=== INSTALAÇÃO DE DEPENDÊNCIAS DO SISTEMA ===")

    if precisa_python:
        if not _instalar_python():
            return False
        _recarregar_path()
        # Adiciona caminhos padrão explicitamente
        os.environ["PATH"] = (
            r"C:\Program Files\Python312;"
            r"C:\Program Files\Python312\Scripts;"
            + os.environ.get("PATH", "")
        )

    if precisa_node:
        if not _instalar_nodejs():
            return False
        _recarregar_path()
        if not _cmd_existe("node"):
            os.environ["PATH"] = r"C:\Program Files\nodejs;" + os.environ.get("PATH", "")

    return True


def _fazer_setup() -> bool:
    """Instala dependências Python e faz build do frontend. Retorna True se OK."""
    _notificar("Mega APS", "Configurando pela primeira vez... aguarde.", 1)
    _log("=== SETUP INICIAL ===")

    # 1. pip install
    _log("pip install requirements.txt")
    py = _python_exe()
    _log(f"Usando Python: {py}")
    ret = _run_silencioso(
        [py, "-m", "pip", "install", "-r", str(ROOT / "requirements.txt"), "--quiet"],
        cwd=ROOT, log=LOGS / "setup.log",
    )
    if ret != 0:
        _log(f"ERRO pip install (código {ret})")
        _notificar("Mega APS — Erro", "Falha ao instalar dependências Python.\nVeja logs/setup.log", 3)
        return False

    # 2. (npm não é mais necessário: frontend/dist é servido diretamente pelo FastAPI)

    SETUP_DONE_FILE.write_text("ok", encoding="utf-8")
    _log("Setup concluído com sucesso.")
    return True


# ----------------------------------------------------------------
# Fluxo principal
# ----------------------------------------------------------------
def main() -> None:
    # Já rodando? Só abre o navegador.
    if _porta_em_uso(8080):
        _log("Já rodando — abrindo navegador.")
        webbrowser.open("http://localhost:8080")
        return

    # Garante Python e Node.js instalados no sistema
    if not _garantir_dependencias_sistema():
        return

    # Primeira execução: instala deps Python + build frontend
    if _precisa_setup():
        ok = _fazer_setup()
        if not ok:
            return

    _log("Iniciando serviços...")
    _notificar("Mega APS", "Iniciando... o navegador abrirá em instantes.", 1)

    # Inicia API (também serve o frontend estático)
    py = _python_exe()
    _log(f"Python executável: {py}")
    proc_api = _iniciar_background(
        [py, "-m", "uvicorn", "app.api.main:app",
         "--host", "127.0.0.1", "--port", "8080"],
        cwd=ROOT, log=API_LOG,
    )
    _log(f"API iniciada (PID {proc_api.pid})")

    # Salva marcador
    with open(PID_FILE, "w", encoding="utf-8") as f:
        f.write(f"api={proc_api.pid}\n")

    # Aguarda API subir (max 30s)
    for _ in range(30):
        if _porta_em_uso(8080):
            break
        time.sleep(1)
    webbrowser.open("http://localhost:8080")
    _log("Navegador aberto. Sistema pronto.")


if __name__ == "__main__":
    main()
