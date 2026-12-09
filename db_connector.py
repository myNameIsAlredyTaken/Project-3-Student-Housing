import os

from dotenv import load_dotenv
from mysql import connector

load_dotenv()


def get_db_config() -> dict[str, str | int]:
    """Return MySQL connection settings from the environment."""
    user = os.getenv("MYSQL_USER", "").strip()
    database = os.getenv("MYSQL_DATABASE", "").strip()
    if not user:
        raise RuntimeError("Missing required MySQL environment variable: MYSQL_USER")
    if not database:
        raise RuntimeError(
            "Missing required MySQL environment variable: MYSQL_DATABASE"
        )

    try:
        port = int(os.getenv("MYSQL_PORT", "3306"))
    except ValueError as error:
        raise ValueError("MYSQL_PORT must be an integer") from error
    if not 1 <= port <= 65535:
        raise ValueError("MYSQL_PORT must be between 1 and 65535")

    return {
        "host": os.getenv("MYSQL_HOST", "localhost").strip() or "localhost",
        "port": port,
        "user": user,
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": database,
    }


def get_db_connection():
    """Create and return a MySQL connection using the shared configuration."""
    return connector.connect(**get_db_config())
