from mock_data import *
from flask import session, Blueprint

def current_user():
    """Return the logged-in user as a dict, or None."""
    name = session.get("username")
    if name is None:
        return None
    return {"name": name, "role": USERS[name]["role"]}



helper_bp = Blueprint("login", __name__, url_prefix="/login")

@helper_bp.context_processor
def inject_user():
    """Makes the variable `user` available in EVERY template (the navbar in base.html uses it)."""
    return {"user": current_user()}

