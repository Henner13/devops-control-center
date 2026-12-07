import re

PATRON_NAME = re.compile(r"[a-z0-9][a-z0-9+.-]{0,99}")


def validate_package_name(name):
    if not PATRON_NAME.fullmatch(name):
        raise ValueError("Paquete no válido")
    return name
