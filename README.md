# Payment Service Demo — Authentication + Transactions

This update keeps the existing Payment Service concept and adds JWT authentication and a Transaction Service. The three service layers run inside one FastAPI application (a modular monolith), not independently deployed microservices.

## Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
export PAYMENT_JWT_SECRET="replace-with-a-long-random-secret"  # Windows PowerShell: $env:PAYMENT_JWT_SECRET="..."
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs.

## Frontend setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## API flow

1. `POST /auth/register` with `{ "name": "Harsh Shah", "email": "harsh@example.com", "password": "password123" }`.
2. `POST /auth/login` with email and password. Copy `access_token`.
3. In Swagger, click **Authorize** and enter the token (or `Bearer <token>` if prompted).
4. `POST /payments/` with `{ "sender": "Harsh", "receiver": "Alex", "amount": 100, "idempotency_key": "unique-key-001" }`.
5. `GET /payments/` and `GET /transactions/` return only records belonging to the logged-in user.

## Notes

- A payment and its transaction record are inserted in one SQLAlchemy database transaction.
- JWTs expire after 60 minutes by default. Configure `ACCESS_TOKEN_MINUTES` to change this.
- The default JWT secret is for local development only. Set `PAYMENT_JWT_SECRET` before running outside localhost.
- The `$5,000` rejection is a demonstration rule, not a real fraud detection system or payment gateway.
- Back up `payments.db` before first startup. `main.py` includes a small SQLite migration that adds `payments.user_id` to an older database. Old payments remain unassigned and are not visible through the authenticated payment history.
- This demo stores no card numbers or bank credentials and does not move real money.
