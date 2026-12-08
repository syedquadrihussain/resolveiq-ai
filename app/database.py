import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

load_dotenv()

url = URL.create(
    "postgresql+psycopg",
    username="resolveiq",
    password=os.getenv("POSTGRES_PASSWORD"),
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "5433")),
    database="resolveiq",
)
engine = create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


def check_db():
    with engine.connect() as connection:
        return connection.execute(text("SELECT 1")).scalar() == 1
