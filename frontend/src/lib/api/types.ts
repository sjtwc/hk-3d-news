export type Language = "en" | "zh_hant";

export interface LatLng {
  lat: number;
  lon: number;
}

export interface District {
  id: string;
  code: string;
  name_en: string;
  name_zh_hant: string;
  aliases: string[];
  centroid: LatLng;
  population?: number | null;
}

export interface Marker {
  district_id: string;
  district_code: string;
  name_en: string;
  name_zh_hant: string;
  centroid: LatLng;
  article_count: number;
  latest_published_at: string;
  dominant_topic?: string | null;
  height_weight: number;
}

export interface MarkerList {
  items: Marker[];
  total: number;
  last_updated: string;
  applied_filters: Record<string, unknown>;
}

export interface Article {
  id: string;
  title: string;
  url: string;
  source: { id: string; name: string };
  published_at: string;
  language: Language;
  topic: string;
}

export interface ArticlePage {
  items: Article[];
  pagination: { limit: number; offset: number; total: number };
}

export interface Source {
  id: string;
  name: string;
  domains: string[];
  acquisition: "open_news" | "rss" | "api" | "web";
  feed_url?: string | null;
  api_provider?: string | null;
  topic: string;
  refresh_interval_minutes: number;
  active: boolean;
  consecutive_failures: number;
  last_success_at?: string | null;
  last_error?: string | null;
}

export interface IngestionRun {
  id: string;
  source_id: string;
  status: "queued" | "running" | "succeeded" | "partial" | "failed";
  trigger: string;
  started_at?: string | null;
  finished_at?: string | null;
  articles_found: number;
  articles_new: number;
  duplicates_removed: number;
  mentions_found: number;
  mentions_resolved: number;
  errors: Array<Record<string, unknown>>;
  created_at: string;
}

export interface Meta {
  last_updated: string;
  sources: Array<{ id: string; name: string }>;
  topics: string[];
  marker_encoding: { height: string; color: string };
}

export interface MapFilters {
  from?: string;
  to?: string;
  sourceIds: string[];
  topics: string[];
  district?: string;
  q?: string;
  preset: "24h" | "7d" | "30d" | "all" | "custom";
}

export interface SourceCreate {
  name: string;
  domains: string[];
  acquisition: Source["acquisition"];
  feed_url?: string | null;
  api_provider?: string | null;
  topic: string;
  refresh_interval_minutes: number;
  active: boolean;
}

export interface ReportCreate {
  district_code: string;
  article_id?: string;
  reason: "wrong_district" | "not_a_place" | "out_of_scope" | "other";
  note?: string;
}
