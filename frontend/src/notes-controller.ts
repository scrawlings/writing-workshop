import {
  createNote,
  deleteNote,
  listNotes,
  updateNote,
  type CreateNoteInput,
  type NoteContent,
  type NoteKind,
} from "./api-client";

function isLinkKind(kind: NoteKind): boolean {
  return kind === "link";
}

export function buildCreateNoteInput(
  kind: NoteKind,
  body: string,
  sourceUrl: string,
): CreateNoteInput {
  return {
    kind,
    body,
    source_url: isLinkKind(kind) && sourceUrl ? sourceUrl : null,
  };
}

export interface NotesApi {
  listNotes: (projectId: number) => Promise<NoteContent[]>;
  createNote: (projectId: number, note: CreateNoteInput) => Promise<NoteContent>;
  updateNote: (projectId: number, noteId: number, body: string) => Promise<NoteContent>;
  deleteNote: (projectId: number, noteId: number) => Promise<void>;
}

const defaultNotesApi: NotesApi = { listNotes, createNote, updateNote, deleteNote };

export interface NotesController {
  list(): Promise<NoteContent[]>;
  create(kind: NoteKind, body: string, sourceUrl: string): Promise<NoteContent>;
  update(noteId: number, body: string): Promise<NoteContent>;
  remove(noteId: number): Promise<void>;
}

export function createNotesController(
  projectId: number,
  api: NotesApi = defaultNotesApi,
): NotesController {
  return {
    list: () => api.listNotes(projectId),
    create: (kind, body, sourceUrl) =>
      api.createNote(projectId, buildCreateNoteInput(kind, body, sourceUrl)),
    update: (noteId, body) => api.updateNote(projectId, noteId, body),
    remove: (noteId) => api.deleteNote(projectId, noteId),
  };
}
