# Payment Service Demo — Complete Source Code

Each section below is the complete contents of the corresponding file.

## `.gitignore`

```text

.venv/
venv/
__pycache__/
*.py[cod]
*.db
.env
node_modules/
dist/
.DS_Store


```

## `README.md`

```md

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


```

## `backend/.pytest_cache/.gitignore`

```text

# Created by pytest automatically.
*


```

## `backend/.pytest_cache/CACHEDIR.TAG`

```TAG

Signature: 8a477f597d28d172789f06886806bc55
# This file is a cache directory tag created by pytest.
# For information about cache directory tags, see:
#	https://bford.info/cachedir/spec.html


```

## `backend/.pytest_cache/README.md`

```md

# pytest cache directory #

This directory contains data from the pytest's cache plugin,
which provides the `--lf` and `--ff` options, as well as the `cache` fixture.

**Do not** commit this to version control.

See [the docs](https://docs.pytest.org/en/stable/how-to/cache.html) for more information.


```

## `backend/.pytest_cache/v/cache/nodeids`

```text

[
  "tests/test_payment_service.py::test_large_payment_is_rejected",
  "tests/test_payment_service.py::test_normal_payment_is_accepted",
  "tests/test_security.py::test_password_hash_verifies_correct_password"
]

```

## `backend/app/__init__.py`

```py



```

## `backend/app/api/__init__.py`

```py



```

## `backend/app/api/auth_routes.py`

```py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserRegister, UserLogin, UserResponse, TokenResponse
from app.services.user_service import UserService
from app.utils.security import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    return UserService(UserRepository(db)).register(payload.name, payload.email, payload.password)

@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    return UserService(UserRepository(db)).login(payload.email, payload.password)

@router.get("/me", response_model=UserResponse)
def me(current_user=Depends(get_current_user)):
    return current_user


```

## `backend/app/api/payment_routes.py`

```py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.payment_repository import PaymentRepository
from app.schemas.payment_schema import PaymentCreate, PaymentResponse
from app.services.payment_service import PaymentService
from app.utils.security import get_current_user

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/", response_model=PaymentResponse)
def create_payment(payment: PaymentCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return PaymentService(PaymentRepository(db)).process_payment(payment, current_user.id)

@router.get("/", response_model=list[PaymentResponse])
def list_payments(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return PaymentService(PaymentRepository(db)).get_payments(current_user.id)


```

## `backend/app/api/transaction_routes.py`

```py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction_schema import TransactionResponse
from app.services.transaction_service import TransactionService
from app.utils.security import get_current_user

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.get("/", response_model=list[TransactionResponse])
def list_transactions(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return TransactionService(TransactionRepository(db)).list_transactions(current_user.id)

@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    transaction = TransactionService(TransactionRepository(db)).get_transaction(transaction_id, current_user.id)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.get("/{transaction_id}/status")
def get_transaction_status(transaction_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    transaction = TransactionService(TransactionRepository(db)).get_transaction(transaction_id, current_user.id)
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"transaction_id": transaction.transaction_id, "status": transaction.status}


```

## `backend/app/database.py`

```py

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./payments.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


```

## `backend/app/main.py`

```py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text
from app.database import Base, engine
from app.api.auth_routes import router as auth_router
from app.api.payment_routes import router as payment_router
from app.api.transaction_routes import router as transaction_router
# Import all models before create_all so SQLAlchemy registers their tables.
from app.models import user, payment, transaction  # noqa: F401

Base.metadata.create_all(bind=engine)

# Small SQLite compatibility migration for an existing demo database created
# before user_id was added to payments. Back up payments.db before upgrading.
inspector = inspect(engine)
if "payments" in inspector.get_table_names():
    columns = {column["name"] for column in inspector.get_columns("payments")}
    if "user_id" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE payments ADD COLUMN user_id INTEGER"))

app = FastAPI(title="Payment Service Demo API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://payment-service-demo.vercel.app",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(payment_router)
app.include_router(transaction_router)

@app.get("/")
def health_check():
    return {"message": "Payment Service API is running", "docs": "/docs"}


```

## `backend/app/models/__init__.py`

```py

from app.models.user import User
from app.models.payment import Payment
from app.models.transaction import Transaction

__all__ = ["User", "Payment", "Transaction"]


```

## `backend/app/models/payment.py`

```py

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from app.database import Base

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    sender = Column(String, nullable=False)
    receiver = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, default="PENDING", nullable=False)
    idempotency_key = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


```

## `backend/app/models/transaction.py`

```py

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from app.database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(36), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    payment_id = Column(Integer, ForeignKey("payments.id"), unique=True, nullable=False)
    sender = Column(String, nullable=False)
    receiver = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


```

