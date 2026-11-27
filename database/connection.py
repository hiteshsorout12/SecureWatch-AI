from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

print("DB_HOST =", os.getenv("DB_HOST"))
print("DB_PORT =", os.getenv("DB_PORT"))
print("DB_NAME =", os.getenv("DB_NAME"))
print("DB_USER =", os.getenv("DB_USER"))
# NOTE: no longer printing DB_PASSWORD. This used to print the raw password
# to stdout on every single startup, which ends up sitting in plaintext in
# the logs/ directory and anything WinSW captures - anyone with read access
# to the logs can read the DB password. Just confirm it's set instead.
print("DB_PASSWORD =", "(set)" if os.getenv("DB_PASSWORD") else "(missing)")

DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:"
    f"{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:"
    f"{os.getenv('DB_PORT')}/"
    f"{os.getenv('DB_NAME')}"
)

engine = create_engine(DATABASE_URL)

from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

print("Database Engine Created Successfully")