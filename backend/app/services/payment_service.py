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
