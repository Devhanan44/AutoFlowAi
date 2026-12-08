# AutoFlowAI backend

## Setup

From the `backend` directory, activate the virtual environment and install the dependencies:

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirement.txt
```

## Run

```powershell
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Check `http://127.0.0.1:8000/health` for the service health response and `http://127.0.0.1:8000/docs` for the interactive API documentation.

The database URL, JWT settings, and optional `GEMINI_API_KEY` are loaded from `backend/.env`. On startup, the backend creates missing core tables and adds the nullable KYC, contract URL, and odometer columns required by this increment to existing `users` and `bookings` tables. Other schema changes require a database migration.

To create the initial fleet administrator, optionally set `ADMIN_BOOTSTRAP_EMAIL` and `ADMIN_BOOTSTRAP_PASSWORD` in the ignored `backend/.env` file before starting the API. The account is created only when that email is not already registered; it is not overwritten on later starts. Keep the password out of source control and rotate development credentials before production use.

Core API routes are under `/api/v1`: `/auth`, `/vehicles`, `/bookings`, `/ai`, `/kyc`, and `/corporate`. Public registration only creates customer accounts; admin, staff, and corporate-client accounts must be provisioned separately.

The admin/staff-only `/api/v1/compliance` routes provide the Compliance & Safety Hub: `GET /overview`, alert list/create/detail/resolve, renewal list/create/detail/schedule, training course/record list, training assign/complete, and audit list/record. Compliance records are created automatically with the application schema. Fleet safety score starts at 100 and subtracts 5 per open critical alert, 2 per open warning, and 2 per overdue renewal; an initial snapshot is recorded on first sync, with further snapshots when the score changes. Historical trends therefore accumulate from actual compliance activity rather than seeded sample data.

KYC document images are stored under the private `backend/private/` directory and are not served by `/uploads`. Rental agreements are saved at `backend/uploads/pdfs/contract_{booking_code}.pdf`; the matching `/uploads/pdfs/...` route is authenticated and limited to the booking owner or an admin. Install Tesseract OCR locally and add its executable to `PATH` to enable KYC extraction; identity images are not sent to Gemini. If no Gemini API key is configured, trip planning uses its local rule-based estimator. Gemini receives only recognized city names and trip duration, not the raw query, customer budget, vehicle inventory, or identity documents.

Corporate billing assigns bookings to the month of their pickup date. Mileage overages use start/end odometer readings captured when corporate bookings enter `on_trip` and `completed` status.
