import { describe, expect, it, vi } from "vitest";
import { redirectIfUnauthenticated } from "./auth-guard";
import type { AuthStatus } from "./api-client";

function fakeLocation() {
  return { href: "" };
}

describe("redirectIfUnauthenticated", () => {
  it("redirects to the login page when the session is invalid", async () => {
    const checkSession = vi.fn<() => Promise<AuthStatus>>().mockResolvedValue({
      authenticated: false,
    });
    const location = fakeLocation();

    await redirectIfUnauthenticated(location, checkSession);

    expect(location.href).toBe("/login.html");
  });

  it("does not redirect when the session is valid", async () => {
    const checkSession = vi.fn<() => Promise<AuthStatus>>().mockResolvedValue({
      authenticated: true,
    });
    const location = fakeLocation();

    await redirectIfUnauthenticated(location, checkSession);

    expect(location.href).toBe("");
  });
});
