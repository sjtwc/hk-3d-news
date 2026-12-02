import type { ReactNode } from "react";
import { getAdminToken } from "../lib/api/adminClient";

export function AdminRoute({ children }: { children: ReactNode }) {
  if (!getAdminToken()) {
    return null;
  }
  return <>{children}</>;
}
