import os, re, sys
from datetime import date, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ["BOOKINGS_FILE"] = os.path.join(os.path.dirname(__file__), "_tmp_bookings.json")
os.environ["ADMIN_TOKEN"] = "test-admin-token"
import app as app_module
from models import BookingSystem

FUTURE = (date.today() + timedelta(days=7)).isoformat()
PAYLOAD = {"passenger_name": "Test User", "age": 30, "from_station": "Lahore",
           "to_station": "Karachi", "travel_date": FUTURE,
           "departure_time": "06:00 AM", "seat_type": "Economy"}


def client_with_csrf():
    c = app_module.app.test_client()
    html = c.get("/").get_data(as_text=True)
    token = re.search(r'name="csrf-token" content="([^"]+)"', html).group(1)
    return c, {"X-CSRF-Token": token}


def setup_function():
    app_module.booking_system = BookingSystem()
    app_module._hits.clear()


def test_bookings_scoped_to_session_and_cancel_ownership():
    a, ha = client_with_csrf(); b, hb = client_with_csrf()
    r = a.post("/api/book", json=PAYLOAD, headers=ha); assert r.status_code == 201
    tid = r.get_json()["ticket"]["ticket_id"]
    assert len(a.get("/api/bookings").get_json()) == 1
    assert b.get("/api/bookings").get_json() == []          # not exposed to others
    assert b.delete(f"/api/cancel/{tid}", headers=hb).status_code == 404  # not owner
    assert len(a.get("/api/bookings").get_json()) == 1      # still there
    assert a.delete(f"/api/cancel/{tid}", headers=ha).status_code == 200
    assert a.get("/api/bookings").get_json() == []


def test_csrf_required_for_mutations():
    c, _ = client_with_csrf()
    assert c.post("/api/book", json=PAYLOAD).status_code == 403


def test_stats_admin_only():
    c, _ = client_with_csrf()
    assert c.get("/api/stats").status_code == 403
    assert c.get("/api/stats", headers={"X-Admin-Token": "wrong"}).status_code == 403
    assert c.get("/api/stats", headers={"X-Admin-Token": "test-admin-token"}).status_code == 200


def test_validation_and_duplicate():
    c, h = client_with_csrf()
    for bad in [{**PAYLOAD, "age": "old"}, {**PAYLOAD, "age": True},
                {**PAYLOAD, "from_station": "Karachi"},  # same as destination
                {**PAYLOAD, "travel_date": "2020-01-01"},
                {**PAYLOAD, "seat_type": "Luxury"}, {**PAYLOAD, "passenger_name": ""},
                {**PAYLOAD, "departure_time": "tea-time"}]:
        assert c.post("/api/book", json=bad, headers=h).status_code == 400, bad
    assert c.post("/api/book", json=PAYLOAD, headers=h).status_code == 201
    assert c.post("/api/book", json=PAYLOAD, headers=h).status_code == 400  # duplicate


def test_atomic_persistence_roundtrip(tmp_path):
    from database import JSONDatabase
    db = JSONDatabase(str(tmp_path / "b.json"))
    system = BookingSystem()
    system.book_ticket(owner_id="owner-1", **{**PAYLOAD, "departure_time": "06:00"})
    db.save_booking_system(system)
    loaded = db.load_booking_system()
    assert len(loaded.get_tickets_for_owner("owner-1")) == 1
    assert loaded.get_tickets_for_owner("someone-else") == []
    assert not list(tmp_path.glob("*.tmp"))  # no temp files left behind
