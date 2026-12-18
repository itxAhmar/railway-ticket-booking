from datetime import datetime
import uuid
from typing import List, Dict, Optional
import json


class Person:
    """Base Class - Parent Class for Inheritance"""

    def __init__(self, name: str, contact: str = ""):
        self._name = name
        self._contact = contact
        self._created_at = datetime.now()

    def get_name(self) -> str:
        return self._name

    def set_name(self, name: str):
        if name and len(name.strip()) > 0:
            self._name = name
        else:
            raise ValueError("Name cannot be empty")

    def get_contact(self) -> str:
        return self._contact

    def display_info(self) -> str:
        return f"Name: {self._name}"

    def __str__(self):
        return f"Person({self._name})"


class Passenger(Person):
    """Child Class - Inherits from Person"""

    def __init__(self, name: str, age: int = 0, contact: str = "", total_bookings: int = 0):
        super().__init__(name, contact)
        self._age = age
        self._total_bookings = total_bookings

    def get_age(self) -> int:
        return self._age

    def increment_bookings(self):
        self._total_bookings += 1

    def get_total_bookings(self) -> int:
        return self._total_bookings

    def display_info(self) -> str:
        return f"Passenger: {self._name} | Age: {self._age} | Bookings: {self._total_bookings}"

    def to_dict(self):
        return {
            'name': self._name,
            'age': self._age,
            'contact': self._contact,
            'total_bookings': self._total_bookings
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data['name'],
            data['age'],
            data.get('contact', ''),
            data.get('total_bookings', 0)
        )


class Journey:
    """Journey Class - Composition with Ticket"""

    def __init__(self, from_station: str, to_station: str, travel_date: str, departure_time: str):
        self._from_station = from_station
        self._to_station = to_station
        self._travel_date = travel_date
        self._departure_time = departure_time
        self._distance_km = self._calculate_distance()

    def _calculate_distance(self) -> int:
        distances = {
            ('Lahore', 'Karachi'): 1200,
            ('Karachi', 'Lahore'): 1200,
            ('Lahore', 'Islamabad'): 380,
            ('Islamabad', 'Lahore'): 380,
            ('Lahore', 'Multan'): 350,
            ('Multan', 'Lahore'): 350,
            ('Karachi', 'Hyderabad'): 160,
            ('Hyderabad', 'Karachi'): 160,
        }
        return distances.get((self._from_station, self._to_station), 500)

    def get_duration_hours(self) -> float:
        return round(self._distance_km / 80, 1)

    def get_fare(self, seat_type: str) -> float:
        base_fare = self._distance_km * 0.5
        if seat_type == "Business":
            return round(base_fare * 2, 0)
        if seat_type == "First":
            return round(base_fare * 3, 0)
        return round(base_fare, 0)

    def to_dict(self):
        return {
            'from': self._from_station,
            'to': self._to_station,
            'date': self._travel_date,
            'time': self._departure_time,
            'distance': self._distance_km,
            'duration': self.get_duration_hours()
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data['from'], data['to'], data['date'], data['time'])

    def display(self) -> str:
        return f"{self._from_station} → {self._to_station} | {self._travel_date} at {self._departure_time}"


class Seat:
    """Seat Class - Encapsulation"""

    def __init__(self, seat_number: str, seat_type: str, is_booked: bool = False):
        self._seat_number = seat_number
        self._seat_type = seat_type
        self._is_booked = is_booked

    def get_seat_number(self) -> str:
        return self._seat_number

    def get_seat_type(self) -> str:
        return self._seat_type

    def is_available(self) -> bool:
        return not self._is_booked

    def book(self):
        if self._is_booked:
            raise ValueError(f"Seat {self._seat_number} is already booked!")
        self._is_booked = True

    def cancel(self):
        self._is_booked = False

    def to_dict(self):
        return {
            'number': self._seat_number,
            'type': self._seat_type,
            'is_booked': self._is_booked
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data['number'], data['type'], data.get('is_booked', False))


