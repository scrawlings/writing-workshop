import "./style.css";
import { EditorView, basicSetup } from "codemirror";
import { redirectIfUnauthenticated } from "./auth-guard";
import { getDocument, type NoteContent, type NoteKind } from "./api-client";
import { createEditorController } from "./editor-state";
import { groupNotesByKind } from "./note-grouping";
import { createNotesController, type NotesController } from "./notes-controller";

await redirectIfUnauthenticated(window.location);

const params = new URLSearchParams(window.location.search);
const projectId = Number(params.get("project"));

const saveStatus = document.querySelector<HTMLParagraphElement>("#save-status")!;
const saveButton = document.querySelector<HTMLButtonElement>("#save")!;
const notesSection = document.querySelector<HTMLElement>("#notes")!;

if (Number.isNaN(projectId)) {
  saveStatus.textContent = "No project specified.";
  notesSection.hidden = true;
} else {
  const documentContent = await getDocument(projectId);
  const editor = createEditorController(projectId);

  const view = new EditorView({
    doc: documentContent.body,
    extensions: [basicSetup],
    parent: document.querySelector<HTMLDivElement>("#editor")!,
  });

  saveButton.addEventListener("click", () => {
    void editor.save(view.state.doc.toString()).then((result) => {
      saveStatus.textContent = result.ok ? "Saved." : result.error;
    });
  });

  setUpNotes(createNotesController(projectId));
}

function setUpNotes(notes: NotesController): void {
  const noteGroupsContainer = document.querySelector<HTMLDivElement>("#note-groups")!;
  const createNoteForm = document.querySelector<HTMLFormElement>("#create-note-form")!;
  const kindSelect = document.querySelector<HTMLSelectElement>("#note-kind-select")!;
  const sourceUrlLabel = document.querySelector<HTMLLabelElement>("#source-url-label")!;

  function updateSourceUrlVisibility(): void {
    sourceUrlLabel.hidden = kindSelect.value !== "link";
  }

  kindSelect.addEventListener("change", updateSourceUrlVisibility);
  updateSourceUrlVisibility();

  function renderNoteRow(note: NoteContent): HTMLLIElement {
    const row = document.createElement("li");

    const meta = document.createElement("div");
    meta.textContent = note.source_url ? `${note.kind} — ${note.source_url}` : note.kind;
    row.append(meta);

    const textarea = document.createElement("textarea");
    textarea.value = note.body;
    row.append(textarea);

    const saveNoteButton = document.createElement("button");
    saveNoteButton.type = "button";
    saveNoteButton.textContent = "Save";
    saveNoteButton.addEventListener("click", () => {
      void notes.update(note.id, textarea.value).then(refreshNotes);
    });
    row.append(saveNoteButton);

    const deleteNoteButton = document.createElement("button");
    deleteNoteButton.type = "button";
    deleteNoteButton.textContent = "Delete";
    deleteNoteButton.addEventListener("click", () => {
      if (!window.confirm("Delete this note?")) return;
      void notes.remove(note.id).then(refreshNotes);
    });
    row.append(deleteNoteButton);

    return row;
  }

  async function refreshNotes(): Promise<void> {
    const groups = groupNotesByKind(await notes.list());

    noteGroupsContainer.replaceChildren(
      ...groups.map((group) => {
        const section = document.createElement("div");

        const heading = document.createElement("h3");
        heading.textContent = group.kind;
        section.append(heading);

        const list = document.createElement("ul");
        list.append(...group.notes.map(renderNoteRow));
        section.append(list);

        return section;
      }),
    );
  }

  createNoteForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const data = new FormData(createNoteForm);
    const kind = String(data.get("kind") ?? "") as NoteKind;
    const body = String(data.get("body") ?? "").trim();
    const sourceUrl = String(data.get("source_url") ?? "").trim();
    if (!body) return;

    void notes.create(kind, body, sourceUrl).then(() => {
      createNoteForm.reset();
      updateSourceUrlVisibility();
      void refreshNotes();
    });
  });

  void refreshNotes();
}
