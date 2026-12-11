# TourPeg — Tourism Dispatcher MVP

A Python-first Workpeg peg for coordinating tours, bookings and field staff.

## Project structure

```text
AGENTS.md                  Workpeg-specific build and SDK rules
PROJECT_SPEC.md            Complete product requirements and target design
IMPLEMENTATION_NOTES.md    Source review, known gaps and handover
workpeg.json               Workpeg project manifest
ui/                        Python Workpeg UI
  main.py                   Router and business-scoped routes
  app_shell.py              Workpeg Scaffold navigation
  components.py              Shared loading/empty/error components
  pages/home.py              Tour operations overview
  pages/tours.py             Tour setup and guide/driver assignment
  pages/bookings.py          Staff booking entry and payment-status tracking
  pages/schedule.py          Assigned guide/driver schedule and notes
function/                    Separate SQLite function prototype (not wired to UI)
```

## Current staff peg features

- Workpeg sign-in and business switching are provided by the Workpeg Scaffold.
- Managers can create tours and assign a guide and driver.
- Staff can record bookings and view seat availability/payment status.
- Guides and drivers can view their assigned tours; guides can add notes.
- Driver schedule view is intended to show passenger headcount rather than guest contact details.

## Important scope boundary

This repository currently implements the **staff operations peg**, not the complete public visitor commerce experience. Visitor self-service browsing, public checkout, payment gateway/webhook verification, ticket QR issuance and check-in still need implementation. Read `PROJECT_SPEC.md` and `IMPLEMENTATION_NOTES.md` before treating the project as production-ready.

## Build and test

Run from this directory with the compatible Workpeg SDK/CLI installed:

```bash
workpeg ui build ui/
workpeg doctor ui/ --offline
workpeg function test .
workpeg ui serve ui/ --fake-cloud
```

`--fake-cloud` requires a Workpeg development business/account, `mkcert`, and port 443. Per `AGENTS.md`, the dev page signs in and uses the production API, so use test records and take care not to modify real business data. The UI build and live Workpeg cloud behavior have not been verified in this handover environment.

## Workpeg-specific rules

Read `AGENTS.md` before editing. The Workpeg UI compiler supports a restricted Python subset and expects SDK widgets; do not add custom HTML, JavaScript, CSS, SVG or hand-edited files under `ui/dist/`.
