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
