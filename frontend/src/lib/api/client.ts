import type {
  ArticlePage,
  District,
  IngestionRun,
  MapFilters,
  MarkerList,
  Meta,
  ReportCreate,
  Source,
  SourceCreate,
} from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init.headers ?? {}) },
  });
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const payload = (await response.json()) as { detail?: string; title?: string };
      detail = payload.detail ?? payload.title ?? detail;
    } catch {
      // Keep the status text when the body is not JSON.
    }
    throw new ApiError(response.status, detail);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

function filterParams(filters: MapFilters): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.from) params.set("from", filters.from);
  if (filters.to) params.set("to", filters.to);
  filters.sourceIds.forEach((id) => params.append("source_ids", id));
  filters.topics.forEach((topic) => params.append("topics", topic));
  if (filters.district) params.set("district_codes", filters.district);
  return params;
}

export const api = {
  getMeta: () => request<Meta>("/meta"),
  getDistricts: () => request<{ districts: District[]; total: number }>("/districts"),
  getMarkers: (filters: MapFilters) => {
    const params = filterParams(filters);
    return request<MarkerList>(`/markers?${params.toString()}`);
  },
  getDistrictArticles: (code: string, filters: MapFilters, limit = 50, offset = 0) => {
    const params = filterParams(filters);
    params.set("limit", String(limit));
    params.set("offset", String(offset));
    return request<ArticlePage>(`/districts/${code}/articles?${params.toString()}`);
  },
  submitReport: (payload: ReportCreate) =>
    request<{ id: string }>("/reports", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getSources: (token: string) =>
    request<Source[]>("/sources", { headers: { Authorization: `Bearer ${token}` } }),
  createSource: (token: string, payload: SourceCreate) =>
    request<Source>("/sources", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
  updateSource: (token: string, id: string, payload: Partial<SourceCreate>) =>
    request<Source>(`/sources/${id}`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
  deleteSource: (token: string, id: string) =>
    request<void>(`/sources/${id}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    }),
  getRuns: (token: string, sourceId?: string) => {
    const params = new URLSearchParams();
    if (sourceId) params.set("source_id", sourceId);
    return request<{ items: IngestionRun[]; pagination: { total: number } }>(
      `/ingestion/runs?${params.toString()}`,
      { headers: { Authorization: `Bearer ${token}` } },
    );
  },
  triggerRuns: (token: string, sourceIds: string[]) =>
    request<IngestionRun[]>("/ingestion/runs", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify({ source_ids: sourceIds }),
    }),
};
