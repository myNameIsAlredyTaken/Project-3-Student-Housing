from flask import Blueprint, render_template, redirect, url_for
from mock_data import *
from app import current_user

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")

@reports_bp.route("/reports")
def my_reports():
    user = current_user()
    if user is None:
        return redirect(url_for("login"))

    # ACCESS RULE: staff see everything, students only see their own reports
    if user["role"] == "staff":
        visible = reports
    else:
        visible = [r for r in reports if r["owner"] == user["name"]]

    return render_template("reports.html", reports=visible, statuses=STATUSES)


@reports_bp.route("/reports/<int:report_id>/status", methods=["POST"])
def update_status():
    return redirect(url_for("my_reports"))
