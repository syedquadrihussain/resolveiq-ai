import getpass
import sys

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import engine
from app.models import User
from app.security import hash_password


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in ("analyst", "reviewer"):
        print("Usage: python -m app.create_user USERNAME analyst|reviewer")
        return
    username, role = sys.argv[1], sys.argv[2]
    password = getpass.getpass("Password (hidden, at least 8 characters): ")
    if len(password) < 8:
        print("Password is too short")
        return
    try:
        with Session(engine) as session:
            session.add(User(username=username, password_hash=hash_password(password), role=role))
            session.commit()
    except IntegrityError:
        print(f"The user '{username}' already exists. Nothing was changed.")
        return
    print("User created:", username, role)


if __name__ == "__main__":
    main()
