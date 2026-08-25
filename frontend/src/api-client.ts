export type AuthStatus = { authenticated: boolean };

export async function login(username: string, password: string): Promise<void> {
  const response = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });

  if (!response.ok) {
    throw new Error("Invalid username or password");
  }
}

export async function logout(): Promise<void> {
  await fetch("/api/auth/logout", { method: "POST" });
}

export async function checkSession(): Promise<AuthStatus> {
  const response = await fetch("/api/auth/session");
  return (await response.json()) as AuthStatus;
}
