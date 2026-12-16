import { useState, type FormEvent } from "react";

import type { Genre, MediaInput, MediaKind, Quality } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { KIND_LABELS, QUALITY_OPTIONS, qualityLabel } from "../../utils/media";

interface Props {
  initial: MediaInput;
  genres: Genre[];
  kindLocked?: boolean;
  submitLabel: string;
  error: unknown;
  pending: boolean;
  onSubmit: (value: MediaInput) => void;
}

/** One form for creating and editing: a series has no duration or video of its own. */
export function MediaForm({
  initial,
  genres,
  kindLocked,
  submitLabel,
  error,
  pending,
  onSubmit,
}: Props) {
  const [value, setValue] = useState<MediaInput>(initial);
  const set = (patch: Partial<MediaInput>) => setValue({ ...value, ...patch });
  const isFilm = value.kind === "FILM";
  const changeKind = (kind: MediaKind) =>
    set(
      kind === "FILM"
        ? { kind, duration_min: 90, video_url: "" }
        : { kind, duration_min: null, video_url: null },
    );
  const toggleGenre = (id: number) =>
    set({
      genre_ids: value.genre_ids.includes(id)
        ? value.genre_ids.filter((item) => item !== id)
        : [...value.genre_ids, id],
    });
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    onSubmit(value);
  };

  return (
    <form className="card form-grid" onSubmit={handleSubmit}>
      <label className="field">
        Тип
        <select
          value={value.kind}
          disabled={kindLocked}
          onChange={(event) => changeKind(event.target.value as MediaKind)}
        >
          {(Object.keys(KIND_LABELS) as MediaKind[]).map((kind) => (
            <option key={kind} value={kind}>
              {KIND_LABELS[kind]}
            </option>
          ))}
        </select>
      </label>
      <label className="field">
        Назва
        <input
          required
          value={value.title}
          onChange={(event) => set({ title: event.target.value })}
        />
      </label>
      <label className="field">
        Рік
        <input
          type="number"
          required
          value={value.year}
          onChange={(event) => set({ year: Number(event.target.value) })}
        />
      </label>
      <label className="field">
        Країна
        <input
          required
          value={value.country}
          onChange={(event) => set({ country: event.target.value })}
        />
      </label>
      <label className="field">
        Рейтинг (0–10)
        <input
          type="number"
          min={0}
          max={10}
          step={0.1}
          value={value.rating}
          onChange={(event) => set({ rating: Number(event.target.value) })}
        />
      </label>
      <label className="field">
        Макс. якість файлу
        <select
          value={value.max_quality}
          onChange={(event) => set({ max_quality: event.target.value as Quality })}
        >
          {QUALITY_OPTIONS.map((quality) => (
            <option key={quality} value={quality}>
              {qualityLabel(quality)}
            </option>
          ))}
        </select>
      </label>
      {isFilm && (
        <>
          <label className="field">
            Тривалість, хв
            <input
              type="number"
              min={1}
              required
              value={value.duration_min ?? ""}
              onChange={(event) => set({ duration_min: Number(event.target.value) })}
            />
          </label>
          <label className="field">
            Посилання на відео
            <input
              type="url"
              required
              value={value.video_url ?? ""}
              onChange={(event) => set({ video_url: event.target.value })}
            />
          </label>
        </>
      )}
      <label className="field form-grid__full">
        Постер (посилання)
        <input
          value={value.poster_url}
          onChange={(event) => set({ poster_url: event.target.value })}
        />
      </label>
      <label className="field form-grid__full">
        Опис
        <textarea
          rows={3}
          value={value.description}
          onChange={(event) => set({ description: event.target.value })}
        />
      </label>
      <label className="switch form-grid__full">
        <input
          type="checkbox"
          checked={value.is_premium}
          onChange={(event) => set({ is_premium: event.target.checked })}
        />
        Лише для Преміум
      </label>
      <fieldset className="form-grid__full">
        <legend>Жанри</legend>
        <div className="row">
          {genres.map((genre) => (
            <label key={genre.id} className="chip chip--check">
              <input
                type="checkbox"
                checked={value.genre_ids.includes(genre.id)}
                onChange={() => toggleGenre(genre.id)}
              />
              {genre.name}
            </label>
          ))}
        </div>
      </fieldset>
      {error !== null && error !== undefined && <ErrorMessage error={error} />}
      <div className="form-grid__full">
        <button type="submit" className="btn btn--primary" disabled={pending}>
          {submitLabel}
        </button>
      </div>
    </form>
  );
}
