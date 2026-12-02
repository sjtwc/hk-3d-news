import type { MapFilters } from "../../lib/api/types";

export type Preset = MapFilters["preset"];

export const PRESETS: Array<{ id: Exclude<Preset, "custom">; hours: number | null }> = [
  { id: "24h", hours: 24 },
  { id: "7d", hours: 24 * 7 },
  { id: "30d", hours: 24 * 30 },
  { id: "all", hours: null },
];

export const DEFAULT_FILTERS: MapFilters = {
  sourceIds: [],
  topics: [],
  preset: "7d",
};

export function presetRange(
  preset: Exclude<Preset, "custom">,
  now: Date = new Date(),
): { from?: string; to?: string } {
  const entry = PRESETS.find((item) => item.id === preset);
  if (!entry || entry.hours === null) return {};
  const from = new Date(now.getTime() - entry.hours * 60 * 60 * 1000);
  return { from: from.toISOString(), to: now.toISOString() };
}

export function parseFilters(params: URLSearchParams, now: Date = new Date()): MapFilters {
  const from = params.get("from") ?? undefined;
  const to = params.get("to") ?? undefined;
  const district = params.get("district") ?? undefined;
  const q = params.get("q") ?? undefined;
  const sourceIds = params.getAll("sources");
  const topics = params.getAll("topics");
  let preset = (params.get("preset") as Preset | null) ?? "7d";
  if (from || to) {
    preset = preset === "custom" || !PRESETS.some((item) => item.id === preset) ? preset : "custom";
  }
  if (!from && !to && !params.get("preset")) {
    const range = presetRange("7d", now);
    return { ...DEFAULT_FILTERS, ...range, sourceIds, topics, district, q, preset: "7d" };
  }
  return { from, to, sourceIds, topics, district, q, preset };
}

export function serializeFilters(filters: MapFilters): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.preset !== "7d") params.set("preset", filters.preset);
  if (filters.from) params.set("from", filters.from);
  if (filters.to) params.set("to", filters.to);
  filters.sourceIds.forEach((id) => params.append("sources", id));
  filters.topics.forEach((topic) => params.append("topics", topic));
  if (filters.district) params.set("district", filters.district);
  if (filters.q) params.set("q", filters.q);
  return params;
}

export function applyPreset(
  filters: MapFilters,
  preset: Exclude<Preset, "custom">,
  now: Date = new Date(),
): MapFilters {
  return { ...filters, preset, ...presetRange(preset, now) };
}

export function toggleValue(values: string[], value: string): string[] {
  return values.includes(value) ? values.filter((item) => item !== value) : [...values, value];
}
