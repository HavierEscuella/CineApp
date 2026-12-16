/** Report and admin form shapes of the CineApp API. */

import type { MediaKind, Quality } from "./types";

export type Cell = string | number | null;

export interface Report {
  title: string;
  period: { from: string; to: string };
  columns: { key: string; title: string }[];
  rows: Record<string, Cell>[];
  chart: {
    x_key: string;
    series: { key: string; title: string; kind: "line" | "bar" }[];
    points: Record<string, Cell>[];
  };
}

export interface MediaInput {
  kind: MediaKind;
  title: string;
  description: string;
  year: number;
  country: string;
  poster_url: string;
  rating: number;
  is_premium: boolean;
  max_quality: Quality;
  duration_min: number | null;
  video_url: string | null;
  genre_ids: number[];
}

export interface SeasonInput {
  number: number;
  title: string;
}

export interface EpisodeInput {
  number: number;
  title: string;
  duration_min: number;
  video_url: string;
}
