import json
import os
from typing import List, Dict
from models import BookingSystem, Ticket, Passenger


class JSONDatabase:
    """Database handler with OOP - Singleton Pattern"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._filename = 'bookings.json'
            self._initialized = True
            self._booking_system = None

    def save_booking_system(self, booking_system: BookingSystem):
        """Save entire booking system to JSON"""
        try:
            data = booking_system.to_dict()
            with open(self._filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"[OK] Data saved to {self._filename}")
            return True
        except Exception as e:
            print(f"[ERROR] Error saving data: {e}")
            return False

    def load_booking_system(self) -> BookingSystem:
        """Load booking system from JSON"""
        if os.path.exists(self._filename):
            try:
                with open(self._filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                booking_system = BookingSystem.from_dict(data)
                print(f"[OK] Loaded {len(booking_system.get_all_tickets())} tickets from {self._filename}")
                return booking_system
            except Exception as e:
                print(f"[ERROR] Error loading data: {e}")
                return BookingSystem()
        else:
            print(f"No existing data file found. Starting fresh.")
            return BookingSystem()

    def clear_database(self):
        """Clear all data"""
        if os.path.exists(self._filename):
            os.remove(self._filename)
            print(f"Database cleared: {self._filename}")