## `backend/app/models/user.py`

```py

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


```

## `backend/app/repositories/__init__.py`

```py



```

## `backend/app/repositories/payment_repository.py`

```py

from uuid import uuid4
from sqlalchemy.orm import Session
from app.models.payment import Payment
from app.models.transaction import Transaction
from app.schemas.payment_schema import PaymentCreate

class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_by_idempotency_key(self, key: str, user_id: int):
        return (self.db.query(Payment)
                .filter(Payment.idempotency_key == key, Payment.user_id == user_id).first())

    def create_with_transaction(self, payment_data: PaymentCreate, status: str, user_id: int):
        payment = Payment(
            user_id=user_id,
            sender=payment_data.sender,
            receiver=payment_data.receiver,
            amount=payment_data.amount,
            status=status,
            idempotency_key=payment_data.idempotency_key,
        )
        try:
            self.db.add(payment)
            self.db.flush()  # Obtain payment.id without committing yet.
            transaction = Transaction(
                transaction_id=str(uuid4()),
                user_id=user_id,
                payment_id=payment.id,
                sender=payment.sender,
                receiver=payment.receiver,
                amount=payment.amount,
                status=payment.status,
            )
            self.db.add(transaction)
            self.db.commit()  # Payment and transaction persist together.
            self.db.refresh(payment)
            return payment
        except Exception:
            self.db.rollback()
            raise

    def list_for_user(self, user_id: int):
        return (self.db.query(Payment).filter(Payment.user_id == user_id)
                .order_by(Payment.created_at.desc()).all())


```

## `backend/app/repositories/transaction_repository.py`

```py

from sqlalchemy.orm import Session
from app.models.transaction import Transaction

class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_for_user(self, user_id: int):
        return (self.db.query(Transaction)
                .filter(Transaction.user_id == user_id)
                .order_by(Transaction.created_at.desc()).all())

    def get_for_user(self, transaction_id: str, user_id: int):
        return (self.db.query(Transaction)
                .filter(Transaction.transaction_id == transaction_id,
                        Transaction.user_id == user_id).first())


```

## `backend/app/repositories/user_repository.py`

```py

from sqlalchemy.orm import Session
from app.models.user import User

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str):
        return self.db.query(User).filter(User.email == email.lower()).first()

    def get_by_id(self, user_id: int):
        return self.db.query(User).filter(User.id == user_id).first()

    def create(self, name: str, email: str, password_hash: str):
        user = User(name=name, email=email.lower(), password_hash=password_hash)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user


```

## `backend/app/schemas/__init__.py`

```py



```

## `backend/app/schemas/payment_schema.py`

```py

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class PaymentCreate(BaseModel):
    sender: str = Field(min_length=2, max_length=120)
    receiver: str = Field(min_length=2, max_length=120)
    amount: float = Field(gt=0, le=1000000)
    idempotency_key: str = Field(min_length=6, max_length=100)

class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sender: str
    receiver: str
    amount: float
    status: str
    idempotency_key: str
    created_at: datetime


```

## `backend/app/schemas/transaction_schema.py`

```py

from datetime import datetime
from pydantic import BaseModel, ConfigDict

class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    transaction_id: str
    payment_id: int
    sender: str
    receiver: str
    amount: float
    status: str
    created_at: datetime


```

## `backend/app/schemas/user_schema.py`

```py

from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


```

## `backend/app/services/__init__.py`

```py



```

## `backend/app/services/payment_service.py`

```py

from app.repositories.payment_repository import PaymentRepository
from app.schemas.payment_schema import PaymentCreate

class PaymentService:
    def __init__(self, repository: PaymentRepository):
        self.repository = repository

    def process_payment(self, payment_data: PaymentCreate, user_id: int):
        existing = self.repository.find_by_idempotency_key(payment_data.idempotency_key, user_id)
        if existing:
            return existing
        # Demo-only fraud rule; this is not a real payment processor or fraud model.
        status = "REJECTED" if payment_data.amount > 5000 else "SUCCESS"
        return self.repository.create_with_transaction(payment_data, status, user_id)

    def get_payments(self, user_id: int):
        return self.repository.list_for_user(user_id)


```

## `backend/app/services/transaction_service.py`

```py

from app.repositories.transaction_repository import TransactionRepository

class TransactionService:
    def __init__(self, repository: TransactionRepository):
        self.repository = repository

    def list_transactions(self, user_id: int):
        return self.repository.list_for_user(user_id)

    def get_transaction(self, transaction_id: str, user_id: int):
        return self.repository.get_for_user(transaction_id, user_id)


```

