import { useState } from "react";
import { Link } from "react-router-dom";

import type { MediaCard } from "../api/types";
import { KIND_LABELS } from "../utils/media";
import { Icon } from "./Icon";

/** A poster; falls back to a gradient with the first letters when the image is missing. */
export function Poster({ title, url }: { title: string; url: string }) {
  const [failed, setFailed] = useState(false);
  if (!url || failed) {
    return (
      <div className="poster poster--fallback" aria-label={title}>
        {title.slice(0, 2).toUpperCase()}
      </div>
    );
  }
  return (
    <img
      className="poster"
      src={url}
      alt={`Постер: ${title}`}
      loading="lazy"
      onError={() => setFailed(true)}
    />
  );
}

interface Props {
  media: MediaCard;
  caption?: string;
  progress?: number;
}

export function PosterCard({ media, caption, progress }: Props) {
  return (
    <Link to={`/media/${media.id}`} className="poster-card">
      <div className="poster-card__frame">
        <Poster title={media.title} url={media.poster_url} />
        {media.is_premium && (
          <span className="poster-card__badge" title="Лише для Преміум">
            <Icon name="crown" size={14} /> Преміум
          </span>
        )}
        <span className="poster-card__rating">
          <Icon name="star" size={12} /> {media.rating.toFixed(1)}
        </span>
        {progress !== undefined && (
          <div className="poster-card__progress" aria-hidden="true">
            <div style={{ width: `${Math.min(100, progress)}%` }} />
          </div>
        )}
      </div>
      <strong className="poster-card__title">{media.title}</strong>
      <span className="muted">{caption ?? `${KIND_LABELS[media.kind]} · ${media.year}`}</span>
    </Link>
  );
}
