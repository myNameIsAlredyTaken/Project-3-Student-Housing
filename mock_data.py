# ---------------------------------------------------------------------------
# FAKE DATA. In the real project this is replaced by a database.
# The routes and templates below barely change when we do that.
# ---------------------------------------------------------------------------
USERS = {
    "alice": {"password": "demo", "role": "student"},
    "bob": {"password": "demo", "role": "student"},
    "staff": {"password": "demo", "role": "staff"},
}  # demo only: a real project must never store plain-text passwords

CATEGORIES = [
    ("heating", "Heating / air conditioning"),
    ("fire_alarm", "Fire alarm"),
    ("maintenance", "Maintenance"),
    ("noise", "Noise / disturbance"),
]
STATUSES = ["Received", "In progress", "Resolved"]

reports = [
    {"id": 1, "owner": "alice", "title": "Broken heater", "category": "heating",
     "urgency": "high", "description": "No heat in my room since Monday.", "status": "Received"},
    {"id": 2, "owner": "bob", "title": "Leaking tap", "category": "maintenance",
     "urgency": "low", "description": "The kitchen tap drips all night.", "status": "In progress"},
]

