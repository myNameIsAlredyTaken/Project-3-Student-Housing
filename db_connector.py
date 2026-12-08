import os

from mysql import connector


def get_db_config() -> dict[str, str | int]:
    """Return MySQL connection settings from the environment."""
    user = os.getenv("MYSQL_USER")
    database = os.getenv("MYSQL_DATABASE")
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

    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": port,
        "user": user,
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": database,
    }


def get_db_connection():
    """Create and return a MySQL connection using the shared configuration."""
    return connector.connect(**get_db_config())
