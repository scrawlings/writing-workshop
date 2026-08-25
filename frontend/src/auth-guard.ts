import { checkSession, type AuthStatus } from "./api-client";

export interface LocationLike {
  href: string;
}

export async function redirectIfUnauthenticated(
  location: LocationLike,
  fetchAuthStatus: () => Promise<AuthStatus> = checkSession,
): Promise<void> {
  const status = await fetchAuthStatus();
  if (!status.authenticated) {
    location.href = "/login.html";
  }
}
