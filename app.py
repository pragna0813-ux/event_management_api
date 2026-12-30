from functools import wraps
from flask import Flask, jsonify, request

app = Flask(__name__)

# Simple in-memory users for authentication & roles
# For testing, pass headers: X-User: admin  (or X-User: pragna)
USERS = {
    "admin": {"role": "admin", "password": "admin123"},
    "pragna": {"role": "user", "password": "user123"},
}

# Sample events (in-memory storage)
events = [
    {
        "id": 1,
        "title": "Python Flask Workshop",
        "description": "Hands-on backend API building with Flask.",
        "date": "2027-01-10",
        "time": "10:00 AM",
        "location": "Bengaluru",
        "capacity": 2,
        "registered_users": [],
    },
    {
        "id": 2,
        "title": "Hackathon Prep Meetup",
        "description": "Team brainstorming and project pitching.",
        "date": "2027-01-15",
        "time": "02:00 PM",
        "location": "Mangaluru",
        "capacity": 50,
        "registered_users": [],
    },
]
next_event_id = 3


def require_auth(admin_only=False):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            username = request.headers.get("X-User")
            password = request.headers.get("X-Password")

            if not username or not password:
                return jsonify({"error": "Missing X-User or X-Password header"}), 401

            user = USERS.get(username)
            if not user or user["password"] != password:
                return jsonify({"error": "Invalid credentials"}), 401

            if admin_only and user["role"] != "admin":
                return jsonify({"error": "Admin access required"}), 403

            request.current_user = username
            return f(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/")
def home():
    return jsonify({"message": "Event Management System API is running!"})


# 1. View all events (with optional ?date= and ?location= filters)
@app.route("/events", methods=["GET"])
def get_events():
    date_filter = request.args.get("date", "").strip()
    location_filter = request.args.get("location", "").strip().lower()

    results = events
    if date_filter:
        results = [e for e in results if e["date"] == date_filter]
    if location_filter:
        results = [e for e in results if location_filter in e["location"].lower()]

    return jsonify(results), 200


# 2. View a single event
@app.route("/events/<int:event_id>", methods=["GET"])
def get_event(event_id):
    event = next((e for e in events if e["id"] == event_id), None)
    if not event:
        return jsonify({"error": "Event not found"}), 404
    return jsonify(event), 200


# 3. Create an event (Admin only)
@app.route("/events", methods=["POST"])
@require_auth(admin_only=True)
def create_event():
    global next_event_id
    data = request.get_json()
    required = ["title", "description", "date", "time", "location", "capacity"]
    if not data or any(field not in data for field in required):
        return jsonify({"error": f"Required fields: {', '.join(required)}"}), 400

    new_event = {
        "id": next_event_id,
        "title": data["title"],
        "description": data["description"],
        "date": data["date"],
        "time": data["time"],
        "location": data["location"],
        "capacity": int(data["capacity"]),
        "registered_users": [],
    }
    events.append(new_event)
    next_event_id += 1
    return jsonify({"message": "Event created", "event": new_event}), 201


# 4. Update an event (Admin only)
@app.route("/events/<int:event_id>", methods=["PUT"])
@require_auth(admin_only=True)
def update_event(event_id):
    event = next((e for e in events if e["id"] == event_id), None)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    data = request.get_json() or {}
    for field in ["title", "description", "date", "time", "location", "capacity"]:
        if field in data:
            event[field] = int(data[field]) if field == "capacity" else data[field]

    return jsonify({"message": "Event updated", "event": event}), 200


# 5. Delete an event (Admin only)
@app.route("/events/<int:event_id>", methods=["DELETE"])
@require_auth(admin_only=True)
def delete_event(event_id):
    global events
    event = next((e for e in events if e["id"] == event_id), None)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    events = [e for e in events if e["id"] != event_id]
    return jsonify({"message": f"Event {event_id} deleted"}), 200


# 6. Register for an event (checks capacity)
@app.route("/events/<int:event_id>/register", methods=["POST"])
@require_auth(admin_only=False)
def register_event(event_id):
    event = next((e for e in events if e["id"] == event_id), None)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    user = request.current_user
    if user in event["registered_users"]:
        return jsonify({"message": "Already registered for this event"}), 200

    if len(event["registered_users"]) >= event["capacity"]:
        return jsonify({"error": "Event is full (capacity reached)"}), 400

    event["registered_users"].append(user)
    return jsonify({"message": f"{user} registered for '{event['title']}'", "event": event}), 200


# 7. Cancel registration
@app.route("/events/<int:event_id>/register", methods=["DELETE"])
@require_auth(admin_only=False)
def cancel_registration(event_id):
    event = next((e for e in events if e["id"] == event_id), None)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    user = request.current_user
    if user not in event["registered_users"]:
        return jsonify({"error": "You are not registered for this event"}), 404

    event["registered_users"].remove(user)
    return jsonify({"message": f"Registration canceled for {user}", "event": event}), 200


if __name__ == "__main__":
    app.run(debug=True)