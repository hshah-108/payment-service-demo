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
