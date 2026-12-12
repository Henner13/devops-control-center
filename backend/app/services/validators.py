import re

PATRON_NAME = re.compile(r"[a-z0-9][a-z0-9+.-]{0,99}") 
 
def validate_package_name(name):
    # apt-get interpreta "paquete-" como desinstalar ese paquete
    if not PATRON_NAME.fullmatch(name) or name.endswith("-"):
        raise ValueError("Paquete no válido")
    return name
