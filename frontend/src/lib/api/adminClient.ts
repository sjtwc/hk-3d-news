const KEY = "hk3dnews.admin_token";

export function getAdminToken(): string {
  return sessionStorage.getItem(KEY) ?? "";
}

export function setAdminToken(token: string): void {
  if (token) sessionStorage.setItem(KEY, token);
  else sessionStorage.removeItem(KEY);
}
