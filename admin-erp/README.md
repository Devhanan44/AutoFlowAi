# AutoFlow AI Admin ERP

Vue 3, Pinia, Vue Router, Leaflet, and Vite admin interface for AutoFlow AI.

## Run locally

```powershell
npm install
npm run dev
```

The development server binds to `http://localhost:5174`, matching the current
backend CORS allowlist. API and WebSocket base URLs are configured in `.env`;
copy `.env.example` to `.env` when setting up a fresh checkout.

## Current backend integration

Authentication, fleet CRUD, booking status updates, and corporate contract
creation map to existing backend routes. The dashboard alert feed, KYC review
queue/verification and blacklist controls, damage audits, geofence management
and telemetry WebSocket, toll/challan settlement, corporate contract listing,
workshop inventory, and payroll screens target API routes that are not present
in the current backend yet. Those failures are surfaced in the UI rather than
being represented as successfully saved data.

The live map uses OpenStreetMap tiles and needs network access to load them.
