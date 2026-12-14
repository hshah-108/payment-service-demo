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
