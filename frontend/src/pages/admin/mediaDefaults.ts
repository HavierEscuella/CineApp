import type { MediaDetail, MediaInput } from "../../api/types";

const CURRENT_YEAR = new Date().getFullYear();

export const EMPTY_MEDIA: MediaInput = {
  kind: "FILM",
  title: "",
  description: "",
  year: CURRENT_YEAR,
  country: "",
  poster_url: "",
  rating: 0,
  is_premium: false,
  max_quality: "1080p",
  duration_min: 90,
  video_url: "",
  genre_ids: [],
};

export function toInput(media: MediaDetail): MediaInput {
  return {
    kind: media.kind,
    title: media.title,
    description: media.description,
    year: media.year,
    country: media.country,
    poster_url: media.poster_url,
    rating: media.rating,
    is_premium: media.is_premium,
    max_quality: media.max_quality,
    duration_min: media.kind === "FILM" ? media.total_duration_min : null,
    video_url: media.kind === "FILM" ? "" : null,
    genre_ids: media.genres.map((genre) => genre.id),
  };
}
