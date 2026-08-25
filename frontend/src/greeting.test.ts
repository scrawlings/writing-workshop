import { describe, expect, it } from "vitest";
import { appTitle } from "./greeting";

describe("appTitle", () => {
  it("returns the app's title", () => {
    expect(appTitle()).toBe("Writing Workspace");
  });
});
