from flask import Blueprint, render_template, redirect, request, url_for
from mock_data import *
from helpers import current_user

report_bp = Blueprint("maintenance", __name__, url_prefix="/maintenance")

@report_bp.route("/maintenance", methods=["GET", "POST"])
def report():
    user = current_user()
    if user is None:
        return redirect(url_for("login"))  # access rule: you must be logged in

    if request.method == "POST":
       return redirect(url_for("my_reports"))

    return render_template("reports.html", categories=CATEGORIES, error=None)
