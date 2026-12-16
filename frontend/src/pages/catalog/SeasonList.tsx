import { Link } from "react-router-dom";

import type { MediaDetail } from "../../api/types";
import { formatDuration, pluralEpisodes } from "../../utils/media";

/** The Composite tree of a series: seasons contain episodes. */
export function SeasonList({ media }: { media: MediaDetail }) {
  return (
    <section className="stack" aria-label="Сезони та серії">
      <h2>Сезони та серії</h2>
      {media.seasons.map((season) => (
        <div key={season.id} className="card">
          <h3>
            Сезон {season.number}
            <span className="muted"> · {pluralEpisodes(season.episodes.length)}</span>
          </h3>
          <ul className="list">
            {season.episodes.map((episode) => (
              <li key={episode.id} className="row">
                <Link to={`/watch/${media.id}?episode=${episode.id}`}>
                  {episode.number}. {episode.title}
                </Link>
                <span className="muted">{formatDuration(episode.duration_min)}</span>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </section>
  );
}
