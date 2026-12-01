"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { Button } from "@/components/ui/button";
import { ApiError, deleteWebReference, getWebReference, listWebReferences,
  saveWebReference, type WebReference, type WebReferenceFields } from "@/lib/api";

const blank = { title: "", url: "", notes: "" };

function message(error: unknown) {
  if (error instanceof ApiError) {
    if (error.status === 401) return "Sign in with an eligible IT account.";
    if (error.status === 404) return "This reference is unavailable.";
    if (error.status === 412) return "This reference changed. Reopen it before editing or deleting.";
    if (error.status === 409) return "You have reached the 500-reference limit.";
    if (error.status === 400) return "Check the title, notes, and HTTPS URL.";
  }
  return "The request could not be completed. Try again.";
}

export function WebReferencesWorkspace() {
  const [rows, setRows] = useState<WebReference[]>([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [refresh, setRefresh] = useState(0);
  const [ready, setReady] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [item, setItem] = useState<WebReference>();
  const [draft, setDraft] = useState<WebReferenceFields>();
  const [confirm, setConfirm] = useState(false);
  const selection = useRef(0);
  const listing = useRef(0);
  const pending = useRef(false);
  const title = useRef<HTMLInputElement>(null);
  const add = useRef<HTMLButtonElement>(null);
  const keep = useRef<HTMLButtonElement>(null);
  const remove = useRef<HTMLButtonElement>(null);

  const clear = useCallback(() => {
    ++selection.current;
    setItem(undefined);
    setDraft(undefined);
    setConfirm(false);
  }, []);

  const deny = useCallback(() => {
    ++listing.current;
    clear();
    setRows([]);
    setPages(0);
    setReady(false);
    setLoading(false);
  }, [clear]);

  useEffect(() => {
    let current = true;
    const generation = ++listing.current;
    listWebReferences(page).then(result => {
      if (!current || generation !== listing.current) return;
      if (page > Math.max(1, result.pagination.total_pages)) {
        setPage(Math.max(1, result.pagination.total_pages));
        return;
      }
      setRows(result.references);
      setPages(result.pagination.total_pages);
      setReady(true);
      setLoading(false);
    }).catch(reason => {
      if (!current || generation !== listing.current) return;
      if (reason instanceof ApiError && reason.status === 401) deny();
      else {
        setRows([]);
        setReady(false);
        setLoading(false);
      }
      setError(message(reason));
    });
    return () => { current = false; };
  }, [page, refresh, deny]);

  function start() {
    clear();
    setError("");
    setDraft(blank);
    requestAnimationFrame(() => title.current?.focus());
  }

  async function open(id: string) {
    clear();
    setError("");
    const generation = selection.current;
    try {
      const selected = await getWebReference(id);
      if (selection.current !== generation) return;
      setItem(selected);
      setDraft({ title: selected.title, url: selected.url, notes: selected.notes });
      requestAnimationFrame(() => title.current?.focus());
    } catch (reason) {
      if (selection.current !== generation) return;
      if (reason instanceof ApiError && reason.status === 401) deny();
      setError(message(reason));
    }
  }

  function changePage(next: number) {
    clear();
    setError("");
    setLoading(true);
    setPage(next);
  }

  async function mutate(event?: FormEvent) {
    event?.preventDefault();
    if (pending.current || !draft || !ready) return;
    pending.current = true;
    setBusy(true);
    setError("");
    try {
      if (confirm && item) await deleteWebReference(item);
      else await saveWebReference(draft, item);
      clear();
      setLoading(true);
      setRefresh(value => value + 1);
      requestAnimationFrame(() => add.current?.focus());
    } catch (reason) {
      setError(message(reason));
      if (reason instanceof ApiError) {
        if (reason.status === 401) deny();
        else if ([404, 412].includes(reason.status)) clear();
      }
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }

  return <main className="mx-auto max-w-5xl space-y-6 p-4 sm:p-8">
    <Link href="/dashboard" className="underline">Back to dashboard</Link>
    <h1 className="text-2xl font-semibold">Web References</h1>
    <p>Saving a URL does not import or verify the website. Store credentials in Vault, never in notes or URLs.</p>
    {error && <p role="alert">{error}</p>}
    {loading && <p role="status">Loading references…</p>}
    {!ready && !loading && <Button onClick={() => { setError(""); setLoading(true); setRefresh(value => value + 1); }}>Try again</Button>}
    {ready && <div className="grid gap-6 md:grid-cols-2">
      <section aria-label="Saved references" className="space-y-3">
        <Button ref={add} disabled={busy} onClick={start}>Add reference</Button>
        {!loading && rows.length === 0 && <p>No saved references.</p>}
        {!loading && <ul className="space-y-2">{rows.map(row =>
          <li key={row.id}><Button variant="outline" disabled={busy} onClick={() => void open(row.id)}
            className="h-auto max-w-full whitespace-normal break-all">{row.title}</Button></li>)}</ul>}
        {pages > 1 && <nav aria-label="Reference pages" className="flex flex-wrap items-center gap-2">
          <Button disabled={page <= 1 || loading || busy} onClick={() => changePage(page - 1)}>Previous</Button>
          <span>Page {page} of {pages}</span>
          <Button disabled={page >= pages || loading || busy} onClick={() => changePage(page + 1)}>Next</Button>
        </nav>}
      </section>
      {draft && <form onSubmit={event => void mutate(event)} className="space-y-3">
        <h2 className="text-lg font-semibold">{item ? "Edit reference" : "Add reference"}</h2>
        <fieldset disabled={busy || confirm} className="space-y-3">
          <label className="block">Title<input ref={title} required maxLength={200} className="block w-full rounded border p-2"
            value={draft.title} onChange={event => setDraft({ ...draft, title: event.target.value })} /></label>
          <label className="block">HTTPS URL<input required type="url" maxLength={2048} className="block w-full rounded border p-2"
            value={draft.url} onChange={event => setDraft({ ...draft, url: event.target.value })} /></label>
          <label className="block">Notes<textarea maxLength={2000} className="block w-full rounded border p-2"
            value={draft.notes} onChange={event => setDraft({ ...draft, notes: event.target.value })} /></label>
        </fieldset>
        {confirm ? <div role="group" aria-label="Confirm deletion" className="space-y-2">
          <p>Permanently delete this reference?</p>
          <Button type="button" variant="outline" disabled={busy} onClick={() => void mutate()}>Confirm deletion</Button>
          <Button ref={keep} type="button" variant="outline" disabled={busy} onClick={() => {
            setConfirm(false);
            requestAnimationFrame(() => remove.current?.focus());
          }}>Keep reference</Button>
        </div> : <div className="flex flex-wrap gap-2">
          <Button type="submit" disabled={busy}>Save reference</Button>
          {item && <Button ref={remove} type="button" variant="outline" disabled={busy} onClick={() => {
            setConfirm(true);
            requestAnimationFrame(() => keep.current?.focus());
          }}>Delete reference</Button>}
          <Button type="button" variant="outline" disabled={busy} onClick={() => { clear(); add.current?.focus(); }}>Cancel</Button>
        </div>}
      </form>}
    </div>}
  </main>;
}
