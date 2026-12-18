# Changelog

## 1.1.0 — 2026-12-18 (GitHub audit Phase 1)
- Bookings scoped to the creating browser session; `/api/bookings` no
  longer exposes everyone's records.
- Cancellation verifies ownership; global `/api/stats` requires
  `ADMIN_TOKEN`.
- CSRF protection + rate limiting on mutations; strict server-side
  validation; duplicate-booking rejection; no duplicate seat fallback.
- Atomic JSON persistence (temp file + fsync + rename) under a lock.
- `SECRET_KEY` from environment (random per-process fallback, required
  in production); labelled an educational prototype in UI and README.
- Added pytest suite; CI workflow prepared (pending GitHub App
  `workflows` permission to push `.github/workflows/ci.yml`).

## 1.0.0
- Initial OOP Flask booking app (Passenger/Journey/Seat/Ticket).
