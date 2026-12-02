import type { ReactNode } from "react";

export function Badge({
  children,
  tone = "default",
}: {
  children: ReactNode;
  tone?: "default" | "warning" | "danger";
}) {
  const className = tone === "default" ? "badge" : `badge badge--${tone}`;
  return <span className={className}>{children}</span>;
}
