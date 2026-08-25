import { describe, expect, it, vi } from "vitest";
import { createEditorController } from "./editor-state";
import type { DocumentContent } from "./api-client";

describe("createEditorController", () => {
  it("saves the body through the injected saveDocument function", async () => {
    const saveDocument = vi.fn<(projectId: number, body: string) => Promise<DocumentContent>>().mockResolvedValue({
      body: "new text",
      format: "text",
      updated_at: "2026-08-25T00:00:00",
    });
    const controller = createEditorController(1, saveDocument);

    const result = await controller.save("new text");

    expect(saveDocument).toHaveBeenCalledWith(1, "new text");
    expect(result).toEqual({ ok: true });
  });

  it("reports the error and does not throw when saving fails", async () => {
    const saveDocument = vi.fn().mockRejectedValue(new Error("Failed to save document"));
    const controller = createEditorController(1, saveDocument);

    const result = await controller.save("new text");

    expect(result).toEqual({ ok: false, error: "Failed to save document" });
  });
});
