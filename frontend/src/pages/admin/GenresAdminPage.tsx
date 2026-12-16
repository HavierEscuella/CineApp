import { useState, type FormEvent } from "react";

import { adminApi } from "../../api/admin";
import type { Genre } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useCatalogMutation } from "../../queries/admin";
import { useGenres } from "../../queries/catalog";

function GenreRow({ genre }: { genre: Genre }) {
  const [name, setName] = useState(genre.name);
  const rename = useCatalogMutation((value: string) => adminApi.updateGenre(genre.id, value));
  const remove = useCatalogMutation(() => adminApi.deleteGenre(genre.id));
  return (
    <li className="row">
      <input
        aria-label={`Назва жанру ${genre.name}`}
        value={name}
        onChange={(event) => setName(event.target.value)}
      />
      <button
        type="button"
        className="btn btn--ghost"
        disabled={name.trim() === genre.name || name.trim() === "" || rename.isPending}
        onClick={() => rename.mutate(name)}
      >
        Зберегти
      </button>
      <button
        type="button"
        className="btn btn--danger"
        disabled={remove.isPending}
        onClick={() => remove.mutate(undefined)}
      >
        Видалити
      </button>
      {(rename.isError || remove.isError) && <ErrorMessage error={rename.error ?? remove.error} />}
    </li>
  );
}

export function GenresAdminPage() {
  const query = useGenres();
  const [name, setName] = useState("");
  const create = useCatalogMutation(adminApi.createGenre);
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    create.mutate(name.trim(), { onSuccess: () => setName("") });
  };
  return (
    <div className="stack">
      <PageHeader title="Жанри" />
      <form className="card row" onSubmit={handleSubmit}>
        <label className="field">
          Новий жанр
          <input required value={name} onChange={(event) => setName(event.target.value)} />
        </label>
        <button type="submit" className="btn btn--primary" disabled={create.isPending}>
          Додати
        </button>
        {create.isError && <ErrorMessage error={create.error} />}
      </form>
      <QueryState query={query} empty={(items) => items.length === 0}>
        {(items) => (
          <ul className="card list stack">
            {items.map((genre) => (
              <GenreRow key={genre.id} genre={genre} />
            ))}
          </ul>
        )}
      </QueryState>
    </div>
  );
}
