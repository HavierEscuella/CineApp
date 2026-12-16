import { useState, type FormEvent } from "react";

import type { Genre, Me, ProfileInput, Quality } from "../../api/types";
import { useAuth } from "../../auth/useAuth";
import { ErrorMessage } from "../../components/ErrorMessage";
import { QueryState } from "../../components/QueryState";
import { PageHeader } from "../../components/widgets";
import { useGenres } from "../../queries/catalog";
import { useSaveProfile } from "../../queries/account";
import { QUALITY_OPTIONS, qualityLabel } from "../../utils/media";

function initialValues(user: Me): ProfileInput {
  const profile = user.profile;
  return {
    avatar_url: profile?.avatar_url ?? null,
    country: profile?.country ?? null,
    birth_date: profile?.birth_date ?? null,
    preferred_quality: profile?.preferred_quality ?? null,
    favorite_genre_ids: profile?.favorite_genres.map((genre) => genre.id) ?? [],
  };
}

function ProfileForm({ user, genres }: { user: Me; genres: Genre[] }) {
  const [values, setValues] = useState<ProfileInput>(() => initialValues(user));
  const save = useSaveProfile();
  const set = (patch: Partial<ProfileInput>) => setValues({ ...values, ...patch });
  const toggleGenre = (id: number) =>
    set({
      favorite_genre_ids: values.favorite_genre_ids.includes(id)
        ? values.favorite_genre_ids.filter((item) => item !== id)
        : [...values.favorite_genre_ids, id],
    });
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    save.mutate(values);
  };

  return (
    <form className="card form-grid" onSubmit={handleSubmit}>
      <label className="field">
        Країна
        <input
          value={values.country ?? ""}
          onChange={(event) => set({ country: event.target.value || null })}
        />
      </label>
      <label className="field">
        Дата народження
        <input
          type="date"
          value={values.birth_date ?? ""}
          onChange={(event) => set({ birth_date: event.target.value || null })}
        />
      </label>
      <label className="field">
        Фото (посилання)
        <input
          type="url"
          value={values.avatar_url ?? ""}
          onChange={(event) => set({ avatar_url: event.target.value || null })}
        />
      </label>
      <label className="field">
        Бажана якість
        <select
          value={values.preferred_quality ?? ""}
          onChange={(event) =>
            set({ preferred_quality: (event.target.value || null) as Quality | null })
          }
        >
          <option value="">Найвища доступна</option>
          {QUALITY_OPTIONS.map((quality) => (
            <option key={quality} value={quality}>
              {qualityLabel(quality)}
            </option>
          ))}
        </select>
      </label>
      <fieldset className="form-grid__full">
        <legend>Улюблені жанри (для рекомендацій і сповіщень про новинки)</legend>
        <div className="row">
          {genres.map((genre) => (
            <label key={genre.id} className="chip chip--check">
              <input
                type="checkbox"
                checked={values.favorite_genre_ids.includes(genre.id)}
                onChange={() => toggleGenre(genre.id)}
              />
              {genre.name}
            </label>
          ))}
        </div>
      </fieldset>
      <div className="form-grid__full row">
        <button type="submit" className="btn btn--primary" disabled={save.isPending}>
          Зберегти
        </button>
        {save.isSuccess && <span className="alert alert--success">Профіль збережено</span>}
      </div>
      {save.isError && <ErrorMessage error={save.error} />}
    </form>
  );
}

export function ProfilePage() {
  const { user } = useAuth();
  const genres = useGenres();
  if (!user) return null;
  return (
    <div className="stack">
      <PageHeader title="Профіль" />
      <p className="muted">
        {user.display_name} · {user.email}
      </p>
      <QueryState query={genres}>
        {(items) => <ProfileForm key={user.id} user={user} genres={items} />}
      </QueryState>
    </div>
  );
}
