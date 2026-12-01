import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, expect, it, vi } from "vitest";
import * as api from "@/lib/api";
import { WebReferencesWorkspace } from "./web-references-workspace";

const first = { id: "one", revision: 1, title: "First", url: "https://docs.acme.com/", notes: "" };
const second = { ...first, id: "two", title: "Second" };

afterEach(() => vi.restoreAllMocks());

function list(references: api.WebReference[]) {
  vi.spyOn(api, "listWebReferences").mockResolvedValue({ references, pagination: { total_pages: 1 } });
  render(<WebReferencesWorkspace />);
  return userEvent.setup();
}

it("creates a reference using the private API", async () => {
  const save = vi.spyOn(api, "saveWebReference").mockResolvedValue(first);
  const user = list([]);
  await user.click(await screen.findByRole("button", { name: "Add reference" }));
  await user.type(screen.getByLabelText("Title"), first.title);
  await user.type(screen.getByLabelText("HTTPS URL"), first.url);
  await user.click(screen.getByRole("button", { name: "Save reference" }));
  expect(save).toHaveBeenCalledWith({ title: first.title, url: first.url, notes: "" }, undefined);
});

it("ignores stale detail and requires explicit confirmation before deleting", async () => {
  let complete!: (item: api.WebReference) => void;
  const pending = new Promise<api.WebReference>(resolve => { complete = resolve; });
  vi.spyOn(api, "getWebReference").mockReturnValueOnce(pending).mockResolvedValueOnce(second);
  const remove = vi.spyOn(api, "deleteWebReference").mockResolvedValue(undefined);
  const user = list([first, second]);
  await user.click(await screen.findByRole("button", { name: "First" }));
  await user.click(screen.getByRole("button", { name: "Second" }));
  await act(async () => { complete(first); await pending; });
  expect(screen.getByLabelText("Title")).toHaveValue("Second");
  await user.click(screen.getByRole("button", { name: "Delete reference" }));
  expect(remove).not.toHaveBeenCalled();
  await user.click(screen.getByRole("button", { name: "Confirm deletion" }));
  expect(remove).toHaveBeenCalledWith(second);
});

it("reports revision conflicts and closes the stale editor", async () => {
  vi.spyOn(api, "getWebReference").mockResolvedValue(first);
  vi.spyOn(api, "saveWebReference").mockRejectedValue(new api.ApiError(412, "revision_conflict", "Changed"));
  const user = list([first]);
  await user.click(await screen.findByRole("button", { name: "First" }));
  await user.click(await screen.findByRole("button", { name: "Save reference" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Reopen it");
  await waitFor(() => expect(screen.queryByLabelText("Title")).not.toBeInTheDocument());
});

it("blocks duplicate saves and reports a capacity conflict", async () => {
  let reject!: (reason: unknown) => void;
  const pending = new Promise<api.WebReference>((_, fail) => { reject = fail; });
  const save = vi.spyOn(api, "saveWebReference").mockReturnValue(pending);
  const user = list([]);
  await user.click(await screen.findByRole("button", { name: "Add reference" }));
  await user.type(screen.getByLabelText("Title"), first.title);
  await user.type(screen.getByLabelText("HTTPS URL"), first.url);
  const form = screen.getByLabelText("Title").closest("form")!;
  fireEvent.submit(form);
  fireEvent.submit(form);
  expect(save).toHaveBeenCalledTimes(1);
  await act(async () => { reject(new api.ApiError(409, "reference_capacity", "Full")); });
  expect(await screen.findByRole("alert")).toHaveTextContent("500-reference limit");
  expect(screen.getByLabelText("Title")).toHaveValue(first.title);
});
