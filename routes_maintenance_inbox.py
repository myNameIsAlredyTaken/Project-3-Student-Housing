import csv
from datetime import date

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from db_connector import get_db_connection
from helpers import current_user


maintenance_inbox_bp = Blueprint("maintenance_inbox", __name__)

STATUS_LABELS = {
    "submitted": "Received",
    "in_progress": "In progress",
    "resolved": "Resolved",
}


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


def _page_url(property_name, query, report_id=None):
    values = {"property": property_name, "q": query}
    if report_id is not None:
        values["report_id"] = report_id
    return url_for("maintenance_inbox.inbox", **values)


def load_reports(cursor, submitted_by=None):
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
    if submitted_by is not None:
        query += " WHERE mr.submitted_by = %s"
        params = (submitted_by,)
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


@maintenance_inbox_bp.route("/reports")
def inbox():
    user = current_user()
    if user is None:
        return redirect(url_for("login.login"))
    role = user["role_name"].lower()
    if role not in {"student", "staff"}:
        abort(403)

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        reports = load_reports(
            cursor,
            submitted_by=user["user_id"] if role == "student" else None,
        )
        if role == "staff":
            cursor.execute("SELECT house_id, name FROM `HOUSE` ORDER BY name")
            houses = cursor.fetchall()
            properties = ["All properties"] + [house["name"] for house in houses]
            selected_property = request.args.get("property", "All properties")
            if selected_property not in properties:
                selected_property = "All properties"
            property_reports = (
                reports
                if selected_property == "All properties"
                else [item for item in reports if item["house"] == selected_property]
            )
            query = request.args.get("q", "").strip()
            visible_reports = [
                item for item in property_reports
                if not query or query.casefold() in " ".join(
                    (item["title"], item["house"], item["submitted_by"])
                ).casefold()
            ]
            report_id = request.args.get("report_id", type=int)
            selected_report = next(
                (item for item in visible_reports if item["id"] == report_id),
                visible_reports[0] if visible_reports else None,
            )
            statuses = _status_choices(cursor)
        else:
            properties = []
            selected_property = user["house_name"] or ""
            property_reports = reports
            visible_reports = reports
            selected_report = None
            query = ""
            statuses = []

        return render_template(
            "maintenance_inbox.html",
            view=role,
            user=user,
            properties=properties,
            selected_property=selected_property or "",
            query=query,
            my_reports=reports,
            property_reports=property_reports,
            visible_reports=visible_reports,
            selected_report=selected_report,
            statuses=statuses,
            today_label=date.today().strftime("%A, %B %d, %Y"),
            new_report_count=sum(
                item["status_value"] == "submitted" for item in property_reports
            ),
            page_url=_page_url,
            current_year=date.today().year,
        )
    finally:
        cursor.close()
        connection.close()


@maintenance_inbox_bp.route("/reports/<int:report_id>/status", methods=["POST"])
def update_report_status(report_id):
    user = current_user()
    if user is None:
        return redirect(url_for("login.login"))
    if user["role_name"].lower() != "staff":
        abort(403)

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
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
                "maintenance_inbox.inbox",
                property=request.form.get("property", ""),
                q=request.form.get("q", ""),
                report_id=report_id,
            )
        )
    finally:
        cursor.close()
        connection.close()