class Ticket:
    """Ticket Class - Main Entity"""

    def __init__(self, ticket_id: str, passenger: Passenger, journey: Journey, seat: Seat,
                 price: float = None, booking_time: str = None, is_cancelled: bool = False,
                 owner_id: str = None):
        self._ticket_id = ticket_id
        self._passenger = passenger
        self._journey = journey
        self._seat = seat
        self._booking_time = datetime.fromisoformat(booking_time) if booking_time else datetime.now()
        self._price = price if price else journey.get_fare(seat.get_seat_type())
        self._is_cancelled = is_cancelled
        self._owner_id = owner_id

    @property
    def ticket_id(self):
        return self._ticket_id

    @property
    def passenger(self):
        return self._passenger

    @property
    def journey(self):
        return self._journey

    @property
    def seat(self):
        return self._seat

    @property
    def owner_id(self):
        return self._owner_id

    @property
    def is_cancelled(self):
        return self._is_cancelled

    @property
    def price(self):
        return self._price

    def cancel_ticket(self):
        self._is_cancelled = True
        self._seat.cancel()

    def to_dict(self):
        return {
            'ticket_id': self._ticket_id,
            'passenger': self._passenger.to_dict(),
            'journey': self._journey.to_dict(),
            'seat': self._seat.to_dict(),
            'price': self._price,
            'booking_time': self._booking_time.isoformat(),
            'is_cancelled': self._is_cancelled,
            'owner_id': self._owner_id
        }

    @classmethod
    def from_dict(cls, data):
        passenger = Passenger.from_dict(data['passenger'])
        journey = Journey.from_dict(data['journey'])
        seat = Seat.from_dict(data['seat'])
        return cls(
            data['ticket_id'],
            passenger,
            journey,
            seat,
            data['price'],
            data['booking_time'],
            data.get('is_cancelled', False),
            data.get('owner_id')
        )

    def display_ticket(self) -> str:
        return f"""
        ═══════════════════════════════════
           PAKISTAN RAILWAYS - CONFIRMED
        ═══════════════════════════════════
        Ticket ID: {self._ticket_id}
        Passenger: {self._passenger.get_name()}
        Journey: {self._journey.display()}
        Seat: {self._seat.get_seat_number()} ({self._seat.get_seat_type()})
        Fare: PKR {self._price}
        Booking Time: {self._booking_time.strftime('%Y-%m-%d %H:%M')}
        ═══════════════════════════════════
        """

    def get_api_response(self) -> dict:
        return {
            'ticket_id': self._ticket_id,
            'passenger_name': self._passenger.get_name(),
            'from_station': self._journey.to_dict()['from'],
            'to_station': self._journey.to_dict()['to'],
            'travel_date': self._journey.to_dict()['date'],
            'departure_time': self._journey.to_dict()['time'],
            'seat_number': self._seat.get_seat_number(),
            'seat_type': self._seat.get_seat_type(),
            'price': self._price,
            'booking_time': self._booking_time.strftime('%Y-%m-%d %H:%M:%S')
        }


class SeatGenerator:
    """Helper class to generate seat numbers"""

    @staticmethod
    def generate_seat_number(seat_type: str, booked_seats: List[str]) -> str:
        seat_rows = {
            'Economy': ['A', 'B', 'C', 'D', 'E'],
            'Business': ['F', 'G', 'H'],
            'First': ['I', 'J']
        }

        rows = seat_rows.get(seat_type, ['A', 'B', 'C'])

        for row in rows:
            for num in range(1, 11):
                seat = f"{row}{num:02d}"
                if seat not in booked_seats:
                    return seat
        raise ValueError("No seats available for this journey and class")


class TicketIDGenerator:
    """Static class for ticket ID generation"""
    _counter = 1

    @classmethod
    def generate_id(cls) -> str:
        ticket_id = f"RTS{cls._counter:03d}"
        cls._counter += 1
        return ticket_id

    @classmethod
    def set_counter(cls, count: int):
        cls._counter = count

    @classmethod
    def get_counter(cls) -> int:
        return cls._counter


