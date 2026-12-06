import socket

TIMEOUT_SECONDS = 3

def check_server(server) -> str:
    try:
        with socket.create_connection(
            (server.ip_address, server.ssh_port),
            timeout=TIMEOUT_SECONDS
        ):
            return "online"
    except OSError:
        return "offline"
