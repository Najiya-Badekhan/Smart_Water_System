
from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
from ai_model import predict_water_demand
from telegram_config import send_telegram_notification
from database import create_database

app = Flask(__name__)
create_database()


def get_db_connection():
    conn = sqlite3.connect("water_system.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    success = request.args.get("success")
    booking_id = request.args.get("booking_id")

    return render_template(
        "index.html",
        success=success,
        booking_id=booking_id
    )


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form["name"]
    mobile = request.form["mobile"]
    address = request.form["address"]
    quantity = request.form["quantity"]
    required_date = request.form["required_date"]
    request_type = request.form["request_type"]

    if request_type not in ["Normal", "Emergency"]:
        return "Invalid request type", 400

    conn = get_db_connection()

    cursor = conn.execute("""
        INSERT INTO water_requests
        (name, mobile, address, quantity, required_date, request_type)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        name, mobile, address, quantity,
        required_date, request_type
    ))

    booking_id = cursor.lastrowid
    conn.commit()
    conn.close()

    message = (
        "💧 NEW WATER BOOKING!\n\n"
        f"Booking ID: #{booking_id}\n"
        f"Customer: {name}\n"
        f"Mobile: {mobile}\n"
        f"Address: {address}\n"
        f"Quantity: {quantity}\n"
        f"Required Date: {required_date}\n"
        f"Request Type: {request_type}"
    )

    send_telegram_notification(message)

    return redirect(
        f"/?success=1&booking_id={booking_id}#request"
    )


# CUSTOMER BOOKING TRACKING
@app.route("/track", methods=["GET", "POST"])
def track_booking():
    booking = None
    searched = False

    if request.method == "POST":
        booking_id = request.form["booking_id"].strip()

        conn = get_db_connection()

        booking = conn.execute("""
            SELECT * FROM water_requests
            WHERE id = ?
        """, (booking_id,)).fetchone()

        conn.close()
        searched = True

    return render_template(
        "track.html",
        booking=booking,
        searched=searched
    )


# CHECK NEW BOOKING COUNT
@app.route("/booking_count")
def booking_count():
    conn = get_db_connection()

    total = conn.execute(
        "SELECT COUNT(*) FROM water_requests"
    ).fetchone()[0]

    conn.close()

    return jsonify({"total": total})


# ADMIN DASHBOARD
@app.route("/admin")
def admin():
    conn = get_db_connection()

    requests_data = conn.execute("""
        SELECT * FROM water_requests
        ORDER BY
            CASE WHEN request_type = 'Emergency' THEN 0 ELSE 1 END,
            id DESC
    """).fetchall()

    request_count = len(requests_data)

    if request_count > 0:
        quantities = [
            int(item["quantity"].split()[0])
            for item in requests_data
        ]

        average_quantity = sum(quantities) / request_count

        predicted_demand = predict_water_demand(
            request_count, average_quantity
        )
    else:
        predicted_demand = 0

    total = request_count

    pending = conn.execute(
        "SELECT COUNT(*) FROM water_requests WHERE status='Pending'"
    ).fetchone()[0]

    approved = conn.execute(
        "SELECT COUNT(*) FROM water_requests WHERE status='Approved'"
    ).fetchone()[0]

    delivered = conn.execute(
        "SELECT COUNT(*) FROM water_requests WHERE status='Delivered'"
    ).fetchone()[0]

    rejected = conn.execute(
        "SELECT COUNT(*) FROM water_requests WHERE status='Rejected'"
    ).fetchone()[0]

    emergency = conn.execute(
        "SELECT COUNT(*) FROM water_requests WHERE request_type='Emergency'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        requests=requests_data,
        total=total,
        pending=pending,
        approved=approved,
        delivered=delivered,
        rejected=rejected,
        emergency=emergency,
        predicted_demand=predicted_demand
    )


# UPDATE BOOKING STATUS
@app.route("/update_status/<int:request_id>", methods=["POST"])
def update_status(request_id):
    new_status = request.form["status"]

    allowed_statuses = [
        "Pending", "Approved", "Delivered", "Rejected"
    ]

    if new_status not in allowed_statuses:
        return "Invalid status", 400

    conn = get_db_connection()

    conn.execute(
        "UPDATE water_requests SET status = ? WHERE id = ?",
        (new_status, request_id)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


# TANKER SCHEDULING
# Scheduled date automatically comes from customer's required date
@app.route("/schedule_tanker/<int:request_id>", methods=["POST"])
def schedule_tanker(request_id):
    tanker_number = request.form["tanker_number"]
    scheduled_time = request.form["scheduled_time"]

    conn = get_db_connection()

    booking = conn.execute("""
        SELECT required_date FROM water_requests
        WHERE id = ?
    """, (request_id,)).fetchone()

    if booking is None:
        conn.close()
        return "Booking not found", 404

    scheduled_date = booking["required_date"]

    conn.execute("""
        UPDATE water_requests
        SET tanker_number = ?,
            scheduled_date = ?,
            scheduled_time = ?
        WHERE id = ?
    """, (
        tanker_number,
        scheduled_date,
        scheduled_time,
        request_id
    ))

    conn.commit()
    conn.close()

    return redirect("/admin")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