## `backend/app/services/user_service.py`

```py

from fastapi import HTTPException, status
from app.repositories.user_repository import UserRepository
from app.utils.security import hash_password, verify_password, create_access_token

class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def register(self, name: str, email: str, password: str):
        if self.repository.get_by_email(email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
        return self.repository.create(name, email, hash_password(password))

    def login(self, email: str, password: str):
        user = self.repository.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
        return {"access_token": create_access_token(user.id), "token_type": "bearer", "user": user}


```

## `backend/app/utils/__init__.py`

```py



```

## `backend/app/utils/security.py`

```py

import base64
import hashlib
import hmac
import json
import os
import time
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.user_repository import UserRepository

# Set PAYMENT_JWT_SECRET in your environment for every non-local deployment.
SECRET_KEY = os.getenv("PAYMENT_JWT_SECRET", "local-development-only-change-this-secret").encode()
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "60"))
bearer_scheme = HTTPBearer()

def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def _decode_segment(segment: str) -> bytes:
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return f"pbkdf2_sha256$310000${salt.hex()}${digest.hex()}"

def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, rounds, salt_hex, digest_hex = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(rounds))
        return hmac.compare_digest(candidate.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

def create_access_token(user_id: int) -> str:
    header = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    payload = _b64url(json.dumps({"sub": str(user_id), "exp": int(time.time()) + ACCESS_TOKEN_MINUTES * 60}, separators=(",", ":")).encode())
    signing_input = f"{header}.{payload}".encode()
    signature = _b64url(hmac.new(SECRET_KEY, signing_input, hashlib.sha256).digest())
    return f"{header}.{payload}.{signature}"

def _read_access_token(token: str) -> int:
    header, payload, signature = token.split(".")
    signing_input = f"{header}.{payload}".encode()
    expected = _b64url(hmac.new(SECRET_KEY, signing_input, hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        raise ValueError("Invalid signature")
    claims = json.loads(_decode_segment(payload))
    if int(claims["exp"]) <= int(time.time()):
        raise ValueError("Token expired")
    return int(claims["sub"])

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), db: Session = Depends(get_db)):
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = _read_access_token(credentials.credentials)
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        raise credentials_error
    user = UserRepository(db).get_by_id(user_id)
    if user is None:
        raise credentials_error
    return user


```

## `backend/requirements.txt`

```txt

fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy==2.0.35
pydantic==2.9.2
python-dotenv==1.0.1
email-validator==2.2.0


```

## `backend/tests/test_payment_service.py`

```py

from app.schemas.payment_schema import PaymentCreate
from app.services.payment_service import PaymentService

class FakeRepository:
    def __init__(self):
        self.saved = None
    def find_by_idempotency_key(self, key, user_id):
        return None
    def create_with_transaction(self, payment_data, status, user_id):
        self.saved = {"amount": payment_data.amount, "status": status, "user_id": user_id}
        return self.saved
    def list_for_user(self, user_id):
        return []

def test_large_payment_is_rejected():
    service = PaymentService(FakeRepository())
    payment = PaymentCreate(sender="Harsh", receiver="Alex", amount=6000, idempotency_key="abc123")
    result = service.process_payment(payment, user_id=1)
    assert result["status"] == "REJECTED"
    assert result["user_id"] == 1

def test_normal_payment_is_accepted():
    service = PaymentService(FakeRepository())
    payment = PaymentCreate(sender="Harsh", receiver="Alex", amount=100, idempotency_key="abc123")
    result = service.process_payment(payment, user_id=1)
    assert result["status"] == "SUCCESS"


```

## `backend/tests/test_security.py`

```py

from app.utils.security import hash_password, verify_password

def test_password_hash_verifies_correct_password():
    hashed = hash_password("correct-horse-battery")
    assert hashed != "correct-horse-battery"
    assert verify_password("correct-horse-battery", hashed)
    assert not verify_password("wrong-password", hashed)


```

## `frontend/.env.example`

```example

VITE_API_BASE_URL=http://localhost:8000


```

## `frontend/index.html`

```html

<div id="root"></div>
<script type="module" src="/src/main.jsx"></script>


```

## `frontend/package.json`

```json

{
  "scripts": {
    "dev": "vite --host 0.0.0.0",
    "build": "vite build"
  },
  "dependencies": {
    "@vitejs/plugin-react": "latest",
    "axios": "latest",
    "react": "latest",
    "react-dom": "latest"
  },
  "devDependencies": {
    "vite": "^8.0.16"
  }
}


```

## `frontend/src/App.jsx`

