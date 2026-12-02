export const TOPIC_COLORS: Record<string, string> = {
  politics: "#ff8fab",
  transport: "#58c7ff",
  housing: "#ffc857",
  weather: "#7bdff2",
  business: "#b8f2a8",
  general: "#c9b6ff",
};

export const FALLBACK_TOPIC_COLOR = "#8fb3c7";

export function markerColor(topic?: string | null): string {
  if (!topic) return FALLBACK_TOPIC_COLOR;
  return TOPIC_COLORS[topic.toLowerCase()] ?? FALLBACK_TOPIC_COLOR;
}

export function markerHeight(weight: number): number {
  const clamped = Math.min(1, Math.max(0, Number.isFinite(weight) ? weight : 0));
  return 700 + clamped * 2600;
}
