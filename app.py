"""Railway Ticket Booking — educational prototype.

Security model (Phase 1 audit fix): there are no user accounts yet, so
bookings are scoped to the browser session that created them. A random
owner id is stored in the signed session cookie and on each ticket;
listing and cancellation only ever touch the caller's own tickets.
Global statistics require an ADMIN_TOKEN. Do not use for real sales
until real authenticated accounts exist.
"""
import hmac
import os
import secrets
import time
import uuid
from collections import defaultdict, deque
from datetime import date, datetime

from flask import Flask, jsonify, render_template, request, session

from database import JSONDatabase
from models import BookingSystem

app = Flask(__name__)
_secret = os.environ.get("SECRET_KEY")
if not _secret and os.environ.get("FLASK_ENV") == "production":
    raise RuntimeError("SECRET_KEY environment variable is required in production")
# Random per-process fallback: sessions reset on restart, never a known value.
app.secret_key = _secret or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

db = JSONDatabase()
booking_system = db.load_booking_system()

SEAT_TYPES = {"Economy", "Business", "First"}
STATIONS = {"Lahore", "Karachi", "Islamabad", "Multan", "Hyderabad"}
_hits = defaultdict(deque)  # simple per-IP rate limit for booking


def _owner_id():
    if "owner_id" not in session:
        session["owner_id"] = uuid.uuid4().hex
    return session["owner_id"]


def _csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def _csrf_ok():
    sent = request.headers.get("X-CSRF-Token", "")
    return bool(sent) and hmac.compare_digest(sent, session.get("csrf_token", ""))


def _rate_limited(limit=30, window=60):
    now = time.time()
    q = _hits[request.remote_addr or "unknown"]
    while q and q[0] < now - window:
        q.popleft()
    if len(q) >= limit:
        return True
    q.append(now)
    return False


def _validate(data):
    if not isinstance(data, dict):
        raise ValueError("JSON object body required")
    name = data.get("passenger_name")
    if not isinstance(name, str) or not (2 <= len(name.strip()) <= 80):
        raise ValueError("passenger_name must be 2-80 characters")
    age = data.get("age", 25)
    if isinstance(age, bool) or not isinstance(age, int) or not (1 <= age <= 120):
        raise ValueError("age must be an integer between 1 and 120")
    frm, to = data.get("from_station"), data.get("to_station")
    if frm not in STATIONS or to not in STATIONS:
        raise ValueError("from_station/to_station must be a supported station")
    if frm == to:
        raise ValueError("Source and destination cannot be the same")
    try:
        travel = datetime.strptime(str(data.get("travel_date", "")), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("travel_date must be YYYY-MM-DD")
    if travel < date.today():
        raise ValueError("travel_date cannot be in the past")
    for fmt in ("%H:%M", "%I:%M %p"):
        try:
            datetime.strptime(str(data.get("departure_time", "")), fmt)
            break
        except ValueError:
            continue
    else:
        raise ValueError("departure_time must be HH:MM or HH:MM AM/PM")
    if data.get("seat_type") not in SEAT_TYPES:
        raise ValueError("seat_type must be Economy, Business or First")
    return {
        "passenger_name": name.strip(), "age": age, "from_station": frm,
        "to_station": to, "travel_date": travel.isoformat(),
        "departure_time": data["departure_time"], "seat_type": data["seat_type"],
    }


@app.route('/')
def index():
    _owner_id()
    return render_template('index.html', csrf_token=_csrf_token())


@app.route('/api/book', methods=['POST'])
def book_ticket():
    if not _csrf_ok():
        return jsonify({'success': False, 'error': 'CSRF token missing or invalid'}), 403
    if _rate_limited():
        return jsonify({'success': False, 'error': 'Too many booking attempts'}), 429
    try:
        fields = _validate(request.get_json(silent=True))
        with db.lock:
            ticket = booking_system.book_ticket(owner_id=_owner_id(), **fields)
            db.save_booking_system(booking_system)
        return jsonify({'success': True, 'ticket': ticket.get_api_response()}), 201
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/bookings', methods=['GET'])
def get_my_bookings():
    """Only the caller's own (session-scoped) bookings — never everyone's."""
    tickets = booking_system.get_tickets_for_owner(session.get("owner_id"))
    return jsonify([t.get_api_response() for t in tickets])


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Global stats are admin-only via the ADMIN_TOKEN env var."""
    expected = os.environ.get("ADMIN_TOKEN", "")
    sent = request.headers.get("X-Admin-Token", "")
    if not expected or not hmac.compare_digest(sent, expected):
        return jsonify({'success': False, 'error': 'Admin authorization required'}), 403
    return jsonify(booking_system.get_system_stats())


@app.route('/api/cancel/<ticket_id>', methods=['DELETE'])
def cancel_ticket(ticket_id):
    if not _csrf_ok():
        return jsonify({'success': False, 'error': 'CSRF token missing or invalid'}), 403
    with db.lock:
        success = booking_system.cancel_ticket(ticket_id, owner_id=session.get("owner_id"))
        if success:
            db.save_booking_system(booking_system)
    if success:
        return jsonify({'success': True})
    # Same response whether missing or someone else's: no ownership oracle.
    return jsonify({'success': False, 'error': 'Ticket not found'}), 404


if __name__ == '__main__':
    print("Railway Ticket Booking System (educational prototype) Started")
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=5000)
