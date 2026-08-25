import { describe, expect, it, vi } from "vitest";
import { submitLogin } from "./login-form";

describe("submitLogin", () => {
  it("reports success and redirects to the project list when login succeeds", async () => {
    const login = vi.fn().mockResolvedValue(undefined);
    const location = { href: "" };

    const result = await submitLogin("julian", "correct horse battery staple", login, location);

    expect(login).toHaveBeenCalledWith("julian", "correct horse battery staple");
    expect(result).toEqual({ ok: true });
    expect(location.href).toBe("/");
  });

  it("reports the error and does not redirect when login fails", async () => {
    const login = vi.fn().mockRejectedValue(new Error("Invalid username or password"));
    const location = { href: "" };

    const result = await submitLogin("julian", "wrong password", login, location);

    expect(result).toEqual({ ok: false, error: "Invalid username or password" });
    expect(location.href).toBe("");
  });
});
