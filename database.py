import json
import os
import tempfile
import threading
from models import BookingSystem


class JSONDatabase:
    """JSON persistence with atomic replacement.

    Writes go to a temp file in the same directory, are flushed/fsynced,
    then os.replace()d over the target, so a crash mid-write cannot leave
    a truncated bookings file. A lock serialises writers in this process.
    For multi-process/production use, migrate to SQLite/PostgreSQL.
    """

    def __init__(self, filename=None):
        self._filename = filename or os.environ.get("BOOKINGS_FILE", "bookings.json")
        self._lock = threading.Lock()
        self._booking_system = None

    @property
    def lock(self):
        return self._lock

    def save_booking_system(self, booking_system: BookingSystem):
        data = booking_system.to_dict()
        directory = os.path.dirname(os.path.abspath(self._filename))
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self._filename)
        except Exception:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise
        return True

    def load_booking_system(self) -> BookingSystem:
        if os.path.exists(self._filename):
            with open(self._filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            return BookingSystem.from_dict(data)
        return BookingSystem()

    def clear_database(self):
        if os.path.exists(self._filename):
            os.remove(self._filename)
