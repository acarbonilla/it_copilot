import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { StrictMode } from "react";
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

function holdFocusFrames() {
  const frames: FrameRequestCallback[] = [];
  let nextId = 0;
  vi.spyOn(window, "requestAnimationFrame").mockImplementation(callback => {
    frames.push(callback);
    return ++nextId;
  });
  const cancel = vi.spyOn(window, "cancelAnimationFrame").mockImplementation(() => {});
  // Deliver even a canceled callback to verify it cannot act on a newer editor.
  const flush = () => act(() => { for (const callback of frames.splice(0)) callback(0); });
  return { frames, cancel, flush };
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
  const { frames, flush } = holdFocusFrames();
  let complete!: (item: api.WebReference) => void;
  const pending = new Promise<api.WebReference>(resolve => { complete = resolve; });
  vi.spyOn(api, "getWebReference").mockReturnValueOnce(pending).mockResolvedValueOnce(second);
  const remove = vi.spyOn(api, "deleteWebReference").mockResolvedValue(undefined);
  const save = vi.spyOn(api, "saveWebReference").mockResolvedValue(second);
  const user = list([first, second]);
  await user.click(await screen.findByRole("button", { name: "First" }));
  await user.click(screen.getByRole("button", { name: "Second" }));
  await act(async () => { complete(first); await pending; });
  expect(screen.getByLabelText("Title")).toHaveValue("Second");
  expect(frames).toHaveLength(1);
  const deleteButton = screen.getByRole("button", { name: "Delete reference" });
  deleteButton.focus();
  flush();
  expect(deleteButton).toHaveFocus();
  await user.keyboard("{Enter}");
  const keep = screen.getByRole("button", { name: "Keep reference" });
  flush();
  expect(keep).toHaveFocus();
  await user.keyboard("{Enter}");
  flush();
  expect(screen.getByRole("button", { name: "Delete reference" })).toHaveFocus();
  await user.keyboard("{Enter}");
  expect(remove).not.toHaveBeenCalled();
  expect(save).not.toHaveBeenCalled();
  await user.click(screen.getByRole("button", { name: "Confirm deletion" }));
  flush();
  expect(remove).toHaveBeenCalledWith(second);
  expect(save).not.toHaveBeenCalled();
  expect(screen.getByRole("button", { name: "Add reference" })).toHaveFocus();
});

it("discards focus requests from a replaced or closed editor", async () => {
  const { frames, cancel, flush } = holdFocusFrames();
  vi.spyOn(api, "getWebReference").mockResolvedValueOnce(first).mockResolvedValueOnce(second);
  const user = list([first, second]);
  await user.click(await screen.findByRole("button", { name: "First" }));
  await user.click(screen.getByRole("button", { name: "Second" }));
  expect(screen.getByLabelText("Title")).toHaveValue("Second");
  expect(frames).toHaveLength(2);
  expect(cancel).toHaveBeenCalledWith(1);
  const stale = frames.shift()!;
  act(() => stale(0));
  expect(screen.getByRole("button", { name: "Second" })).toHaveFocus();
  await user.click(screen.getByRole("button", { name: "Cancel" }));
  expect(cancel).toHaveBeenCalledWith(2);
  expect(screen.queryByLabelText("Title")).not.toBeInTheDocument();
  flush();
  expect(screen.getByRole("button", { name: "Add reference" })).toHaveFocus();
});

it("does not request title focus when focus moved during the detail load", async () => {
  const { frames } = holdFocusFrames();
  let finish!: (item: api.WebReference) => void;
  vi.spyOn(api, "getWebReference").mockReturnValue(new Promise(resolve => { finish = resolve; }));
  const user = list([first]);
  await user.click(await screen.findByRole("button", { name: "First" }));
  const dashboard = screen.getByRole("link", { name: "Back to dashboard" });
  dashboard.focus();
  await act(async () => { finish(first); });
  expect(screen.getByLabelText("Title")).toHaveValue("First");
  expect(frames).toHaveLength(0);
  expect(dashboard).toHaveFocus();
});

it("cancels pending editor focus on unmount", async () => {
  const { frames, cancel, flush } = holdFocusFrames();
  vi.spyOn(api, "listWebReferences").mockResolvedValue({ references: [], pagination: { total_pages: 0 } });
  const { unmount } = render(<WebReferencesWorkspace />);
  fireEvent.click(await screen.findByRole("button", { name: "Add reference" }));
  expect(frames).toHaveLength(1);
  const editorTitle = screen.getByLabelText("Title");
  const focus = vi.spyOn(editorTitle, "focus");
  unmount();
  expect(cancel).toHaveBeenCalledWith(1);
  flush();
  expect(focus).not.toHaveBeenCalled();
});

it("clears private state on detail denial and ignores older list and detail results", async () => {
  let finishList!: (value: Awaited<ReturnType<typeof api.listWebReferences>>) => void;
  let finishDetail!: (value: api.WebReference) => void;
  const lateList = new Promise<Awaited<ReturnType<typeof api.listWebReferences>>>(resolve => { finishList = resolve; });
  const lateDetail = new Promise<api.WebReference>(resolve => { finishDetail = resolve; });
  const page = { references: [first, second], pagination: { total_pages: 1 } };
  vi.spyOn(api, "listWebReferences").mockReturnValueOnce(lateList).mockResolvedValueOnce(page);
  vi.spyOn(api, "getWebReference").mockReturnValueOnce(lateDetail)
    .mockRejectedValueOnce(new api.ApiError(401, "authentication_required", "Denied"));
  render(<StrictMode><WebReferencesWorkspace /></StrictMode>);
  const user = userEvent.setup();
  await user.click(await screen.findByRole("button", { name: "First" }));
  await user.click(screen.getByRole("button", { name: "Second" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Sign in");
  await act(async () => { finishList(page); finishDetail(first); });
  expect(screen.queryByRole("region", { name: "Saved references" })).not.toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "First" })).not.toBeInTheDocument();
  expect(screen.queryByLabelText("Title")).not.toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Try again" })).toBeVisible();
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
