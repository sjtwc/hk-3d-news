import { useState } from "react";
import { useTranslation } from "react-i18next";
import type { Article, Marker } from "../../lib/api/types";
import { Button, Dialog, Field, Skeleton } from "../ui";

const REASONS = ["wrong_district", "not_a_place", "out_of_scope", "other"] as const;

export function DistrictDetailPanel({
  marker,
  articles,
  isLoading,
  onClose,
  onReport,
}: {
  marker: Marker;
  articles?: Article[];
  isLoading: boolean;
  onClose: () => void;
  onReport: (reason: (typeof REASONS)[number], note?: string) => Promise<void>;
}) {
  const { t, i18n } = useTranslation();
  const [reportOpen, setReportOpen] = useState(false);
  const [reason, setReason] = useState<(typeof REASONS)[number]>("wrong_district");
  const [note, setNote] = useState("");
  const [sent, setSent] = useState(false);
  const primaryName = i18n.language.startsWith("zh") ? marker.name_zh_hant : marker.name_en;

  const submit = async () => {
    await onReport(reason, note || undefined);
    setReportOpen(false);
    setSent(true);
  };

  return (
    <div className="detail-panel" aria-live="polite">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2>{primaryName}</h2>
        <Button onClick={onClose} aria-label={t("close")}>
          ×
        </Button>
      </div>
      <p className="detail-meta">
        {marker.name_en} · {marker.name_zh_hant} · {t("articleCount", { count: marker.article_count })}
      </p>
      <p className="muted">{t("inferred")}</p>
      <div className="row" style={{ marginBottom: "var(--space-3)" }}>
        <Button onClick={() => setReportOpen(true)}>{t("report")}</Button>
        {sent ? <span className="muted">{t("reportSent")}</span> : null}
      </div>
      {isLoading ? <Skeleton lines={4} /> : null}
      <ul className="article-list">
        {(articles ?? []).map((article) => (
          <li key={article.id} className="article-card">
            <h3>
              <a href={article.url} target="_blank" rel="noopener noreferrer">
                {article.title}
              </a>
            </h3>
            <p>
              {article.source.name} · {new Date(article.published_at).toLocaleString()} ·{" "}
              {article.language === "zh_hant" ? "中文" : "EN"}
            </p>
          </li>
        ))}
      </ul>
      {!isLoading && (articles ?? []).length === 0 ? <p className="muted">{t("empty")}</p> : null}

      <Dialog open={reportOpen} title={t("report")} onClose={() => setReportOpen(false)}>
        <Field label={t("reportReason")} htmlFor="report-reason">
          <select
            id="report-reason"
            value={reason}
            onChange={(event) => setReason(event.target.value as (typeof REASONS)[number])}
          >
            {REASONS.map((item) => (
              <option key={item} value={item}>
                {t(item)}
              </option>
            ))}
          </select>
        </Field>
        <Field label={t("other")} htmlFor="report-note">
          <input
            id="report-note"
            value={note}
            maxLength={1000}
            onChange={(event) => setNote(event.target.value)}
          />
        </Field>
        <div className="row">
          <Button variant="primary" onClick={submit}>
            {t("save")}
          </Button>
          <Button onClick={() => setReportOpen(false)}>{t("cancel")}</Button>
        </div>
      </Dialog>
    </div>
  );
}
