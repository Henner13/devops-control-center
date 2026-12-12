import os
import subprocess

from app.core.config import settings

ANSIBLE_TIMEOUT_SECONDS = 60


def run_ping(server):
    command = [
        "ansible",
        "all",
        "-i", f"{server.ip_address},",
        "-u", settings.ssh_user,
        "--private-key", settings.ssh_key_path,
        "-e", f"ansible_port={server.ssh_port}",
        "-m", "ping",
    ]
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=ANSIBLE_TIMEOUT_SECONDS,
        env={**os.environ, "ANSIBLE_HOST_KEY_CHECKING": "False"},
    )
    return result.returncode == 0, result.stdout + result.stderr