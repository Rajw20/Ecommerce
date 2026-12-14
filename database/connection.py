import os
import oracledb
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Open an Oracle connection using settings from the .env file."""
    user = os.getenv("ORACLE_USER")
    password = os.getenv("ORACLE_PASSWORD")
    dsn = os.getenv("ORACLE_DSN", "localhost:1521/XEPDB1")

    if not user or not password:
        raise RuntimeError(
            "Set ORACLE_USER and ORACLE_PASSWORD in your .env file. "
            "Copy .env.example to .env first."
        )

    return oracledb.connect(user=user, password=password, dsn=dsn)
