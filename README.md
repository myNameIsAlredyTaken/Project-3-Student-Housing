# Project-3-Student-Housing

## Setup

1. Create a MySQL database with the `HOUSE`, `USER`, `ROLE`, `TASK`, and
   `MAINTENANCE_REPORT` tables and relationships used by this application.
2. Copy `.env.example` to `.env`, then set the MySQL username, password, and
   database name for your local database. `.env` is ignored by Git.
3. Install dependencies and start Flask:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python app.py
   ```

`db_connector.py` loads `.env` and provides the shared MySQL connection.
`MYSQL_HOST` defaults to `localhost`, `MYSQL_PORT` defaults to `3306`, and
`MYSQL_PASSWORD` may be empty for local MySQL installations. `MYSQL_USER` and
`MYSQL_DATABASE` must be set. `FLASK_SECRET_KEY` is required to sign login
sessions; use a long, unique secret outside local development.

The login flow uses `USER.email` and `USER.password_hash` (Werkzeug password
hashes). Students use `/report` to submit and review their own maintenance
reports. The `/reports` page is role-aware: staff see all reports by default
and can filter by house or update statuses, while students see only reports
they submitted. Students can also change the status of tasks assigned to their
own account.
