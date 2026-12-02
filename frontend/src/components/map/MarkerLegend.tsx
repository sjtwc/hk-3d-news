import { useTranslation } from "react-i18next";
import { TOPIC_COLORS, FALLBACK_TOPIC_COLOR } from "./markerStyle";

export function MarkerLegend({ topics }: { topics: string[] }) {
  const { t } = useTranslation();
  return (
    <div className="legend" aria-label={t("legend")}>
      <strong>{t("legend")}</strong>
      <div className="legend-row">
        <span aria-hidden="true">▮</span>
        <span>{t("markerHeight")}</span>
      </div>
      <div className="legend-row">
        <span aria-hidden="true">●</span>
        <span>{t("markerColor")}</span>
      </div>
      <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "grid", gap: 6 }}>
        {topics.map((topic) => (
          <li key={topic} className="legend-row">
            <span
              className="legend-swatch"
              style={{ background: TOPIC_COLORS[topic.toLowerCase()] ?? FALLBACK_TOPIC_COLOR }}
              aria-hidden="true"
            />
            <span>{topic}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