class BookingSystem:
    """Main System Class - Manages all operations"""

    def __init__(self):
        self._tickets: Dict[str, Ticket] = {}
        self._passengers: Dict[str, Passenger] = {}

    def book_ticket(self, passenger_name: str, age: int, from_station: str,
                    to_station: str, travel_date: str, departure_time: str,
                    seat_type: str, owner_id: str = None) -> Ticket:
        for t in self._tickets.values():
            j = t.journey.to_dict()
            if (not t.is_cancelled and owner_id is not None
                    and t.owner_id == owner_id
                    and t.passenger.get_name().lower() == passenger_name.lower()
                    and j['from'] == from_station and j['to'] == to_station
                    and j['date'] == travel_date and j['time'] == departure_time):
                raise ValueError("Duplicate booking: this passenger already has a ticket for this journey")

        passenger = self._get_or_create_passenger(passenger_name, age)
        journey = Journey(from_station, to_station, travel_date, departure_time)
        booked_seats = self._get_booked_seats_for_journey(from_station, to_station, travel_date, departure_time)
        seat_number = SeatGenerator.generate_seat_number(seat_type, booked_seats)
        seat = Seat(seat_number, seat_type)
        seat.book()
        ticket_id = TicketIDGenerator.generate_id()
        ticket = Ticket(ticket_id, passenger, journey, seat, owner_id=owner_id)

        self._tickets[ticket_id] = ticket
        passenger.increment_bookings()

        return ticket

    def _get_or_create_passenger(self, name: str, age: int) -> Passenger:
        if name in self._passengers:
            return self._passengers[name]

        passenger = Passenger(name, age)
        self._passengers[name] = passenger
        return passenger

    def _get_booked_seats_for_journey(self, from_station: str, to_station: str,
                                      travel_date: str, departure_time: str) -> List[str]:
        booked_seats = []
        for ticket in self._tickets.values():
            if (ticket.journey.to_dict()['from'] == from_station and
                    ticket.journey.to_dict()['to'] == to_station and
                    ticket.journey.to_dict()['date'] == travel_date and
                    ticket.journey.to_dict()['time'] == departure_time and
                    not ticket._is_cancelled):
                booked_seats.append(ticket.seat.get_seat_number())
        return booked_seats

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        return self._tickets.get(ticket_id)

    def cancel_ticket(self, ticket_id: str, owner_id: str = None) -> bool:
        ticket = self._tickets.get(ticket_id)
        # Ownership is mandatory: legacy tickets without an owner and
        # tickets belonging to another session can never be cancelled here.
        if ticket and owner_id is not None and ticket.owner_id == owner_id \
                and not ticket.is_cancelled:
            ticket.cancel_ticket()
            return True
        return False

    def get_tickets_for_owner(self, owner_id: str) -> List[Ticket]:
        if owner_id is None:
            return []
        return [t for t in self._tickets.values()
                if t.owner_id == owner_id and not t.is_cancelled]

    def get_all_tickets(self) -> List[Ticket]:
        return list(self._tickets.values())

    def get_tickets_for_passenger(self, passenger_name: str) -> List[Ticket]:
        return [t for t in self._tickets.values()
                if t.passenger.get_name() == passenger_name]

    def get_system_stats(self) -> dict:
        total_tickets = len(self._tickets)
        total_passengers = len(self._passengers)
        total_revenue = sum(t.price for t in self._tickets.values() if not t._is_cancelled)

        return {
            'total_tickets': total_tickets,
            'total_passengers': total_passengers,
            'total_revenue': total_revenue
        }

    def to_dict(self):
        return {
            'tickets': [t.to_dict() for t in self._tickets.values()],
            'passengers': [p.to_dict() for p in self._passengers.values()],
            'next_ticket_id': TicketIDGenerator.get_counter()
        }

    @classmethod
    def from_dict(cls, data):
        system = cls()

        # Restore ticket ID counter
        TicketIDGenerator.set_counter(data.get('next_ticket_id', 1))

        # Restore tickets
        for ticket_data in data.get('tickets', []):
            ticket = Ticket.from_dict(ticket_data)
            system._tickets[ticket.ticket_id] = ticket

            # Restore passenger reference
            passenger_name = ticket.passenger.get_name()
            if passenger_name not in system._passengers:
                system._passengers[passenger_name] = ticket.passenger

        return system