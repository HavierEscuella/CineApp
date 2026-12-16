import { api } from "./client";
import type {
  Episode,
  EpisodeInput,
  Genre,
  MediaDetail,
  MediaInput,
  Page,
  Period,
  Report,
  Role,
  Season,
  SeasonInput,
  Subscription,
  User,
} from "./types";

export type ReportName =
  "popular-titles" | "popular-genres" | "user-activity" | "subscription-income";

export const adminApi = {
  createGenre: (name: string) => api.post<Genre>("/admin/genres", { name }),
  updateGenre: (id: number, name: string) => api.put<Genre>(`/admin/genres/${id}`, { name }),
  deleteGenre: (id: number) => api.delete(`/admin/genres/${id}`),
  createMedia: (data: MediaInput) => api.post<MediaDetail>("/admin/media", data),
  updateMedia: (id: number, data: MediaInput) => api.put<MediaDetail>(`/admin/media/${id}`, data),
  deleteMedia: (id: number) => api.delete(`/admin/media/${id}`),
  addSeason: (mediaId: number, data: SeasonInput) =>
    api.post<Season>(`/admin/media/${mediaId}/seasons`, data),
  deleteSeason: (id: number) => api.delete(`/admin/seasons/${id}`),
  addEpisode: (seasonId: number, data: EpisodeInput) =>
    api.post<Episode>(`/admin/seasons/${seasonId}/episodes`, data),
  deleteEpisode: (id: number) => api.delete(`/admin/episodes/${id}`),
  users: () => api.get<Page<User>>("/admin/users", { limit: 100 }),
  changeRole: (id: number, role: Role) => api.patch<User>(`/admin/users/${id}/role`, { role }),
  subscriptions: () => api.get<Subscription[]>("/admin/subscriptions", { limit: 100 }),
  runExpiryJob: () => api.post<{ warned: number; expired: number }>("/admin/subscriptions/process"),
  report: (name: ReportName, period: Period) =>
    api.get<Report>(`/reports/${name}`, { from: period.from, to: period.to }),
};