```jsx

import { useCallback, useEffect, useState } from "react";
import { getPayments, getTransactions } from "./api/paymentApi";
import PaymentForm from "./components/PaymentForm";
import PaymentList from "./components/PaymentList";
import TransactionList from "./components/TransactionList";
import UserDashboard from "./components/UserDashboard";
import "./style.css";

export default function App() {
  const [payments, setPayments] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [authenticated, setAuthenticated] = useState(false);
  const [error, setError] = useState("");

  const loadData = useCallback(async () => {
    try {
      const [paymentData, transactionData] = await Promise.all([getPayments(), getTransactions()]);
      setPayments(paymentData);
      setTransactions(transactionData);
      setError("");
    } catch (err) {
      setPayments([]);
      setTransactions([]);
      setError(err.message || "Please log in to view your payments.");
    }
  }, []);

  useEffect(() => { if (authenticated) loadData(); }, [authenticated, loadData]);

  return <main>
    <h1>Secure Payment Service Demo</h1>
    <p>React frontend → FastAPI → Authentication, Payment and Transaction services → SQLite</p>
    <UserDashboard onAuthChange={(user) => setAuthenticated(Boolean(user))} />
    {authenticated ? <>
      {error && <p className="error">{error}</p>}
      <PaymentForm onPaymentCreated={loadData} />
      <PaymentList payments={payments} />
      <TransactionList transactions={transactions} />
    </> : <p className="hint">Log in or register to create payments and view your transaction history.</p>}
  </main>;
}


```

## `frontend/src/api/paymentApi.js`

```js

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function getToken() {
  return localStorage.getItem("payment_demo_token");
}

export function setToken(token) {
  if (token) localStorage.setItem("payment_demo_token", token);
  else localStorage.removeItem("payment_demo_token");
}

async function request(path, options = {}, authenticated = true) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  const token = getToken();
  if (authenticated && token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}

export const registerUser = (payload) => request("/auth/register", { method: "POST", body: JSON.stringify(payload) }, false);
export const loginUser = (payload) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }, false);
export const getCurrentUser = () => request("/auth/me");
export const getPayments = () => request("/payments/");
export const createPayment = (payload) => request("/payments/", { method: "POST", body: JSON.stringify(payload) });
export const getTransactions = () => request("/transactions/");


```

## `frontend/src/components/PaymentForm.jsx`

```jsx

import { useState } from "react";
import { createPayment } from "../api/paymentApi";

export default function PaymentForm({ onPaymentCreated }) {
  const [form, setForm] = useState({ sender: "", receiver: "", amount: 100, idempotency_key: crypto.randomUUID() });
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const handleChange = (event) => setForm({ ...form, [event.target.name]: event.target.value });

  async function handleSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setMessage("");
    try {
      const result = await createPayment({ ...form, amount: Number(form.amount) });
      setMessage(`Payment ${result.status.toLowerCase()}. Payment ID: ${result.id}`);
      setForm((old) => ({ ...old, amount: 100, idempotency_key: crypto.randomUUID() }));
      await onPaymentCreated?.();
    } catch (error) {
      setMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  return <form onSubmit={handleSubmit} className="card">
    <h2>Create Payment</h2>
    <input name="sender" value={form.sender} onChange={handleChange} placeholder="Sender name" required minLength="2" />
    <input name="receiver" value={form.receiver} onChange={handleChange} placeholder="Receiver name" required minLength="2" />
    <input name="amount" type="number" min="0.01" step="0.01" value={form.amount} onChange={handleChange} required />
    <button type="submit" disabled={busy}>{busy ? "Processing..." : "Pay"}</button>
    <p className="hint">Demo rule: payments over $5,000 are rejected. This is not a real payment gateway.</p>
    {message && <p className="hint">{message}</p>}
  </form>;
}


```

## `frontend/src/components/PaymentList.jsx`

```jsx

export default function PaymentList({ payments }) {
  return <section className="card">
    <h2>Payment History</h2>
    {payments.length === 0 ? <p>No payments yet.</p> : payments.map((payment) => (
      <div className="payment" key={payment.id}>
        <strong>{payment.sender} → {payment.receiver}</strong>
        <span>${Number(payment.amount).toFixed(2)}</span>
        <span className={payment.status === "SUCCESS" ? "success" : "rejected"}>{payment.status}</span>
      </div>
    ))}
  </section>;
}


```

## `frontend/src/components/TransactionList.jsx`

