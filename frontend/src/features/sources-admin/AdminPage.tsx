import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { api } from "../../lib/api/client";
import { getAdminToken, setAdminToken } from "../../lib/api/adminClient";
import type { IngestionRun, Source, SourceCreate } from "../../lib/api/types";
import { AdminRoute } from "../../app/AdminRoute";
import { Badge, Button, Field, Skeleton } from "../../components/ui";

const EMPTY_FORM: SourceCreate = {
  name: "",
  domains: [],
  acquisition: "open_news",
  feed_url: "",
  api_provider: "",
  topic: "general",
  refresh_interval_minutes: 15,
  active: true,
};

function statusBadge(source: Source) {
  if (!source.active) return <Badge tone="warning">Paused</Badge>;
  if (source.consecutive_failures > 0 || source.last_error) return <Badge tone="danger">Failing</Badge>;
  return <Badge>Healthy</Badge>;
}

function runLabel(run: IngestionRun) {
  return `${run.status} · ${run.articles_new}/${run.articles_found} new · ${run.mentions_resolved} resolved`;
}

export function AdminPage() {
  const { t } = useTranslation();
  const [token, setToken] = useState(getAdminToken());
  const [draftToken, setDraftToken] = useState("");
  const [form, setForm] = useState<SourceCreate>(EMPTY_FORM);
  const [domains, setDomains] = useState("");
  const [message, setMessage] = useState("");
  const queryClient = useQueryClient();

  const sources = useQuery({
    queryKey: ["sources", token],
    queryFn: () => api.getSources(token),
    enabled: Boolean(token),
  });
  const runs = useQuery({
    queryKey: ["runs", token],
    queryFn: () => api.getRuns(token),
    enabled: Boolean(token),
  });

  const refresh = () => {
    queryClient.invalidateQueries({ queryKey: ["sources", token] });
    queryClient.invalidateQueries({ queryKey: ["runs", token] });
  };

  const create = useMutation({
    mutationFn: () =>
      api.createSource(token, {
        ...form,
        domains: domains
          .split(",")
          .map((domain) => domain.trim())
          .filter(Boolean),
      }),
    onSuccess: () => {
      setForm(EMPTY_FORM);
      setDomains("");
      setMessage("Source created");
      refresh();
    },
    onError: (error: Error) => setMessage(error.message),
  });

  const runNow = useMutation({
    mutationFn: (id: string) => api.triggerRuns(token, [id]),
    onSuccess: refresh,
    onError: (error: Error) => setMessage(error.message),
  });

  const remove = useMutation({
    mutationFn: (id: string) => api.deleteSource(token, id),
    onSuccess: refresh,
  });

  if (!token) {
    return (
      <main className="admin-page">
        <h1>{t("admin")}</h1>
        <p className="muted">{t("adminToken")}</p>
        <div className="row">
          <input
            type="password"
            aria-label={t("adminToken")}
            value={draftToken}
            onChange={(event) => setDraftToken(event.target.value)}
          />
          <Button
            variant="primary"
            onClick={() => {
              setAdminToken(draftToken);
              setToken(draftToken);
            }}
          >
            {t("signIn")}
          </Button>
        </div>
      </main>
    );
  }

  return (
    <AdminRoute>
      <main className="admin-page">
        <div className="row" style={{ justifyContent: "space-between" }}>
          <h1>{t("sourcesAdmin")}</h1>
          <Button
            onClick={() => {
              setAdminToken("");
              setToken("");
            }}
          >
            {t("signOut")}
          </Button>
        </div>

        {sources.isLoading ? <Skeleton lines={5} /> : null}
        {sources.isError ? (
          <div className="state state--error" role="alert">
            <p>{t("error")}</p>
          </div>
        ) : null}
        {sources.data ? (
          <table className="data-table">
            <thead>
              <tr>
                <th scope="col">{t("name")}</th>
                <th scope="col">{t("sourceStatus")}</th>
                <th scope="col">{t("refreshMinutes")}</th>
                <th scope="col">{t("runNow")}</th>
                <th scope="col">{t("delete")}</th>
              </tr>
            </thead>
            <tbody>
              {sources.data.map((source) => (
                <tr key={source.id}>
                  <th scope="row">
                    {source.name}
                    <div className="muted">{source.domains.join(", ")}</div>
                  </th>
                  <td>
                    {statusBadge(source)}
                    {source.last_error ? <div className="muted">{source.last_error}</div> : null}
                  </td>
                  <td>{source.refresh_interval_minutes}</td>
                  <td>
                    <Button onClick={() => runNow.mutate(source.id)} disabled={runNow.isPending}>
                      {t("runNow")}
                    </Button>
                  </td>
                  <td>
                    <Button
                      variant="danger"
                      onClick={() => {
                        if (window.confirm(`Delete ${source.name}?`)) remove.mutate(source.id);
                      }}
                    >
                      {t("delete")}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : null}

        <h2 style={{ marginTop: "var(--space-5)" }}>{t("addSource")}</h2>
        <form
          className="form-grid"
          onSubmit={(event) => {
            event.preventDefault();
            create.mutate();
          }}
        >
          <Field label={t("name")} htmlFor="source-name">
            <input
              id="source-name"
              required
              value={form.name}
              onChange={(event) => setForm({ ...form, name: event.target.value })}
            />
          </Field>
          <Field label={t("domains")} htmlFor="source-domains">
            <input
              id="source-domains"
              required
              placeholder="news.example.hk, www.news.example.hk"
              value={domains}
              onChange={(event) => setDomains(event.target.value)}
            />
          </Field>
          <Field label={t("acquisition")} htmlFor="source-acquisition">
            <select
              id="source-acquisition"
              value={form.acquisition}
              onChange={(event) =>
                setForm({ ...form, acquisition: event.target.value as SourceCreate["acquisition"] })
              }
            >
              <option value="open_news">Open News API</option>
              <option value="rss">RSS</option>
              <option value="api">API</option>
              <option value="web">Web fallback</option>
            </select>
          </Field>
          <Field label={t("feedUrl")} htmlFor="source-feed">
            <input
              id="source-feed"
              value={form.feed_url ?? ""}
              onChange={(event) => setForm({ ...form, feed_url: event.target.value })}
            />
          </Field>
          <Field label={t("topic")} htmlFor="source-topic">
            <input
              id="source-topic"
              value={form.topic}
              onChange={(event) => setForm({ ...form, topic: event.target.value })}
            />
          </Field>
          <Field label={t("refreshMinutes")} htmlFor="source-refresh">
            <input
              id="source-refresh"
              type="number"
              min={5}
              max={1440}
              value={form.refresh_interval_minutes}
              onChange={(event) =>
                setForm({ ...form, refresh_interval_minutes: Number(event.target.value) })
              }
            />
          </Field>
          <div className="row" style={{ alignItems: "end" }}>
            <Button variant="primary" type="submit" disabled={create.isPending}>
              {t("save")}
            </Button>
          </div>
        </form>
        {message ? <p className="muted">{message}</p> : null}

        <h2 style={{ marginTop: "var(--space-5)" }}>{t("sourceStatus")}</h2>
        {runs.data ? (
          <ul className="article-list">
            {runs.data.items.slice(0, 10).map((run) => (
              <li key={run.id} className="article-card">
                <p>{runLabel(run)}</p>
                {run.errors.map((error, index) => (
                  <p key={index} className="muted">
                    {String(error.message ?? JSON.stringify(error))}
                  </p>
                ))}
              </li>
            ))}
          </ul>
        ) : (
          <Skeleton lines={3} />
        )}
      </main>
    </AdminRoute>
  );
}
