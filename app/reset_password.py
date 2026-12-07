import getpass
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import User
from app.security import hash_password


def main():
    if len(sys.argv) != 2:
        print("Usage: python -m app.reset_password USERNAME")
        return
    username = sys.argv[1]
    password = getpass.getpass("New password (hidden, at least 8 characters): ")
    if len(password) < 8:
        print("Password is too short")
        return
    with Session(engine) as session:
        user = session.scalars(select(User).where(User.username == username)).first()
        if not user:
            print(f"No user named '{username}'")
            return
        user.password_hash = hash_password(password)
        session.commit()
    print("Password changed for", username)


if __name__ == "__main__":
    main()
