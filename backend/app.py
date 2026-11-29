from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# In-memory sample timetable data matching frontend schema
timetable = [
    {
        "id": 1,
        "day": "Monday",
        "startTime": "09:00",
        "period": "Period 1",
        "courseCode": "OECST613",
        "subject": "Foundations of Cryptography",
        "room": "S6 CSE-A",
        "alertEnabled": True,
    },
    {
        "id": 2,
        "day": "Monday",
        "startTime": "11:00",
        "period": "Period 3",
        "courseCode": "CST301",
        "subject": "Formal Languages & Automata Theory",
        "room": "S5 CSE-B",
        "alertEnabled": True,
    },
    {
        "id": 3,
        "day": "Tuesday",
        "startTime": "10:00",
        "period": "Period 2",
        "courseCode": "CST305",
        "subject": "System Software",
        "room": "S5 CSE-A",
        "alertEnabled": True,
    },
    {
        "id": 4,
        "day": "Wednesday",
        "startTime": "14:00",
        "period": "Period 5",
        "courseCode": "CSL331",
        "subject": "System Software & Microprocessors Lab",
        "room": "Software Lab 2",
        "alertEnabled": True,
    },
    {
        "id": 5,
        "day": "Thursday",
        "startTime": "09:00",
        "period": "Period 1",
        "courseCode": "OECST613",
        "subject": "Foundations of Cryptography",
        "room": "S6 CSE-A",
        "alertEnabled": True,
    },
    {
        "id": 6,
        "day": "Friday",
        "startTime": "11:00",
        "period": "Period 3",
        "courseCode": "CST301",
        "subject": "Formal Languages & Automata Theory",
        "room": "S5 CSE-B",
        "alertEnabled": False,
    },
    {
        "id": 7,
        "day": "Saturday",
        "startTime": "18:00",
        "period": "Evening Slot",
        "courseCode": "DEV401",
        "subject": "DevOps & Containerization Workshop",
        "room": "Seminar Hall",
        "alertEnabled": True,
    },
]


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "service": "Faculty Timetable Backend"}), 200


@app.route("/api/timetable", methods=["GET"])
def get_timetable():
    return jsonify(timetable), 200


@app.route("/api/timetable", methods=["POST"])
def add_timetable_slot():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON payload"}), 400

    next_id = max((item["id"] for item in timetable), default=0) + 1
    new_slot = {
        "id": next_id,
        "day": data.get("day", "Monday"),
        "startTime": data.get("startTime", "10:00"),
        "period": data.get("period", "Added Slot"),
        "courseCode": data.get("courseCode", "CS000"),
        "subject": data.get("subject", "Untitled Subject"),
        "room": data.get("room", "TBA"),
        "alertEnabled": True,
    }
    timetable.append(new_slot)
    return jsonify(new_slot), 201


@app.route("/api/timetable/<int:slot_id>/toggle", methods=["PATCH"])
def toggle_slot_alert(slot_id):
    for slot in timetable:
        if slot["id"] == slot_id:
            slot["alertEnabled"] = not slot["alertEnabled"]
            return jsonify(slot), 200
    return jsonify({"error": "Slot not found"}), 404
@app.route("/api/timetable/<int:slot_id>", methods=["DELETE"])
def delete_timetable_slot(slot_id):
    global timetable
    initial_len = len(timetable)
    timetable = [slot for slot in timetable if slot["id"] != slot_id]
    if len(timetable) == initial_len:
        return jsonify({"error": "Slot not found"}), 404
    return jsonify({"message": "Slot deleted"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)