
import os
import oracledb
from dotenv import load_dotenv
from pathlib import Path

# Locate .env in the main Ecommerce folder
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)

# Read Oracle credentials
ORACLE_USER = os.getenv("ORACLE_USER")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD")
ORACLE_DSN = os.getenv("ORACLE_DSN")


def get_connection():

    # Check credentials before connecting
    if not ORACLE_USER:
        raise ValueError("ORACLE_USER is missing from .env")

    if not ORACLE_PASSWORD:
        raise ValueError("ORACLE_PASSWORD is missing from .env")

    if not ORACLE_DSN:
        raise ValueError("ORACLE_DSN is missing from .env")

    connection = oracledb.connect(
        user=ORACLE_USER,
        password=ORACLE_PASSWORD,
        dsn=ORACLE_DSN
    )

    return connection


if __name__ == "__main__":

    try:
        con = get_connection()

        print("Oracle Connected Successfully!")
        print("Connected User:", ORACLE_USER)
        print("Oracle Version:", con.version)

        con.close()

    except Exception as e:
        print("Connection Failed:", e)
