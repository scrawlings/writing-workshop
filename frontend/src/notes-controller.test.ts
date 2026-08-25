import { describe, expect, it, vi } from "vitest";
import { buildCreateNoteInput, createNotesController } from "./notes-controller";
import type { NoteContent } from "./api-client";

function note(overrides: Partial<NoteContent> = {}): NoteContent {
  return {
    id: 1,
    kind: "thought",
    source_url: null,
    body: "",
    format: "text",
    created_at: "2026-08-25T00:00:00",
    updated_at: "2026-08-25T00:00:00",
    ...overrides,
  };
}

describe("buildCreateNoteInput", () => {
  it("keeps the source_url for a link-kind note", () => {
    expect(buildCreateNoteInput("link", "Worth reading", "https://example.com")).toEqual({
      kind: "link",
      body: "Worth reading",
      source_url: "https://example.com",
    });
  });

  it("drops an empty source_url for a link-kind note", () => {
    expect(buildCreateNoteInput("link", "Worth reading", "")).toEqual({
      kind: "link",
      body: "Worth reading",
      source_url: null,
    });
  });

  it("drops the source_url for a non-link-kind note even if one was supplied", () => {
    expect(buildCreateNoteInput("todo", "Finish this", "https://example.com")).toEqual({
      kind: "todo",
      body: "Finish this",
      source_url: null,
    });
  });
});

describe("createNotesController", () => {
  it("lists notes for the project via the injected API", async () => {
    const api = {
      listNotes: vi.fn().mockResolvedValue([note()]),
      createNote: vi.fn(),
      updateNote: vi.fn(),
      deleteNote: vi.fn(),
    };
    const controller = createNotesController(1, api);

    const notes = await controller.list();

    expect(api.listNotes).toHaveBeenCalledWith(1);
    expect(notes).toEqual([note()]);
  });

  it("creates a note via the injected API, deriving source_url from kind", async () => {
    const api = {
      listNotes: vi.fn(),
      createNote: vi.fn().mockResolvedValue(note({ kind: "link" })),
      updateNote: vi.fn(),
      deleteNote: vi.fn(),
    };
    const controller = createNotesController(1, api);

    await controller.create("link", "Worth reading", "https://example.com");

    expect(api.createNote).toHaveBeenCalledWith(1, {
      kind: "link",
      body: "Worth reading",
      source_url: "https://example.com",
    });
  });

  it("updates a note's body via the injected API", async () => {
    const api = {
      listNotes: vi.fn(),
      createNote: vi.fn(),
      updateNote: vi.fn().mockResolvedValue(note({ body: "edited" })),
      deleteNote: vi.fn(),
    };
    const controller = createNotesController(1, api);

    await controller.update(7, "edited");

    expect(api.updateNote).toHaveBeenCalledWith(1, 7, "edited");
  });

  it("deletes a note via the injected API", async () => {
    const api = {
      listNotes: vi.fn(),
      createNote: vi.fn(),
      updateNote: vi.fn(),
      deleteNote: vi.fn().mockResolvedValue(undefined),
    };
    const controller = createNotesController(1, api);

    await controller.remove(7);

    expect(api.deleteNote).toHaveBeenCalledWith(1, 7);
  });
});
