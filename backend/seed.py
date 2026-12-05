import getpass

from app.db.database import SessionLocal
from app.models.role import Role
from app.schemas.user import UserCreate
from app.services.user_service import create_user
from pydantic import ValidationError

ROLES = {
    "Administrator": "Acceso total",
    "Operador": "Gestiona servidores",
    "Viewer": "Solo lectura",
}

def main():
    with SessionLocal() as db:
        for name, description in ROLES.items():
            if not db.query(Role).filter(Role.name == name).first():
                db.add(Role(name=name, description=description))
        db.commit()

        admin = db.query(Role).filter(Role.name == "Administrator").one()
        if admin.users:
            print("Ya existe un administrador")
            return

        while True:
            try:
                data = UserCreate(
                    username=input("Usuario: "),
                    email=input("Email: "),
                    password=getpass.getpass("Contraseña: "),
                    role_id=admin.id,
                )
                break
            except ValidationError as error:
                for item in error.errors():
                    print(f"{item['loc'][0]}: {item['msg']}")

        create_user(db, data)
        print("Administrador creado")

if __name__== "__main__":
    main()
