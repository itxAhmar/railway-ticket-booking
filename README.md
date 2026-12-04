# Railway Ticket Booking System — Pakistan Railways

A Flask web app for booking Pakistan Railways tickets, built with an
object-oriented design (classes for Passenger, Journey, Seat, Ticket and
BookingSystem) and a JSON file database. No login required — open the page
and book a ticket.

## Features

- Book a ticket: passenger name, age, from/to station, travel date,
  departure time and seat type (Economy / Business / First)
- Distance-based fares (Lahore, Karachi, Islamabad, Multan, Hyderabad)
- Automatic seat allocation (Economy rows A–E, Business rows F–H,
  First rows I–J)
- Confirmed-ticket view with a printable ticket (Print button)
- Live system statistics: total tickets, total passengers, total revenue
- Recent bookings list
- Cancel a ticket via `DELETE /api/cancel/<ticket_id>`
- Virtual Fitting Room hero: a central stage with the train/journey
  visual, floating glass ticket/class cards around it, category pills
  on top (All / Economy / Business / First) that filter and highlight
  the matching class live, and a gold bottom selection bar showing the
  chosen journey — clicking a card or pill selects that class and
  updates the bottom bar and the booking form instantly. A giant
  outlined "RAILWAY" word sits behind the hero stage.
- "Navy blue + gold" UI: one 5-colour palette is the brand —
  #050510, #0a0a2e, #1e40af, #f5a623, #e8ecff — near-black navy
  background with electric-blue depth and glow, gold as the primary
  accent (pills, selection bar, CTAs, outlined typography), and
  ticket-style cards with perforated notches.
  A 5-colour palette swatch strip is shown in the footer.
  Self-hosted Font Awesome icons (no CDN — works fully offline)

## Tech Stack

- Python 3.12
- Flask 3.0.0
- JSON file storage (`bookings.json`)
- HTML / CSS / JavaScript (vanilla, Fetch API)
- Font Awesome 6 (self-hosted under `static/vendor/fontawesome/`)

## How to Run

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

The app starts with an empty bookings list. Bookings are saved to
`bookings.json` in the project folder (runtime data — not tracked in git).

### Optional environment variables

| Variable      | Default                | Purpose                              |
| ------------- | ---------------------- | ------------------------------------ |
| `SECRET_KEY`  | `dev-only-change-me`   | Flask secret key (set a strong one)  |
| `FLASK_DEBUG` | off                    | Set to `1` to enable Flask debug mode|

## API Endpoints

| Method | Endpoint                  | Description                    |
| ------ | ------------------------- | ------------------------------ |
| GET    | `/`                       | Booking page                   |
| POST   | `/api/book`               | Book a ticket (JSON body)      |
| GET    | `/api/bookings`           | List all bookings              |
| GET    | `/api/stats`              | System stats (tickets, passengers, revenue) |
| DELETE | `/api/cancel/<ticket_id>` | Cancel a ticket                |

## Project Structure

```
app.py                  # Flask app + routes
models.py               # OOP classes: Person, Passenger, Journey, Seat, Ticket, BookingSystem
database.py             # JSON persistence (JSONDatabase)
bookings.json           # Runtime data file (created/updated automatically)
templates/index.html    # Booking page
static/style.css        # "Navy blue + gold" theme (5-colour palette) + Virtual Fitting Room
static/vendor/          # Self-hosted Font Awesome
```
