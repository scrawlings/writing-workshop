import { describe, expect, it } from "vitest";
import { groupNotesByKind } from "./note-grouping";
import type { NoteContent } from "./api-client";

function note(overrides: Partial<NoteContent>): NoteContent {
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

describe("groupNotesByKind", () => {
  it("groups notes under their kind, in canonical kind order", () => {
    const notes = [
      note({ id: 1, kind: "todo", body: "Finish this" }),
      note({ id: 2, kind: "link", body: "Read this" }),
      note({ id: 3, kind: "link", body: "And this" }),
    ];

    const groups = groupNotesByKind(notes);

    expect(groups.map((group) => group.kind)).toEqual(["link", "todo"]);
    expect(groups[0]?.notes.map((n) => n.id)).toEqual([2, 3]);
    expect(groups[1]?.notes.map((n) => n.id)).toEqual([1]);
  });

  it("omits kinds with no notes", () => {
    const groups = groupNotesByKind([note({ kind: "question" })]);

    expect(groups).toHaveLength(1);
    expect(groups[0]?.kind).toBe("question");
  });

  it("returns no groups for an empty note list", () => {
    expect(groupNotesByKind([])).toEqual([]);
  });
});
