import { test } from "node:test";
import assert from "node:assert/strict";
import {
  publicationSource,
  publicationDraft,
  confirmPublication,
  checkedPublication,
  readPublication,
  savePublication,
  clearPublication,
  checkedPublicationReceipt,
} from "../src/referencePublication.ts";
const id = "12345678-1234-1234-1234-123456789abc",
  hash = "a".repeat(64);
function passage() {
  const doc = {
    id: "document-1",
    version: 2,
    content_hash: hash,
    status: "indexed",
  };
  return {
    doc,
    citation: {
      ...doc,
      chunk: 1,
      sha256: hash,
      verified_current: true,
      excerpt: "Private document passage retained only in memory.",
    },
  };
}
function event() {
  const { doc, citation } = passage();
  return publicationDraft(
    publicationSource(doc, citation).source,
    ["reviewer", "owner"],
    "10",
    Math.floor(Date.now() / 1000),
    () => id,
  );
}
function storage() {
  const data = new Map<string, string>();
  return {
    data,
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, v: string) => {
      data.set(key, v);
    },
    removeItem: (key: string) => {
      data.delete(key);
    },
  };
}
test("publisher pins a current readable passage and never puts its text into delivery metadata", () => {
  const { doc, citation } = passage(),
    draft = event();
  assert.equal(draft.source.document_version, 2);
  assert.deepEqual(draft.subject_ids, ["owner", "reviewer"]);
  assert(!JSON.stringify(draft).includes(citation.excerpt));
  for (const changed of [
    { ...citation, version: 1 },
    { ...citation, content_hash: "b".repeat(64) },
    { ...citation, verified_current: false },
    { ...citation, id: "other" },
    { ...citation, chunk: 0 },
    { ...citation, excerpt: "" },
  ])
    assert.throws(() => publicationSource(doc, changed));
  assert.throws(() => confirmPublication(draft, false));
  assert.equal(confirmPublication(draft, true).evidence_id, id);
});
test("publication shape bounds recipients, lifetime and metadata-only fields", () => {
  const draft = event();
  for (const minutes of ["4", "61", "1.5", "10x"])
    assert.throws(() => publicationDraft(draft.source, ["owner"], minutes));
  for (const ids of [
    [],
    ["owner", "owner"],
    Array.from({ length: 31 }, (_, i) => "member-" + i),
    ["bad/path"],
  ])
    assert.throws(() => publicationDraft(draft.source, ids, "10"));
  for (const altered of [
    { ...draft, revision: 2 },
    { ...draft, content: "Do not persist document text" },
    { ...draft, source: { ...draft.source, text: "Not metadata" } },
    { ...draft, event_type: "evidence.withdrawn" },
  ])
    assert.throws(() => checkedPublication(altered));
});
test("one scoped immutable delivery survives reload without text, and a late acknowledgement cannot clear another event", () => {
  const store = storage(),
    scope = "publisher:owner:staging",
    draft = event();
  savePublication(store, scope, draft);
  assert.deepEqual(readPublication(store, scope), draft);
  assert(!JSON.stringify([...store.data]).includes(passage().citation.excerpt));
  const different = {
    ...draft,
    evidence_id: "22345678-1234-1234-1234-123456789abc",
  };
  assert.throws(() => savePublication(store, scope, different));
  clearPublication(store, scope, different);
  assert(readPublication(store, scope));
  store.setItem("publisher:owner:other", store.getItem(scope)!);
  assert.throws(() => readPublication(store, "publisher:owner:other"));
  clearPublication(store, scope, draft);
  assert.equal(readPublication(store, scope), null);
  store.setItem(scope, "broken");
  assert.throws(() => readPublication(store, scope));
});
test("publication accepts only its complete immutable receipt and can recover expired historical metadata", () => {
  const draft = event();
  const receipt = {
    id: hash,
    evidence_id: id,
    revision: 1,
    event_type: "evidence.reviewed",
    expires_at: draft.expires_at,
    event_sha256: hash,
    status: "reviewed",
    source: draft.source,
    replayed: false,
  };
  assert.equal(checkedPublicationReceipt(receipt, draft).id, hash);
  assert.equal(
    checkedPublicationReceipt(
      { ...receipt, replayed: true, status: "expired", current_revision: 2 },
      draft,
    ).current_revision,
    2,
  );
  for (const changed of [
    { ...receipt, id: "short" },
    { ...receipt, revision: 2 },
    { ...receipt, source: { ...draft.source, chunk: 2 } },
    { ...receipt, replayed: true },
    { ...receipt, expires_at: draft.expires_at + 1 },
  ])
    assert.throws(() => checkedPublicationReceipt(changed, draft));
  const past = publicationDraft(draft.source, ["owner"], "5", 1000, () => id);
  assert.throws(() => confirmPublication(past, true));
  const store = storage();
  savePublication(store, "original", past);
  assert.equal(readPublication(store, "original")?.issued_at, 1000);
});
