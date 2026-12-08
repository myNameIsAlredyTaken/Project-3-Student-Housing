# Project-3-Student-Housing

## MySQL connection

The reusable MySQL connection helper is in `db_connector.py`. Set these
environment variables before starting the app:

- `MYSQL_USER` and `MYSQL_DATABASE` are required.
- `MYSQL_PASSWORD` is optional and defaults to an empty password.
- `MYSQL_HOST` defaults to `localhost`.
- `MYSQL_PORT` defaults to `3306`.

Import `get_db_connection` wherever a database connection is needed:

```python
from db_connector import get_db_connection

connection = get_db_connection()
```

Install the project's dependencies with `pip install -r requirements.txt`.
