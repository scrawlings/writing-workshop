import { afterEach, describe, expect, it, vi } from "vitest";
import {
  checkSession,
  createNote,
  createProject,
  deleteNote,
  deleteProject,
  getDocument,
  listNotes,
  listProjects,
  login,
  logout,
  renameProject,
  updateDocument,
  updateNote,
} from "./api-client";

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

const project = {
  id: 1,
  title: "My Essay",
  created_at: "2026-08-25T00:00:00",
  updated_at: "2026-08-25T00:00:00",
};

describe("listProjects", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns the parsed project list", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(JSON.stringify([project]))));

    const projects = await listProjects();

    expect(projects).toEqual([project]);
  });
});

describe("createProject", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("posts the title and returns the created project", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(project), { status: 201 }));
    vi.stubGlobal("fetch", fetchMock);

    const created = await createProject("My Essay");

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/projects",
      expect.objectContaining({
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: "My Essay" }),
      }),
    );
    expect(created).toEqual(project);
  });

  it("rejects when the server refuses the request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 401 })));

    await expect(createProject("My Essay")).rejects.toThrow();
  });
});

describe("renameProject", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("patches the title and returns the renamed project", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(project), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    const renamed = await renameProject(1, "Renamed");

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/projects/1",
      expect.objectContaining({
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: "Renamed" }),
      }),
    );
    expect(renamed).toEqual(project);
  });

  it("rejects when the server refuses the request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 404 })));

    await expect(renameProject(1, "Renamed")).rejects.toThrow();
  });
});

describe("deleteProject", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("sends a DELETE request for the project", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetchMock);

    await deleteProject(1);

    expect(fetchMock).toHaveBeenCalledWith("/api/projects/1", { method: "DELETE" });
  });

  it("rejects when the server refuses the request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 404 })));

    await expect(deleteProject(1)).rejects.toThrow();
  });
});

const documentContent = { body: "Once upon a time...", format: "text", updated_at: "2026-08-25T00:00:00" };

describe("getDocument", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns the parsed document", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(documentContent)));
    vi.stubGlobal("fetch", fetchMock);

    const document = await getDocument(1);

    expect(fetchMock).toHaveBeenCalledWith("/api/projects/1/document");
    expect(document).toEqual(documentContent);
  });
});

describe("updateDocument", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("puts the new body and returns the updated document", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(documentContent)));
    vi.stubGlobal("fetch", fetchMock);

    const updated = await updateDocument(1, "Once upon a time...");

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/projects/1/document",
      expect.objectContaining({
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ body: "Once upon a time..." }),
      }),
    );
    expect(updated).toEqual(documentContent);
  });

  it("rejects when the server refuses the request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 401 })));

    await expect(updateDocument(1, "text")).rejects.toThrow();
  });
});

const note = {
  id: 1,
  kind: "thought" as const,
  source_url: null,
  body: "A stray idea",
  format: "text" as const,
  created_at: "2026-08-25T00:00:00",
  updated_at: "2026-08-25T00:00:00",
};

describe("listNotes", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns the parsed note list", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify([note])));
    vi.stubGlobal("fetch", fetchMock);

    const notes = await listNotes(1);

    expect(fetchMock).toHaveBeenCalledWith("/api/projects/1/notes");
    expect(notes).toEqual([note]);
  });
});

describe("createNote", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("posts the note and returns the created note", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(note), { status: 201 }));
    vi.stubGlobal("fetch", fetchMock);

    const created = await createNote(1, { kind: "thought", body: "A stray idea" });

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/projects/1/notes",
      expect.objectContaining({
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kind: "thought", body: "A stray idea" }),
      }),
    );
    expect(created).toEqual(note);
  });

  it("rejects when the server refuses the request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 401 })));

    await expect(createNote(1, { kind: "thought", body: "x" })).rejects.toThrow();
  });
});

describe("updateNote", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("puts the new body and returns the updated note", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(note), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    const updated = await updateNote(1, 1, "Edited");

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/projects/1/notes/1",
      expect.objectContaining({
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ body: "Edited" }),
      }),
    );
    expect(updated).toEqual(note);
  });

  it("rejects when the server refuses the request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 404 })));

    await expect(updateNote(1, 1, "Edited")).rejects.toThrow();
  });
});

describe("deleteNote", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("sends a DELETE request for the note", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal("fetch", fetchMock);

    await deleteNote(1, 1);

    expect(fetchMock).toHaveBeenCalledWith("/api/projects/1/notes/1", { method: "DELETE" });
  });

  it("rejects when the server refuses the request", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 404 })));

    await expect(deleteNote(1, 1)).rejects.toThrow();
  });
});
