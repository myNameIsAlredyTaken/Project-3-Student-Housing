from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from db_connector import get_db_connection
from helpers import current_user
from routes_maintenance_inbox import load_reports


report_page_bp = Blueprint("report", __name__)


@report_page_bp.route("/report", methods=["GET", "POST"])
def report():
    user = current_user()
    if user is None:
        return redirect(url_for("login.login"))
    if user["role_name"].lower() != "student":
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        if not title or len(title) > 80 or not description or len(description) > 1000:
            abort(
                400,
                "A title (up to 80 characters) and description (up to "
                "1000 characters) are required.",
            )
        if user["house_id"] is None:
            abort(400, "Your account must be assigned to a house before submitting a report.")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        if request.method == "POST":
            cursor.execute(
                """
                INSERT INTO `MAINTENANCE_REPORT`
                    (title, description, submitted_by, house_id, created_at)
                VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
                """,
                (title, description, user["user_id"], user["house_id"]),
            )
            connection.commit()
            flash("Your maintenance report was submitted.")
            return redirect(url_for("report.report"))

        reports = load_reports(cursor, user["user_id"])
        return render_template(
            "report.html",
            user=user,
            reports=reports,
            today_label=date.today().strftime("%A, %B %d, %Y"),
            current_year=date.today().year,
        )
    finally:
        cursor.close()
        connection.close()
