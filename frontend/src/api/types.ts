/** Response and request shapes of the CineApp API. */

export type Role = "USER" | "ADMIN";
export type MediaKind = "FILM" | "SERIES";
export type PlanType = "FREE" | "PREMIUM";
export type Quality = "480p" | "720p" | "1080p" | "2160p";
export type SortBy = "NEWEST" | "RATING" | "POPULAR" | "TITLE";
export type SubscriptionStatus = "ACTIVE" | "CANCELLED" | "EXPIRED";
export type PaymentStatus = "PAID" | "FAILED";

export interface Genre {
  id: number;
  name: string;
}

export interface User {
  id: number;
  email: string;
  display_name: string;
  role: Role;
  created_at: string;
}

export interface ProfileInput {
  avatar_url: string | null;
  country: string | null;
  birth_date: string | null;
  preferred_quality: Quality | null;
  favorite_genre_ids: number[];
}

export interface Profile {
  avatar_url: string | null;
  country: string | null;
  birth_date: string | null;
  preferred_quality: Quality | null;
  favorite_genres: Genre[];
}

export interface Me extends User {
  profile: Profile | null;
}

export interface Page<T> {
  items: T[];
  total: number;
}

export interface Period {
  from?: string;
  to?: string;
}

export interface MediaCard {
  id: number;
  kind: MediaKind;
  title: string;
  year: number;
  country: string;
  poster_url: string;
  rating: number;
  is_premium: boolean;
  genres: Genre[];
}

export interface Episode {
  id: number;
  number: number;
  title: string;
  duration_min: number;
}

export interface Season {
  id: number;
  number: number;
  title: string;
  episodes: Episode[];
}

export interface ViewerState {
  is_favorite: boolean;
  my_rating: number | null;
  resume_episode_id: number | null;
  resume_position_sec: number;
}

export interface MediaDetail extends MediaCard {
  description: string;
  max_quality: Quality;
  total_duration_min: number;
  playable_count: number;
  view_count: number;
  user_rating: number | null;
  votes: number;
  seasons: Season[];
  viewer: ViewerState | null;
}

export interface CatalogFilters {
  genres: Genre[];
  countries: string[];
  min_year: number | null;
  max_year: number | null;
}

export interface AdBreak {
  at_sec: number;
  length_sec: number;
}

export interface Playback {
  view_id: number;
  media_id: number;
  episode_id: number | null;
  title: string;
  subtitle: string | null;
  url: string;
  quality: Quality;
  available_qualities: Quality[];
  ad_breaks: AdBreak[];
  duration_sec: number;
  resume_position_sec: number;
  next_episode_id: number | null;
}

export interface Progress {
  completed: boolean;
  next_episode_id: number | null;
}

export interface HistoryItem {
  media: MediaCard;
  episode_id: number | null;
  episode_title: string | null;
  position_sec: number;
  duration_sec: number;
  completed: boolean;
  updated_at: string;
}

export interface Rating {
  my_rating: number | null;
  user_rating: number | null;
  votes: number;
}

export interface Recommendation {
  media: MediaCard;
  score: number;
  strategy: string;
}

export interface Plan {
  type: PlanType;
  title: string;
  price_uah: number;
  period_days: number;
  allows_premium_content: boolean;
  max_quality: Quality;
  has_ads: boolean;
}

export interface Subscription {
  id: number;
  plan: PlanType;
  status: SubscriptionStatus;
  started_at: string;
  expires_at: string;
}

export interface MySubscription {
  plan: Plan;
  subscription: Subscription | null;
}

export interface Payment {
  id: number;
  plan: PlanType;
  amount_uah: number;
  status: PaymentStatus;
  reference: string;
  paid_at: string;
}

export interface Notification {
  id: number;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface NotificationPage extends Page<Notification> {
  unread: number;
}

export type { Cell, Report, MediaInput, SeasonInput, EpisodeInput } from "./adminTypes";
