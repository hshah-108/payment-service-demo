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
