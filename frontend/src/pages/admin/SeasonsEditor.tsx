import { useState, type FormEvent } from "react";

import { adminApi } from "../../api/admin";
import type { MediaDetail, Season } from "../../api/types";
import { ErrorMessage } from "../../components/ErrorMessage";
import { useCatalogMutation } from "../../queries/admin";
import { formatDuration } from "../../utils/media";

function EpisodeForm({ season }: { season: Season }) {
  const nextNumber = season.episodes.length + 1;
  const [title, setTitle] = useState("");
  const [duration, setDuration] = useState(45);
  const [url, setUrl] = useState("");
  const add = useCatalogMutation((data: Parameters<typeof adminApi.addEpisode>[1]) =>
    adminApi.addEpisode(season.id, data),
  );
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    add.mutate(
      { number: nextNumber, title, duration_min: duration, video_url: url },
      { onSuccess: () => setTitle("") },
    );
  };
  return (
    <form className="row" onSubmit={handleSubmit}>
      <label className="field">
        Назва серії {nextNumber}
        <input required value={title} onChange={(event) => setTitle(event.target.value)} />
      </label>
      <label className="field field--compact">
        Хвилин
        <input
          type="number"
          min={1}
          value={duration}
          onChange={(event) => setDuration(Number(event.target.value))}
        />
      </label>
      <label className="field">
        Відео
        <input type="url" required value={url} onChange={(event) => setUrl(event.target.value)} />
      </label>
      <button type="submit" className="btn btn--ghost" disabled={add.isPending}>
        Додати серію
      </button>
      {add.isError && <ErrorMessage error={add.error} />}
    </form>
  );
}

function SeasonCard({ season }: { season: Season }) {
  const removeSeason = useCatalogMutation(() => adminApi.deleteSeason(season.id));
  const removeEpisode = useCatalogMutation(adminApi.deleteEpisode);
  return (
    <div className="card stack">
      <div className="row">
        <h3>Сезон {season.number}</h3>
        <button
          type="button"
          className="link-button"
          onClick={() => removeSeason.mutate(undefined)}
        >
          Видалити сезон
        </button>
      </div>
      <ul className="list">
        {season.episodes.map((episode) => (
          <li key={episode.id} className="row">
            {episode.number}. {episode.title}
            <span className="muted">{formatDuration(episode.duration_min)}</span>
            <button
              type="button"
              className="link-button"
              onClick={() => removeEpisode.mutate(episode.id)}
            >
              Видалити
            </button>
          </li>
        ))}
      </ul>
      <EpisodeForm season={season} />
    </div>
  );
}

/** Seasons and episodes of a series: the editable Composite tree. */
export function SeasonsEditor({ media }: { media: MediaDetail }) {
  const addSeason = useCatalogMutation((number: number) =>
    adminApi.addSeason(media.id, { number, title: "" }),
  );
  const nextNumber = media.seasons.length + 1;
  return (
    <section className="stack">
      <div className="row">
        <h2>Сезони</h2>
        <button
          type="button"
          className="btn btn--ghost"
          onClick={() => addSeason.mutate(nextNumber)}
        >
          Додати сезон {nextNumber}
        </button>
      </div>
      {addSeason.isError && <ErrorMessage error={addSeason.error} />}
      {media.seasons.map((season) => (
        <SeasonCard key={season.id} season={season} />
      ))}
    </section>
  );
}
