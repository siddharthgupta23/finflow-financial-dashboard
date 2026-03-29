# FinFlow

FinFlow is a personal finance dashboard with a Flask + MySQL backend and a React + Vite frontend. It tracks accounts, transactions, budgets, and dashboard summaries while keeping money values as integer cents in storage and decimal strings in JSON.

## Stack

- Backend: Python 3.11, Flask 3.x, SQLAlchemy 2.x, Flask-Migrate, PyMySQL
- Validation: Pydantic v2 on every request before DB access
- Database: MySQL 8.x with InnoDB and `utf8mb4`
- Tests: Pytest + pytest-flask using SQLite in-memory
- Frontend: React 18, TypeScript, Vite, Recharts
- AI: Anthropic Claude API with a deterministic fallback categorizer

## Core Rules

- Money is stored as integer cents in the database.
- API responses expose money as strings like `"12.34"`.
- Deletes are soft deletes via `is_active = False`.
- Budget duplicates by `category + year + month` return `DUPLICATE_BUDGET`.
- Checking and savings accounts reject overdrafts with `INSUFFICIENT_FUNDS`.
- Transfer transactions do not change balances.

## Backend Setup

Create `backend/.env` with:

```env
FLASK_ENV=development
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/finflow?charset=utf8mb4
SECRET_KEY=change-me-before-deploying
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

MySQL setup commands:

```bash
# 1. Create the database
mysql -u root -p -e "CREATE DATABASE finflow CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 2. Install dependencies
cd backend && pip install -r requirements.txt

# 3. Run migrations
flask db init
flask db migrate -m "initial schema"
flask db upgrade

# 4. Seed demo data
python seed.py

# 5. Start backend
python run.py

# 6. Start frontend
cd ../frontend && npm install && npm run dev
```

Notes:

- In this workspace, `python -m flask --app app:create_app ...` was used because `flask` was not on PATH.
- The backend expects a MySQL URL in the form `mysql+pymysql://user:password@localhost:3306/finflow?charset=utf8mb4`.
- Tests must use SQLite in-memory and should never target the real MySQL database.

## Backend Verification

Run these commands from [backend](/C:/Users/nehag/OneDrive/Documents/Playground/backend):

```bash
python -m py_compile app/config.py app/__init__.py app/models/__init__.py app/schemas/__init__.py
python -m py_compile app/api/accounts.py app/api/transactions.py app/api/budgets.py app/api/dashboard.py app/api/ai.py
python -m pytest tests/test_accounts.py tests/test_transactions.py tests/test_budgets.py tests/test_dashboard.py
python seed.py
```

## Frontend Setup

Run these commands from [frontend](/C:/Users/nehag/OneDrive/Documents/Playground/frontend):

```bash
npm install
npm run dev
```

The Vite dev server proxies `/api` to `http://localhost:5000`.

## Frontend Verification

```bash
npx tsc --noEmit
npm run build
```

Notes:

- The build currently passes.
- Vite emits a non-blocking chunk-size warning because Recharts increases bundle size.

## Project Layout

- [backend/app/config.py](/C:/Users/nehag/OneDrive/Documents/Playground/backend/app/config.py): environment config
- [backend/app/__init__.py](/C:/Users/nehag/OneDrive/Documents/Playground/backend/app/__init__.py): app factory, DB, migrations
- [backend/app/models/__init__.py](/C:/Users/nehag/OneDrive/Documents/Playground/backend/app/models/__init__.py): Account, Transaction, Budget
- [backend/app/schemas/__init__.py](/C:/Users/nehag/OneDrive/Documents/Playground/backend/app/schemas/__init__.py): Pydantic request/response schemas
- [backend/app/api](/C:/Users/nehag/OneDrive/Documents/Playground/backend/app/api): API blueprints and helpers
- [backend/tests](/C:/Users/nehag/OneDrive/Documents/Playground/backend/tests): backend tests
- [frontend/src/api](/C:/Users/nehag/OneDrive/Documents/Playground/frontend/src/api): typed API wrappers
- [frontend/src/hooks](/C:/Users/nehag/OneDrive/Documents/Playground/frontend/src/hooks): UI data hooks
- [frontend/src/components](/C:/Users/nehag/OneDrive/Documents/Playground/frontend/src/components): dashboard, transactions, budgets, accounts, shared UI
- [frontend/src/types/index.ts](/C:/Users/nehag/OneDrive/Documents/Playground/frontend/src/types/index.ts): shared frontend types

## API Overview

- `GET /health`
- `GET/POST /api/accounts`
- `GET/PATCH/DELETE /api/accounts/<id>`
- `GET/POST /api/transactions`
- `GET/DELETE /api/transactions/<id>`
- `GET/POST /api/budgets`
- `GET/PATCH/DELETE /api/budgets/<id>`
- `GET /api/dashboard/summary`
- `POST /api/ai/categorize`

## Testing Strategy

- Accounts: happy path, validation failure, soft delete, active transaction conflict
- Transactions: happy path, validation failure, insufficient funds, delete reversal
- Budgets: happy path, validation failure, duplicate budget, soft delete
- Dashboard: aggregate response, invalid month, empty state

## Current Gaps

- The frontend currently uses an in-app view switch instead of React Router.
- Budget and account edit flows are not surfaced in the current UI even though backend update endpoints exist.


## AI Usage

Transaction categorization is powered by the Anthropic Claude Sonnet API.

**How it works:**
- User types a transaction description (e.g. "Uber ride", "Netflix subscription")
- Frontend sends it to `POST /api/ai/categorize`
- Claude Sonnet returns a category, confidence score, and reasoning
- The backend validates the returned category is in the allowed list before accepting it
- User sees the suggestion and confirms before saving

**Graceful fallback:**
If `ANTHROPIC_API_KEY` is not configured, the endpoint returns a clear `503` error
and the rest of the app works perfectly without AI features.

**AI code reviewed:**
All AI-generated code was manually reviewed and verified against the domain rules
(cents-based storage, valid category enforcement, error handling).


"AI categorization is implemented and falls back gracefully when no API key is configured. The endpoint calls Claude Sonnet and validates that the returned category is in the allowed list before accepting it."