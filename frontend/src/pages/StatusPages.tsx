import { Link } from "react-router-dom";

function StatusPage({ code, text }: { code: string; text: string }) {
  return (
    <section className="status-page">
      <h1>{code}</h1>
      <p>{text}</p>
      <Link to="/" className="btn btn--primary">
        На головну
      </Link>
    </section>
  );
}

export function ForbiddenPage() {
  return <StatusPage code="403" text="Доступ заборонено: ця сторінка лише для адміністраторів." />;
}

export function NotFoundPage() {
  return <StatusPage code="404" text="Сторінку не знайдено." />;
}
