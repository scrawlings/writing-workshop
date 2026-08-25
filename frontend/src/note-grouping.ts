import type { NoteContent, NoteKind } from "./api-client";

export const NOTE_KIND_ORDER: readonly NoteKind[] = [
  "link",
  "clipping",
  "thought",
  "question",
  "todo",
];

export type NoteGroup = {
  kind: NoteKind;
  notes: NoteContent[];
};

export function groupNotesByKind(notes: NoteContent[]): NoteGroup[] {
  return NOTE_KIND_ORDER.map((kind) => ({
    kind,
    notes: notes.filter((note) => note.kind === kind),
  })).filter((group) => group.notes.length > 0);
}
