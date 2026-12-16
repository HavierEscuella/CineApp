import { Link, useNavigate, useParams } from "react-router-dom";

import type { MediaDetail } from "../../api/types";
import { Icon } from "../../components/Icon";
import { Poster } from "../../components/PosterCard";
import { QueryState } from "../../components/QueryState";
import { StarRating } from "../../components/StarRating";
import { ErrorMessage } from "../../components/ErrorMessage";
import { useMedia, useTitleActions } from "../../queries/catalog";
import { formatClock, formatDuration, KIND_LABELS, qualityLabel } from "../../utils/media";
import { SeasonList } from "./SeasonList";

function Actions({ media }: { media: MediaDetail }) {
  const navigate = useNavigate();
  const { favorite, rate } = useTitleActions(media.id);
  const viewer = media.viewer;
  const resuming = viewer !== null && viewer.resume_position_sec > 0;
  const watchUrl = `/watch/${media.id}${viewer?.resume_episode_id ? `?episode=${viewer.resume_episode_id}` : ""}`;

  return (
    <div className="stack">
      <div className="row">
        <button type="button" className="btn btn--primary" onClick={() => navigate(watchUrl)}>
          <Icon name="play" size={16} />
          {resuming ? `Продовжити з ${formatClock(viewer.resume_position_sec)}` : "Дивитися"}
        </button>
        <button
          type="button"
          className="btn btn--ghost"
          aria-pressed={viewer?.is_favorite ?? false}
          disabled={favorite.isPending}
          onClick={() => favorite.mutate(viewer?.is_favorite ?? false)}
        >
          <Icon name="heart" size={16} />
          {viewer?.is_favorite ? "У вибраному" : "У вибране"}
        </button>
      </div>
      <div>
        <span className="muted">Ваша оцінка</span>
        <StarRating
          value={viewer?.my_rating ?? null}
          disabled={rate.isPending}
          onChange={(score) => rate.mutate(score)}
        />
      </div>
      {(favorite.isError || rate.isError) && <ErrorMessage error={favorite.error ?? rate.error} />}
    </div>
  );
}

function Details({ media }: { media: MediaDetail }) {
  return (
    <div className="title-page">
      <div className="title-page__poster">
        <Poster title={media.title} url={media.poster_url} />
      </div>
      <div className="stack">
        <h1>{media.title}</h1>
        <p className="meta-line">
          {KIND_LABELS[media.kind]} · {media.year} · {media.country} ·{" "}
          {formatDuration(media.total_duration_min)} · до {qualityLabel(media.max_quality)}
        </p>
        <p className="row">
          <span className="badge">IMDb-подібний рейтинг: {media.rating.toFixed(1)}</span>
          {media.user_rating !== null && (
            <span className="badge badge--success">
              Глядачі: {media.user_rating} ({media.votes})
            </span>
          )}
          {media.is_premium && <span className="badge">Лише Преміум</span>}
        </p>
        <p className="row">
          {media.genres.map((genre) => (
            <Link key={genre.id} className="chip" to={`/catalog`} state={{ genre: genre.id }}>
              {genre.name}
            </Link>
          ))}
        </p>
        <p>{media.description}</p>
        <Actions media={media} />
      </div>
    </div>
  );
}

export function TitlePage() {
  const id = Number(useParams().id);
  const query = useMedia(id);
  return (
    <QueryState query={query}>
      {(media) => (
        <div className="stack">
          <Details media={media} />
          {media.kind === "SERIES" && <SeasonList media={media} />}
        </div>
      )}
    </QueryState>
  );
}
