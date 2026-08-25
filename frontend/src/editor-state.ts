import { updateDocument, type DocumentContent } from "./api-client";

export type SaveResult = { ok: true } | { ok: false; error: string };

export interface EditorController {
  save(body: string): Promise<SaveResult>;
}

export function createEditorController(
  projectId: number,
  saveDocument: (projectId: number, body: string) => Promise<DocumentContent> = updateDocument,
): EditorController {
  return {
    async save(body: string): Promise<SaveResult> {
      try {
        await saveDocument(projectId, body);
      } catch (error) {
        const message = error instanceof Error ? error.message : "Save failed";
        return { ok: false, error: message };
      }
      return { ok: true };
    },
  };
}
