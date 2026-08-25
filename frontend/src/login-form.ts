import { login as loginRequest } from "./api-client";
import type { LocationLike } from "./auth-guard";

export type LoginResult = { ok: true } | { ok: false; error: string };

export async function submitLogin(
  username: string,
  password: string,
  login: (username: string, password: string) => Promise<void> = loginRequest,
  location: LocationLike = window.location,
): Promise<LoginResult> {
  try {
    await login(username, password);
  } catch (error) {
    const message = error instanceof Error ? error.message : "Login failed";
    return { ok: false, error: message };
  }

  location.href = "/";
  return { ok: true };
}
