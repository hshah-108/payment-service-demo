from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text
from app.database import Base, engine
from app.api.auth_routes import router as auth_router
from app.api.payment_routes import router as payment_router
from app.api.transaction_routes import router as transaction_router
from app.api.assistant_routes import router as assistant_router
from app.api.assistant_routes import router as assistant_router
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
app.include_router(assistant_router)
app.include_router(assistant_router)

@app.get("/")
def health_check():
    return {"message": "Payment Service API is running", "docs": "/docs"}
