import { api } from "./client";
import type {
  CatalogFilters,
  Genre,
  HistoryItem,
  MediaCard,
  MediaDetail,
  MediaKind,
  Page,
  Playback,
  Progress,
  Quality,
  Rating,
  Recommendation,
  SortBy,
} from "./types";

export interface MediaFilters {
  q?: string;
  kind?: MediaKind | "";
  genre_id?: number | "";
  year_from?: number | "";
  year_to?: number | "";
  country?: string;
  min_rating?: number | "";
  premium?: "" | "true" | "false";
  sort?: SortBy;
  limit?: number;
  offset?: number;
}

export const catalogApi = {
  genres: () => api.get<Genre[]>("/genres"),
  filters: () => api.get<CatalogFilters>("/catalog/filters"),
  search: (filters: MediaFilters) => api.get<Page<MediaCard>>("/media", { ...filters }),
  detail: (id: number) => api.get<MediaDetail>(`/media/${id}`),
  recommendations: (limit = 12) => api.get<Recommendation[]>("/recommendations", { limit }),
};

export interface StartRequest {
  media_id: number;
  episode_id?: number | null;
  quality?: Quality | null;
}

export interface ProgressReport {
  position_sec: number;
  watched_delta_sec: number;
}

export const viewerApi = {
  start: (request: StartRequest) => api.post<Playback>("/playback/start", request),
  progress: (viewId: number, report: ProgressReport) =>
    api.post<Progress>(`/playback/${viewId}/progress`, report),
  history: () => api.get<HistoryItem[]>("/me/history"),
  clearHistory: (mediaId: number) => api.delete(`/me/history/${mediaId}`),
  favorites: () => api.get<MediaCard[]>("/me/favorites"),
  addFavorite: (mediaId: number) => api.put<void>(`/me/favorites/${mediaId}`, {}),
  removeFavorite: (mediaId: number) => api.delete(`/me/favorites/${mediaId}`),
  rate: (mediaId: number, score: number) => api.put<Rating>(`/media/${mediaId}/rating`, { score }),
  removeRating: (mediaId: number) => api.delete<Rating>(`/media/${mediaId}/rating`),
};
