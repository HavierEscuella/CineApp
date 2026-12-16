import type { MediaFilters } from "../../api/catalog";
import type { CatalogFilters, MediaKind, SortBy } from "../../api/types";
import { SORT_OPTIONS } from "../../utils/media";

interface Props {
  options: CatalogFilters;
  value: MediaFilters;
  onChange: (value: MediaFilters) => void;
}

const toNumber = (text: string): number | "" => (text === "" ? "" : Number(text));

/** The catalog filters: every change goes up and the parent resets the page. */
export function FiltersForm({ options, value, onChange }: Props) {
  const set = (patch: Partial<MediaFilters>) => onChange({ ...value, ...patch, offset: 0 });
  return (
    <form className="card filters" onSubmit={(event) => event.preventDefault()}>
      <label className="field filters__search">
        Пошук
        <input
          type="search"
          placeholder="Назва або опис"
          value={value.q ?? ""}
          onChange={(event) => set({ q: event.target.value })}
        />
      </label>
      <label className="field">
        Тип
        <select
          value={value.kind ?? ""}
          onChange={(event) => set({ kind: event.target.value as MediaKind | "" })}
        >
          <option value="">Усі</option>
          <option value="FILM">Фільми</option>
          <option value="SERIES">Серіали</option>
        </select>
      </label>
      <label className="field">
        Жанр
        <select
          value={value.genre_id ?? ""}
          onChange={(event) => set({ genre_id: toNumber(event.target.value) })}
        >
          <option value="">Усі</option>
          {options.genres.map((genre) => (
            <option key={genre.id} value={genre.id}>
              {genre.name}
            </option>
          ))}
        </select>
      </label>
      <label className="field">
        Країна
        <select
          value={value.country ?? ""}
          onChange={(event) => set({ country: event.target.value })}
        >
          <option value="">Усі</option>
          {options.countries.map((country) => (
            <option key={country}>{country}</option>
          ))}
        </select>
      </label>
      <label className="field field--compact">
        Рік від
        <input
          type="number"
          min={options.min_year ?? undefined}
          max={options.max_year ?? undefined}
          value={value.year_from ?? ""}
          onChange={(event) => set({ year_from: toNumber(event.target.value) })}
        />
      </label>
      <label className="field field--compact">
        Рік до
        <input
          type="number"
          min={options.min_year ?? undefined}
          max={options.max_year ?? undefined}
          value={value.year_to ?? ""}
          onChange={(event) => set({ year_to: toNumber(event.target.value) })}
        />
      </label>
      <label className="field field--compact">
        Рейтинг від
        <input
          type="number"
          min={0}
          max={10}
          step={0.5}
          value={value.min_rating ?? ""}
          onChange={(event) => set({ min_rating: toNumber(event.target.value) })}
        />
      </label>
      <label className="field">
        Доступ
        <select
          value={value.premium ?? ""}
          onChange={(event) => set({ premium: event.target.value as MediaFilters["premium"] })}
        >
          <option value="">Усе</option>
          <option value="false">Безкоштовне</option>
          <option value="true">Лише Преміум</option>
        </select>
      </label>
      <label className="field">
        Сортування
        <select
          value={value.sort}
          onChange={(event) => set({ sort: event.target.value as SortBy })}
        >
          {SORT_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </label>
    </form>
  );
}
