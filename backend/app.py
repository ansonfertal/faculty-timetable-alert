import threading
import time
from datetime import datetime, timezone, timedelta
import requests
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Replace with your unique ntfy topic name from the mobile app
NTFY_TOPIC = "aisat-faculty-alert-9821"
IST = timezone(timedelta(hours=5, minutes=30))
sent_alerts_today = set()

# In-memory sample timetable data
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
]


def send_mobile_notification(title, message):
    try:
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=message.encode("utf-8"),
            headers={
                "Title": title,
                "Priority": "high",
                "Tags": "bell,books",
            },
            timeout=5,
        )
    except Exception as e:
        print(f"Mobile notification failed: {e}")


def background_alert_worker():
    while True:
        now = datetime.now(IST)
        today_name = now.strftime("%A")
        date_key = now.strftime("%Y-%m-%d")
        current_minutes = now.hour * 60 + now.minute

        for slot in timetable:
            if not slot.get("alertEnabled"):
                continue
            if slot["day"].lower() != today_name.lower():
                continue

            hh, mm = map(int, slot["startTime"].split(":"))
            start_minutes = hh * 60 + mm
            diff = start_minutes - current_minutes
            alert_id = f"{date_key}-{slot['id']}"

            # Trigger push alert between 0 and 5 minutes before class
            if 0 <= diff <= 5 and alert_id not in sent_alerts_today:
                sent_alerts_today.add(alert_id)
                send_mobile_notification(
                    f"Class in {diff} min: {slot['courseCode']}",
                    f"{slot['subject']} starts at {slot['startTime']} in {slot['room']}.",
                )
        time.sleep(30)


# Start background alert checker automatically when the container starts
threading.Thread(target=background_alert_worker, daemon=True).start()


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


@app.route("/api/test-mobile-alert", methods=["POST"])
def test_mobile_alert():
    send_mobile_notification(
        "Test Class Alert: OECST613",
        "Mobile push notifications from your AWS EC2 container are working!",
    )
    return jsonify({"status": "sent"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)