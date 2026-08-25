import "./style.css";
import { EditorView, basicSetup } from "codemirror";
import { redirectIfUnauthenticated } from "./auth-guard";
import { getDocument } from "./api-client";
import { createEditorController } from "./editor-state";

await redirectIfUnauthenticated(window.location);

const params = new URLSearchParams(window.location.search);
const projectId = Number(params.get("project"));

const saveStatus = document.querySelector<HTMLParagraphElement>("#save-status")!;
const saveButton = document.querySelector<HTMLButtonElement>("#save")!;

if (Number.isNaN(projectId)) {
  saveStatus.textContent = "No project specified.";
} else {
  const documentContent = await getDocument(projectId);
  const controller = createEditorController(projectId);

  const view = new EditorView({
    doc: documentContent.body,
    extensions: [basicSetup],
    parent: document.querySelector<HTMLDivElement>("#editor")!,
  });

  saveButton.addEventListener("click", () => {
    void controller.save(view.state.doc.toString()).then((result) => {
      saveStatus.textContent = result.ok ? "Saved." : result.error;
    });
  });
}
