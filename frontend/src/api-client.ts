export type AuthStatus = { authenticated: boolean };

function jsonInit(method: string, body: unknown): RequestInit {
  return {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
}

async function ensureOk(response: Response, errorMessage: string): Promise<Response> {
  if (!response.ok) {
    throw new Error(errorMessage);
  }
  return response;
}

export async function login(username: string, password: string): Promise<void> {
  const response = await fetch("/api/auth/login", jsonInit("POST", { username, password }));
  await ensureOk(response, "Invalid username or password");
}

export async function logout(): Promise<void> {
  await fetch("/api/auth/logout", { method: "POST" });
}

export async function checkSession(): Promise<AuthStatus> {
  const response = await fetch("/api/auth/session");
  return (await response.json()) as AuthStatus;
}

export type ProjectSummary = {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
};

export type ContentFormat = "text" | "markdown";

export type DocumentContent = {
  body: string;
  format: ContentFormat;
  updated_at: string;
};

export async function listProjects(): Promise<ProjectSummary[]> {
  const response = await fetch("/api/projects");
  await ensureOk(response, "Failed to load projects");
  return (await response.json()) as ProjectSummary[];
}

export async function createProject(title: string): Promise<ProjectSummary> {
  const response = await fetch("/api/projects", jsonInit("POST", { title }));
  await ensureOk(response, "Failed to create project");
  return (await response.json()) as ProjectSummary;
}

export async function renameProject(projectId: number, title: string): Promise<ProjectSummary> {
  const response = await fetch(`/api/projects/${projectId}`, jsonInit("PATCH", { title }));
  await ensureOk(response, "Failed to rename project");
  return (await response.json()) as ProjectSummary;
}

export async function deleteProject(projectId: number): Promise<void> {
  const response = await fetch(`/api/projects/${projectId}`, { method: "DELETE" });
  await ensureOk(response, "Failed to delete project");
}

export async function getDocument(projectId: number): Promise<DocumentContent> {
  const response = await fetch(`/api/projects/${projectId}/document`);
  await ensureOk(response, "Failed to load document");
  return (await response.json()) as DocumentContent;
}

export async function updateDocument(projectId: number, body: string): Promise<DocumentContent> {
  const response = await fetch(`/api/projects/${projectId}/document`, jsonInit("PUT", { body }));
  await ensureOk(response, "Failed to save document");
  return (await response.json()) as DocumentContent;
}

export type NoteKind = "link" | "clipping" | "thought" | "question" | "todo";

export type NoteContent = {
  id: number;
  kind: NoteKind;
  source_url: string | null;
  body: string;
  format: ContentFormat;
  created_at: string;
  updated_at: string;
};

export type CreateNoteInput = {
  kind: NoteKind;
  body: string;
  source_url?: string | null;
};

export async function listNotes(projectId: number): Promise<NoteContent[]> {
  const response = await fetch(`/api/projects/${projectId}/notes`);
  await ensureOk(response, "Failed to load notes");
  return (await response.json()) as NoteContent[];
}

export async function createNote(projectId: number, note: CreateNoteInput): Promise<NoteContent> {
  const response = await fetch(`/api/projects/${projectId}/notes`, jsonInit("POST", note));
  await ensureOk(response, "Failed to create note");
  return (await response.json()) as NoteContent;
}

export async function updateNote(
  projectId: number,
  noteId: number,
  body: string,
): Promise<NoteContent> {
  const response = await fetch(
    `/api/projects/${projectId}/notes/${noteId}`,
    jsonInit("PUT", { body }),
  );
  await ensureOk(response, "Failed to save note");
  return (await response.json()) as NoteContent;
}

export async function deleteNote(projectId: number, noteId: number): Promise<void> {
  const response = await fetch(`/api/projects/${projectId}/notes/${noteId}`, { method: "DELETE" });
  await ensureOk(response, "Failed to delete note");
}
