# Apply 1 / 1.5 / 2.5 multipliers

- Changed seat class multipliers from 1/2/4 to 1/1.5/2.5 in `services/booking.py`, `schemas.py`, `seed.py`, `server.py` docstring, `seatClasses.ts`.
- Prices rounded to int (`round()` / `Math.round`).
- Updated tests, `AGENTS.md`, `.bob/rules-plan/AGENTS.md`, `seat-classes-plan.md`.
- Checks: 48 pytest pass; `npm run build` OK.
- Existing `booking.db` rows keep old `price_paid`; re-seed to refresh.
