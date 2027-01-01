import assert from "node:assert/strict";
import { test } from "node:test";
import { duplicateReason } from "../post.mjs";
import { decide, runPost } from "../queue.mjs";
import { UncertainUploadError } from "../youtube.mjs";

const now = Date.parse("2027-01-01T00:00:00Z");
const good = { video: "a.mp4", title: "A", publishAt: "2027-01-03T12:00:00Z", approved: true };
function deps(over = {}) {
  const log = [];
  return { log, getVideo: async () => Buffer.from("film"), findDuplicate: async () => undefined,
    save: async (p) => log.push(p.youtube.state),
    upload: async () => { log.push("UPLOAD"); return { id: "x", url: "u", privacy: "private" }; }, ...over };
}

test("only a real yes counts as approval", () => {
  for (const approved of [undefined, false, "true", 1]) assert.equal(decide({ ...good, approved }), "not approved");
  assert.equal(decide(good), "ready");
});
test("nothing already touched is uploaded again", async () => {
  for (const state of ["done", "started", "check", "failed"]) {
    const d = deps();
    await runPost({ ...good, youtube: { state } }, d, now);
    assert.deepEqual(d.log, []);
  }
});
test("started is stored before the upload, then done", async () => {
  const d = deps();
  const r = await runPost(good, d, now);
  assert.deepEqual(d.log, ["started", "UPLOAD", "done"]);
  assert.equal(r.post.youtube.publishAt, "2027-01-03T12:00:00.000Z");
});
test("if started cannot be stored, nothing is uploaded", async () => {
  const d = deps({ save: async () => { throw new Error("push refused"); } });
  await assert.rejects(runPost(good, d, now), /push refused/);
  assert.deepEqual(d.log, []);
});
test("an uncertain upload is left for a person, a refusal is failed", async () => {
  for (const [err, state] of [[new UncertainUploadError("lost"), "check"], [new Error("no"), "failed"]]) {
    const d = deps({ upload: async () => { throw err; } });
    const r = await runPost(good, d, now);
    assert.equal(r.post.youtube.state, state);
    assert.equal(r.error, true);
  }
});
test("no time, a past time or a missing video stops before anything is stored", async () => {
  for (const [post, over] of [[{ ...good, publishAt: undefined }, {}], [{ ...good, publishAt: "2026-01-01T00:00:00Z" }, {}], [good, { getVideo: async () => { throw new Error("gone"); } }]]) {
    const d = deps(over);
    assert.equal((await runPost(post, d, now)).error, true);
    assert.deepEqual(d.log, []);
  }
});
test("a dry run uploads and stores nothing", async () => {
  const d = deps();
  assert.match((await runPost({ ...good, dryRun: true }, d, now)).outcome, /dry run passed/);
  assert.deepEqual(d.log, []);
});
test("a duplicate is refused before anything is stored", async () => {
  const d = deps({ findDuplicate: async () => "already there" });
  assert.match((await runPost(good, d, now)).outcome, /already there/);
  assert.deepEqual(d.log, []);
});
test("spots the same title on the channel and the same file in another post", () => {
  const channel = [{ id: "v1", title: "The  Quiet One (part 1)", privacy: "private" }];
  assert.match(duplicateReason({ title: "the quiet one (Part 1)" }, "h1", channel, []), /v1/);
  assert.match(duplicateReason({ title: "New" }, "h1", channel, [{ name: "b.json", sha256: "h1" }]), /b\.json/);
  assert.equal(duplicateReason({ title: "New" }, "h2", channel, [{ name: "b.json", sha256: "h1" }]), undefined);
});
test("hashtags and emoji added by hand do not hide a duplicate, another part is not one", () => {
  const channel = [{ id: "v2", title: "My Giant Is A Hat \u{1F3D4}\uFE0F (Part 2)#viral #gaint", privacy: "public" }];
  assert.match(duplicateReason({ title: "My Giant Is A Hat (Part 2)" }, "h", channel, []), /v2/);
  assert.equal(duplicateReason({ title: "My Giant Is A Hat (Part 3)" }, "h", channel, []), undefined);
});
