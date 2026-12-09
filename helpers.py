from flask import g, session

from db_connector import get_db_connection


def current_user():
    """Return the authenticated user record for this request, if any."""
    if hasattr(g, "logged_in_user"):
        return g.logged_in_user

    user_id = session.get("user_id")
    if user_id is None:
        g.logged_in_user = None
        return None

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT u.user_id, u.first_name, u.last_name, u.email, u.house_id,
                   h.name AS house_name, h.address AS house_address,
                   r.role_name
            FROM `USER` AS u
            JOIN `ROLE` AS r ON r.role_id = u.role_id
            LEFT JOIN `HOUSE` AS h ON h.house_id = u.house_id
            WHERE u.user_id = %s
            """,
            (user_id,),
        )
        g.logged_in_user = cursor.fetchone()
        if g.logged_in_user is None:
            session.clear()
        return g.logged_in_user
    finally:
        cursor.close()
        connection.close()

