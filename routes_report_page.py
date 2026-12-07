import csv
import os
from datetime import date

import mysql.connector
from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

report_page_bp = Blueprint("report", __name__)

STATUS_LABELS = {
    "submitted": "Received",
    "received": "Received",
    "in_progress": "In progress",
    "resolved": "Resolved",
}


def _connect_to_database():
    required_settings = ("MYSQL_HOST", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE")
    missing = [setting for setting in required_settings if os.getenv(setting) is None]
    if missing:
        raise RuntimeError(
            "Missing MySQL configuration environment variable(s): " + ", ".join(missing)
        )

    return mysql.connector.connect(
        host=os.environ["MYSQL_HOST"],
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"],
    )


def _status_choices(cursor):
    cursor.execute("SHOW COLUMNS FROM `MAINTENANCE_REPORT` LIKE 'status'")
    column = cursor.fetchone()
    if column is None or not column["Type"].startswith("enum("):
        raise RuntimeError("MAINTENANCE_REPORT.status must be a MySQL ENUM")

    values = next(
        csv.reader(
            [column["Type"][5:-1]],
            delimiter=",",
            quotechar="'",
            escapechar="\\",
        )
    )
    return [
        {
            "value": value,
            "label": STATUS_LABELS.get(value.lower(), value.replace("_", " ").title()),
        }
        for value in values
    ]


def _page_url(view, property_name, query, report_id=None):
    values = {"view": view, "property": property_name, "q": query}
    if report_id is not None:
        values["report_id"] = report_id
    return url_for("report.report", **values)


def _current_user(cursor):
    user_id = session.get("user_id")
    if user_id is None:
        return None

    cursor.execute(
        """
        SELECT u.user_id, u.first_name, u.last_name, u.house_id,
               h.name AS house_name, r.role_name
        FROM `USER` AS u
        JOIN `ROLE` AS r ON r.role_id = u.role_id
        LEFT JOIN `HOUSE` AS h ON h.house_id = u.house_id
        WHERE u.user_id = %s
        """,
        (user_id,),
    )
    return cursor.fetchone()


def _load_reports(cursor, user):
    query = """
        SELECT mr.report_id AS id, mr.title, mr.description, mr.status,
               mr.created_at, mr.house_id, h.name AS house,
               CONCAT(u.first_name, ' ', u.last_name) AS submitted_by,
               mr.submitted_by AS owner_id
        FROM `MAINTENANCE_REPORT` AS mr
        JOIN `HOUSE` AS h ON h.house_id = mr.house_id
        JOIN `USER` AS u ON u.user_id = mr.submitted_by
    """
    params = ()
    if user["role_name"].lower() != "staff":
        query += " WHERE mr.submitted_by = %s"
        params = (user["user_id"],)
    query += " ORDER BY mr.created_at DESC, mr.report_id DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    for row in rows:
        row["status_value"] = row["status"]
        row["status"] = STATUS_LABELS.get(
            row["status"].lower(), row["status"].replace("_", " ").title()
        )
        row["date"] = row["created_at"].strftime("%b %d, %Y")
    return rows


@report_page_bp.route("/report", methods=["GET", "POST"])
def report():
    user_id = session.get("user_id")
    if user_id is None:
        return redirect(url_for("login.login"))

    connection = _connect_to_database()
    cursor = connection.cursor(dictionary=True)
    try:
        user = _current_user(cursor)
        if user is None:
            session.clear()
            return redirect(url_for("login.login"))

        role = user["role_name"].lower()
        if role not in ("student", "staff"):
            abort(403)

        if request.method == "POST":
            if role != "student":
                abort(403)
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            if (
                not title
                or len(title) > 80
                or not description
                or len(description) > 1000
            ):
                abort(
                    400,
                    "A title (up to 80 characters) and description (up to "
                    "1000 characters) are required.",
                )
            if user["house_id"] is None:
                abort(400, "Your account must be assigned to a house before submitting a report.")

            cursor.execute(
                """
                INSERT INTO `MAINTENANCE_REPORT` (title, description, submitted_by, house_id)
                VALUES (%s, %s, %s, %s)
                """,
                (title, description, user["user_id"], user["house_id"]),
            )
            connection.commit()
            flash("Your maintenance report was submitted.")
            return redirect(url_for("report.report"))

        cursor.execute("SELECT house_id, name FROM `HOUSE` ORDER BY name")
        houses = cursor.fetchall()
        reports = _load_reports(cursor, user)
        statuses = _status_choices(cursor)

        view = request.args.get("view", "staff" if role == "staff" else "student")
        if role != "staff" or view != "staff":
            view = "student"

        properties = [house["name"] for house in houses]
        default_property = user["house_name"] if view == "student" else (
            properties[0] if properties else ""
        )
        selected_property = request.args.get("property", default_property)
        if selected_property not in properties and selected_property != user["house_name"]:
            selected_property = default_property

        property_reports = [
            item for item in reports if item["house"] == selected_property
        ]
        query = request.args.get("q", "").strip()
        visible_reports = [
            item for item in property_reports
            if not query or query.casefold() in " ".join(
                (item["title"], item["house"], item["submitted_by"])
            ).casefold()
        ]

        report_id = request.args.get("report_id", type=int)
        selected_report = next(
            (item for item in visible_reports if item["id"] == report_id), None
        )

        return render_template(
            "report.html",
            view=view,
            properties=properties,
            selected_property=selected_property,
            query=query,
            my_reports=[item for item in reports if item["owner_id"] == user["user_id"]],
            property_reports=property_reports,
            visible_reports=visible_reports,
            selected_report=selected_report,
            statuses=statuses,
            today_label=date.today().strftime("%A, %B %d, %Y"),
            unread_count=0,
            page_url=_page_url,
        )
    finally:
        cursor.close()
        connection.close()


@report_page_bp.route("/reports/<int:report_id>/status", methods=["POST"])
def update_report_status(report_id):
    user_id = session.get("user_id")
    if user_id is None:
        return redirect(url_for("login.login"))

    connection = _connect_to_database()
    cursor = connection.cursor(dictionary=True)
    try:
        user = _current_user(cursor)
        if user is None:
            session.clear()
            return redirect(url_for("login.login"))
        if user["role_name"].lower() != "staff":
            abort(403)

        statuses = _status_choices(cursor)
        status_value = request.form.get("status")
        if status_value not in {status["value"] for status in statuses}:
            abort(400, "Invalid report status.")

        cursor.execute(
            "SELECT report_id FROM `MAINTENANCE_REPORT` WHERE report_id = %s",
            (report_id,),
        )
        if cursor.fetchone() is None:
            abort(404)

        cursor.execute(
            "UPDATE `MAINTENANCE_REPORT` SET status = %s WHERE report_id = %s",
            (status_value, report_id),
        )
        connection.commit()

        flash("Report status updated.")
        return redirect(
            url_for(
                "report.report",
                view="staff",
                property=request.form.get("property", ""),
                q=request.form.get("q", ""),
                report_id=report_id,
            )
        )
    finally:
        cursor.close()
        connection.close()
