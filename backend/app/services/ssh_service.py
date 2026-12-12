import subprocess

from app.core.config import settings

TIMEOUT_SECONDS = 900


def run_ssh(server, command: str) -> tuple[int, str]:
    """Ejecuta un comando en el servidor y devuelve (codigo, salida)."""
    args = [
        "ssh",
        "-i", settings.ssh_key_path,
        "-p", str(server.ssh_port),
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=10",
        "-o", f"StrictHostKeyChecking={settings.ssh_host_key_check}",
        f"{settings.ssh_user}@{server.ip_address}",
        command,
    ]
    try:
        result = subprocess.run(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return 124, "Tiempo de espera agotado. El proceso puede seguir en el servidor."
    except OSError as error:
        return 127, f"No se pudo ejecutar ssh: {error}"
    return result.returncode, result.stdout