```jsx

export default function TransactionList({ transactions }) {
  return <section className="card">
    <h2>Transaction History</h2>
    {transactions.length === 0 ? <p>No transactions yet.</p> : transactions.map((item) => (
      <div className="payment transaction" key={item.transaction_id}>
        <div><strong>{item.sender} → {item.receiver}</strong><small>{item.transaction_id}</small></div>
        <span>${Number(item.amount).toFixed(2)}</span>
        <span className={item.status === "SUCCESS" ? "success" : "rejected"}>{item.status}</span>
      </div>
    ))}
  </section>;
}


```

## `frontend/src/components/UserDashboard.jsx`

```jsx

import { useEffect, useState } from "react";
import { getCurrentUser, loginUser, registerUser, setToken } from "../api/paymentApi";

export default function UserDashboard({ onAuthChange }) {
  const [mode, setMode] = useState("login");
  const [user, setUser] = useState(null);
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    getCurrentUser()
      .then((current) => { setUser(current); onAuthChange?.(current); })
      .catch(() => { setToken(null); setUser(null); onAuthChange?.(null); });
  }, []);

  const update = (event) => setForm((old) => ({ ...old, [event.target.name]: event.target.value }));

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setMessage("");
    try {
      if (mode === "register") {
        await registerUser(form);
        setMode("login");
        setMessage("Registration successful. Please log in.");
      } else {
        const result = await loginUser({ email: form.email, password: form.password });
        setToken(result.access_token);
        setUser(result.user);
        onAuthChange?.(result.user);
        setMessage("Logged in successfully.");
      }
    } catch (error) {
      setMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  function logout() {
    setToken(null);
    setUser(null);
    onAuthChange?.(null);
    setMessage("You have logged out.");
  }

  if (user) {
    return <section className="card auth-card">
      <div className="row-between"><div><h2>Welcome, {user.name}</h2><p>{user.email}</p></div><button type="button" onClick={logout}>Log out</button></div>
      <p className="hint">Your payment and transaction endpoints are protected by JWT authentication.</p>
    </section>;
  }

  return <section className="card auth-card">
    <h2>{mode === "login" ? "Login" : "Create account"}</h2>
    <div className="tabs">
      <button type="button" className={mode === "login" ? "active" : ""} onClick={() => setMode("login")}>Login</button>
      <button type="button" className={mode === "register" ? "active" : ""} onClick={() => setMode("register")}>Register</button>
    </div>
    <form onSubmit={submit} className="stack">
      {mode === "register" && <input name="name" value={form.name} onChange={update} placeholder="Full name" minLength="2" required />}
      <input name="email" type="email" value={form.email} onChange={update} placeholder="Email" required />
      <input name="password" type="password" value={form.password} onChange={update} placeholder="Password (at least 8 characters)" minLength="8" required />
      <button type="submit" disabled={busy}>{busy ? "Please wait..." : mode === "login" ? "Login" : "Register"}</button>
    </form>
    {message && <p className="hint">{message}</p>}
  </section>;
}


```

## `frontend/src/style.css`

```css

:root { font-family: Inter, system-ui, Arial, sans-serif; color: #20242b; background: #f4f6f9; }
* { box-sizing: border-box; }
body { margin: 0; }
main { width: min(900px, calc(100% - 32px)); margin: 40px auto; }
h1 { margin-bottom: 6px; }
main > p { color: #687386; }
.card { background: white; border: 1px solid #e1e6ee; border-radius: 14px; padding: 22px; margin: 20px 0; box-shadow: 0 3px 14px #1d29390a; }
.card h2 { margin-top: 0; }
input { display: block; width: 100%; padding: 12px; border: 1px solid #cbd3df; border-radius: 8px; margin: 10px 0; font: inherit; }
button { background: #2059c7; color: white; border: 0; border-radius: 8px; padding: 11px 16px; cursor: pointer; font: inherit; }
button:disabled { opacity: .6; cursor: wait; }
.tabs { display: flex; gap: 8px; margin-bottom: 12px; }
.tabs button { background: #e9eef7; color: #27364d; }
.tabs button.active { background: #2059c7; color: white; }
.stack { display: grid; gap: 4px; }
.payment { display: grid; grid-template-columns: 1fr auto auto; align-items: center; gap: 16px; border-top: 1px solid #edf0f4; padding: 13px 0; }
.transaction small { display: block; color: #778195; margin-top: 4px; }
.success { color: #16834a; font-weight: 700; }
.rejected { color: #c33d3d; font-weight: 700; }
.hint { color: #687386; font-size: .9rem; }
.error { color: #b42318; }
.row-between { display: flex; justify-content: space-between; align-items: center; gap: 16px; }
@media (max-width: 600px) { .payment { grid-template-columns: 1fr auto; } .payment > span:last-child { grid-column: 1 / -1; } }


```
