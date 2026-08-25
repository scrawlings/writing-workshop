import "./style.css";
import { redirectIfUnauthenticated } from "./auth-guard";
import {
  createProject,
  deleteProject,
  listProjects,
  renameProject,
  type ProjectSummary,
} from "./api-client";

await redirectIfUnauthenticated(window.location);

const projectList = document.querySelector<HTMLUListElement>("#project-list")!;
const createForm = document.querySelector<HTMLFormElement>("#create-project-form")!;

function renderProjectRow(project: ProjectSummary): HTMLLIElement {
  const row = document.createElement("li");

  const link = document.createElement("a");
  link.href = `/editor.html?project=${project.id}`;
  link.textContent = project.title;
  row.append(link);

  const renameButton = document.createElement("button");
  renameButton.type = "button";
  renameButton.textContent = "Rename";
  renameButton.addEventListener("click", () => {
    const newTitle = window.prompt("Rename project", project.title);
    if (!newTitle) return;
    void renameProject(project.id, newTitle).then(refresh);
  });
  row.append(renameButton);

  const deleteButton = document.createElement("button");
  deleteButton.type = "button";
  deleteButton.textContent = "Delete";
  deleteButton.addEventListener("click", () => {
    if (!window.confirm(`Delete "${project.title}"? This cannot be undone.`)) return;
    void deleteProject(project.id).then(refresh);
  });
  row.append(deleteButton);

  return row;
}

async function refresh(): Promise<void> {
  const projects = await listProjects();
  projectList.replaceChildren(...projects.map(renderProjectRow));
}

createForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const data = new FormData(createForm);
  const title = String(data.get("title") ?? "").trim();
  if (!title) return;

  void createProject(title).then(() => {
    createForm.reset();
    void refresh();
  });
});

void refresh();
