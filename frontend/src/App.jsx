import { useCallback, useEffect, useState } from "react";
import { getPayments, getTransactions } from "./api/paymentApi";
import PaymentForm from "./components/PaymentForm";
import PaymentList from "./components/PaymentList";
import TransactionList from "./components/TransactionList";
import UserDashboard from "./components/UserDashboard";
import FraudInsights from "./components/FraudInsights";
import AIAssistant from "./components/AIAssistant";
import FraudInsights from "./components/FraudInsights";
import AIAssistant from "./components/AIAssistant";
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
      <FraudInsights />
      <AIAssistant />
      <FraudInsights />
      <AIAssistant />
    </> : <p className="hint">Log in or register to create payments and view your transaction history.</p>}
  </main>;
}
