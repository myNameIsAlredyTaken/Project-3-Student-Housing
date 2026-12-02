from flask import Blueprint, render_template

login_bp = Blueprint("login", __name__, url_prefix="/login")

@login_bp.route("/login", methods=["GET", "POST"])
def login():
    return render_template("login.html")  # GET (or failed POST): show the form
