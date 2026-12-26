# Ibnzafar | Portfolio Labs
Five full-stack portfolio applications, one shared Django REST API and account system. Cybersecurity comes first. All records are fictional demonstrations, not client work.

## Run locally (fastest option)
Requirements: Python 3.12+ and a terminal. A production-compiled React frontend is included; Node.js is not required to run this bundle.

From the extracted folder:

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd backend
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000 from the **same computer**. Create a demo account with a unique username and strong password. Registration automatically creates sample findings, security events and transactions. Orders and bookings start empty; create your own test records. Changes persist in backend/db.sqlite3 after you refresh or restart. Each user sees only their own records. Sign out/sign back in to verify.

## Project workflows
| Application | What to demonstrate |
| --- | --- |
| Sentinel Audit | Filter findings; review details, change remediation status, edit notes, export CSV. |
| Sentinel Monitor | Generate synthetic alerts; filter by status/severity; acknowledge, escalate, close; export CSV. |
| Forma Supply | Filter catalog, add products, adjust quantities, place a simulated order; view persisted orders and server-calculated totals. |
| Atlas Operations | Add income and expenses, mark paid/pending, view calculated KPIs, delete a transaction and export CSV. |
| Daywell | Choose consultation service and date, select slot, confirm a booking, cancel and reuse a released time; backend rejects overlaps. |

**Scope:** Audit and Monitor do not connect to live infrastructure or run scans, and the catalog does not charge money. Daywell appointments are demo-only and account-specific (not a shared commercial calendar). Daywell is a mobile-responsive web app, not a native iOS/Android application. No client information is required.

## Development
Django 5.2 / Django REST Framework; React 19 / Vite 7; SQLite (local) or PostgreSQL (optional). Authentication uses Django password hashing, same-origin session cookies and CSRF checks, with ownership filtering on private data.

Run Django as above. In a second terminal:
```bash
cd frontend
npm ci
npm run dev
```
Open the local Vite URL. The /api proxy forwards to Django. To rebuild the bundled frontend: npm run build.

## Automated tests
From backend with the venv active:
```bash
python manage.py test -v 2
python manage.py check
```
Tests cover account isolation, authentication, CSRF, findings and notes, alerts, order totals, transaction validations/export, booking overlap/cancellation.
The optional browser smoke-test source in tests/browser.cjs uses Playwright and a Chromium executable (set CHROMIUM_PATH if needed); install Playwright in your environment, start Django, then run node tests/browser.cjs from the root. It creates a test account in the local database.

## Optional PostgreSQL via Docker (private local use)
Docker Engine and Compose required. Copy .env.example to .env and replace both values with long randomly generated secrets. Then run docker compose up --build. Open http://127.0.0.1:8000. This binds to loopback only. Data persists in the named database volume. This configuration is for local demonstration, **not internet exposure**.

## Before client-facing deployment
No public deployment has been performed. A Django-capable server and PostgreSQL account are required. Do not deploy the debug Docker configuration publicly. Configure DJANGO_DEBUG=0, a strong unique DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, DJANGO_CSRF_ORIGINS with HTTPS origins, DB_HOST/DB_NAME/DB_USER/DB_PASSWORD, secure HTTPS reverse proxy (serve frontend/dist at / and /assets, proxy /api to Gunicorn); only set TRUST_HTTPS_PROXY=1 if the trusted proxy controls that header. Run migrations, check --deploy, add signup/login rate limits, monitoring, backups, email/password recovery if needed, and complete a security review. For private client previews add an access-control gate at the host. Never publish until the owner approves. Treat all examples as portfolio demos, not proof of real client engagements.

## LinkedIn featured description
Ibnzafar Portfolio Labs — five interactive, database-backed cybersecurity and software engineering demonstrations. Built with Django REST Framework and React, with secure session-based authentication and user-specific records. Includes incident triage, assessment management, e-commerce, operations, and appointment workflows. These are fictional demonstration projects.

Contact: ibnzafar0@gmail.com · +92 326 0519457.

## Free private Render preview (new)
This bundle is prepared for Render using `render.yaml`. First create a private Git repository and commit the extracted files (never commit a local database, .env, or credentials). Connect that private repository to your Render account and create a Blueprint using render.yaml. Review the plan and ensure both web and PostgreSQL resources are Free before approving. Render provisions a generated Django secret and preview password; view the preview password in your Render service environment settings and keep it private. The username is `ibnzafar`. The browser's HTTPS Basic authentication prompt guards the entire portfolio (including assets and APIs); each user then registers a distinct demo account within Django. Health check reveals only "ok". Never post the preview password publicly.

Five direct links use the deployed origin plus `/#audit`, `/#monitor`, `/#commerce`, `/#business`, and `/#booking`. These fragments are application paths, not existing live URLs. Free Render services may sleep after inactivity and the free PostgreSQL database expires after 30 days. Back up or migrate data before expiration. Do not use this preview for actual customer data or present simulated examples as client engagements. A real Render deployment has not yet been run or verified.
