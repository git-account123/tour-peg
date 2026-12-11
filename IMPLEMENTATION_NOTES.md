# Implementation notes and handover

## What this source package contains

- `ui/`: Python Workpeg UI peg with Scaffold, overview, tours, bookings and staff schedule pages.
- `function/`: a separate SQLite-backed function prototype with PIN-based demo authentication. It is not currently called by the UI pages and does not share Workpeg Tables storage.
- `AGENTS.md`: project-specific Workpeg SDK/compiler rules. Follow it before changing the UI.
- `PROJECT_SPEC.md`: complete product requirements, data model, workflows, gaps and acceptance criteria.

## Important findings from the supplied project

1. The original home page linked to `/customers`, but that route was not registered in `ui/main.py`; it was starter-template navigation rather than a TourPeg module. The home page has been replaced with links to the actual Tours, Bookings and My schedule routes.
2. The UI currently stores operational records in Workpeg business tables (`tours`, `bookings`, `tour_notes`).
3. The separate SQLite function prototype stores different records in `function/tours.db`; it is not the backend used by those UI pages. Choose one canonical data path before production. This project specification treats Workpeg tables as canonical for the staff peg.
4. The current visitor booking form is an internal staff booking-entry form, not an anonymous public checkout. Public visitor access and online payment are not complete.
5. Current payment handling is a manually updated paid flag, not verified payment processing.
6. Current schedule assignment matching uses email addresses. Confirm that the values entered by the manager exactly match Workpeg account emails.
7. Current schedule data model does not yet include a full itinerary, duration, destination, vehicle details, check-in, notification or audit log.

## Development commands

Run from the `tour-peg/` project directory in an environment with the matching Workpeg SDK/CLI installed:

```bash
workpeg ui build ui/
workpeg doctor ui/ --offline
workpeg function test .
workpeg project serve . --fake-cloud
```

The Workpeg guide says `--fake-cloud` needs a signed-in development account, `mkcert`, and port 443. The project has not been built or tested against a live Workpeg account in this handover environment. Do not claim deployment or cloud verification based only on source inspection.

## Before production

- Decide and document the canonical backend. Do not run SQLite and Workpeg tables as if they were synchronized.
- Implement public visitor discovery/booking using a Workpeg-supported public interface or an approved separate public service.
- Implement server-side atomic capacity reservation and payment-provider webhook verification.
- Verify role-specific table permissions and row-level filtering in a real development business.
- Add migrations only with owner approval and backups.
- Add automated tests for capacity, permissions, payment idempotency and ticket issuance.
