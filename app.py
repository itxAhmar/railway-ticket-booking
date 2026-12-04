from flask import Flask, render_template, request, jsonify
from models import BookingSystem, TicketIDGenerator
from database import JSONDatabase
import os

app = Flask(__name__)

# Secret key from environment; dev fallback only for local use.
# Set a strong SECRET_KEY env var in production.
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

# Initialize OOP system with persistence
db = JSONDatabase()
booking_system = db.load_booking_system()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/book', methods=['POST'])
def book_ticket():
    data = request.json

    try:
        # Use OOP booking system
        ticket = booking_system.book_ticket(
            passenger_name=data['passenger_name'],
            age=int(data.get('age', 25)),
            from_station=data['from_station'],
            to_station=data['to_station'],
            travel_date=data['travel_date'],
            departure_time=data['departure_time'],
            seat_type=data['seat_type']
        )

        # IMPORTANT: Save to database immediately after booking
        db.save_booking_system(booking_system)

        # Return ticket details
        return jsonify({
            'success': True,
            'ticket': ticket.get_api_response()
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/bookings', methods=['GET'])
def get_all_bookings():
    tickets = booking_system.get_all_tickets()
    return jsonify([t.get_api_response() for t in tickets])


@app.route('/api/stats', methods=['GET'])
def get_stats():
    stats = booking_system.get_system_stats()
    return jsonify(stats)


@app.route('/api/cancel/<ticket_id>', methods=['DELETE'])
def cancel_ticket(ticket_id):
    success = booking_system.cancel_ticket(ticket_id)
    if success:
        db.save_booking_system(booking_system)
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Ticket not found'}), 404


if __name__ == '__main__':
    print("Railway Ticket Booking System Started")
    print(f"Data file: {db._filename}")
    print(f"Total tickets loaded: {len(booking_system.get_all_tickets())}")
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=5000)