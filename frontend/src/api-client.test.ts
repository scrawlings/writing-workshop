import { afterEach, describe, expect, it, vi } from "vitest";
import { checkSession, login, logout } from "./api-client";

describe("login", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("posts credentials to the login endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetchMock);

    await login("julian", "correct horse battery staple");

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/auth/login",
      expect.objectContaining({
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: "julian", password: "correct horse battery staple" }),
      }),
    );
  });

  it("rejects when the server refuses the credentials", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 401 })));

    await expect(login("julian", "wrong password")).rejects.toThrow();
  });
});

describe("logout", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("posts to the logout endpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetchMock);

    await logout();

    expect(fetchMock).toHaveBeenCalledWith("/api/auth/logout", { method: "POST" });
  });
});

describe("checkSession", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns the parsed session status", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ authenticated: true }), { status: 200 })),
    );

    const status = await checkSession();

    expect(status).toEqual({ authenticated: true });
  });
});
