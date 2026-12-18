# Railway Ticket Booking System — Pakistan Railways

> **Educational prototype.** There are no user accounts yet: bookings are
> scoped to the browser session that created them, and global statistics
> require an admin token. Do not use this for real ticket sales or real
> passenger data until authenticated accounts are implemented.

A Flask web app for booking Pakistan Railways tickets, built with an
object-oriented design (classes for Passenger, Journey, Seat, Ticket and
BookingSystem) and a JSON file database.

## Features

- Book a ticket: passenger name, age, from/to station, travel date,
  departure time and seat type (Economy / Business / First)
- Distance-based fares (Lahore, Karachi, Islamabad, Multan, Hyderabad)
- Automatic seat allocation (Economy rows A–E, Business rows F–H,
  First rows I–J)
- Confirmed-ticket view with a printable ticket (Print button)
- Your session's bookings and totals (other visitors' bookings are never shown)
- Admin-only global statistics via `ADMIN_TOKEN`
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

Requires Python 3.10+ (3.12 recommended).

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### Apple / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

The app starts with an empty bookings list. Bookings are saved to
`bookings.json` in the project folder (runtime data — not tracked in git).

### Optional environment variables

| Variable      | Default                | Purpose                              |
| ------------- | ---------------------- | ------------------------------------ |
| `SECRET_KEY`  | random per process     | Flask secret key — **required** when `FLASK_ENV=production` |
| `ADMIN_TOKEN` | unset (stats disabled) | Token for `GET /api/stats` via `X-Admin-Token` header |
| `BOOKINGS_FILE` | `bookings.json`      | Path of the JSON data file (written atomically) |
| `FLASK_DEBUG` | off                    | Set to `1` to enable Flask debug mode|

## API Endpoints

| Method | Endpoint                  | Description                    |
| ------ | ------------------------- | ------------------------------ |
| GET    | `/`                       | Booking page                   |
| POST   | `/api/book`               | Book a ticket (JSON body)      |
| GET    | `/api/bookings`           | List **your session's** bookings only |
| GET    | `/api/stats`              | Global stats — admin token required |
| DELETE | `/api/cancel/<ticket_id>` | Cancel **your own** ticket (CSRF header required) |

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

## Security notes & tests

- Bookings belong to the creating browser session; listing/cancelling
  another session's ticket is impossible (same 404 as a missing ticket).
- `POST /api/book` and `DELETE /api/cancel/...` require the `X-CSRF-Token`
  header issued on the booking page, and booking is rate-limited.
- Server-side validation: supported stations, distinct source/destination,
  non-past date, valid departure time, seat class, age 1–120, and
  duplicate-booking rejection.
- JSON writes are atomic (temp file + fsync + rename) under a lock.
  For multi-process production use, migrate to SQLite/PostgreSQL.

```bash
pip install -r requirements.txt pytest
python -m pytest tests/ -q
```

A GitHub Actions workflow (`.github/workflows/ci.yml`, running the
same pytest command on push/PR) is prepared but could not be pushed
by the Muse GitHub App, which lacks the `workflows` permission;
add that file via the GitHub web UI or grant the permission to enable CI.
See `CHANGELOG.md` for version history.
