import { useState, type FormEvent } from "react";
import { useMutation } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { useAuth } from "../../auth/useAuth";
import { errorText } from "../../utils/errors";

export function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  // GuestRoute redirects once the user is logged in.
  const mutation = useMutation({ mutationFn: login });

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    mutation.mutate({ email, password });
  };

  return (
    <div className="auth-page">
      <form className="card auth-card" onSubmit={handleSubmit}>
        <h1>Вхід у CineApp</h1>
        <label className="field">
          Email
          <input
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </label>
        <label className="field">
          Пароль
          <input
            type="password"
            required
            autoComplete="current-password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </label>
        {mutation.isError && (
          <p className="alert alert--error" role="alert">
            {errorText(mutation.error)}
          </p>
        )}
        <button type="submit" className="btn btn--primary" disabled={mutation.isPending}>
          {mutation.isPending ? "Входимо…" : "Увійти"}
        </button>
        <p className="muted">
          Немає облікового запису? <Link to="/register">Зареєструватися</Link>
        </p>
      </form>
    </div>
  );
}
