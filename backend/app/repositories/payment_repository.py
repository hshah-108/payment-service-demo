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
