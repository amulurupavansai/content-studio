import assert from "node:assert/strict";
import { test } from "node:test";
import { buildVideo, getAccessToken, getMyChannel, listMyVideos, setCover, uploadVideo, UncertainUploadError } from "../youtube.mjs";

const keys = { clientId: "id", clientSecret: "hush", refreshToken: "refresh" };
function fake(...replies) {
  const calls = [];
  const fn = async (url, init) => {
    calls.push({ url: String(url), init });
    const r = replies.shift();
    if (r instanceof Error) throw r;
    return r;
  };
  return Object.assign(fn, { calls });
}
const json = (body, status = 200, headers) => new Response(JSON.stringify(body), { status, headers });
const started = () => new Response("", { status: 200, headers: { location: "https://up.example/1" } });

test("signs in with trimmed keys", async () => {
  const f = fake(json({ access_token: "tok" }));
  assert.equal(await getAccessToken({ ...keys, refreshToken: " refresh\n" }, f), "tok");
  assert.equal(f.calls[0].init.body.get("refresh_token"), "refresh");
});
test("names a missing secret and calls nobody", async () => {
  const f = fake();
  await assert.rejects(getAccessToken({ ...keys, refreshToken: "" }, f), /refreshToken/);
  assert.equal(f.calls.length, 0);
});
test("a sign-in error shows the reason and no key", async () => {
  const f = fake(json({ error: "invalid_grant", error_description: "Bad Request" }, 400));
  await assert.rejects(getAccessToken(keys, f), (e) => /invalid_grant/.test(e.message) && !/hush/.test(e.message));
});
test("reports a sign-in without a channel", async () => {
  await assert.rejects(getMyChannel("t", fake(json({}))), /no YouTube channel/);
});
test("a scheduled video is private with its time in UTC", () => {
  const v = buildVideo({ title: "A", publishAt: "2027-01-02T20:30:00+05:30", privacy: "public" }, Date.parse("2027-01-01T00:00:00Z"));
  assert.equal(v.status.privacyStatus, "private");
  assert.equal(v.status.publishAt, "2027-01-02T15:00:00.000Z");
  assert.equal(v.status.containsSyntheticMedia, true);
});
test("refuses past times, bad times, long titles and angle brackets", () => {
  assert.throws(() => buildVideo({ title: "A", publishAt: "2020-01-01T00:00:00Z" }), /past/);
  assert.throws(() => buildVideo({ title: "A", publishAt: "soon" }), /valid time/);
  assert.throws(() => buildVideo({ title: "x".repeat(101) }), /100/);
  assert.throws(() => buildVideo({ title: "a<b" }), /does not allow/);
});
test("is private unless told otherwise", () => assert.equal(buildVideo({ title: "A" }).status.privacyStatus, "private"));
test("uploads the bytes and returns the link", async () => {
  const f = fake(started(), json({ id: "abc", status: { privacyStatus: "private" } }));
  const r = await uploadVideo("t", Buffer.from("film"), buildVideo({ title: "A" }), f);
  assert.deepEqual(r, { id: "abc", url: "https://www.youtube.com/shorts/abc", privacy: "private" });
  assert.equal(f.calls[0].init.headers["X-Upload-Content-Length"], "4");
  assert.equal(f.calls[1].url, "https://up.example/1");
});
test("a refusal before the upload is a plain error", async () => {
  const f = fake(json({ error: { message: "No quota", errors: [{ reason: "quotaExceeded" }] } }, 403));
  await assert.rejects(uploadVideo("t", Buffer.from("x"), {}, f), (e) => /quotaExceeded/.test(e.message) && !(e instanceof UncertainUploadError));
});
test("a lost connection or server error is uncertain and not retried", async () => {
  for (const reply of [new Error("reset"), new Response("", { status: 503 })]) {
    const f = fake(started(), reply);
    await assert.rejects(uploadVideo("t", Buffer.from("x"), {}, f), UncertainUploadError);
    assert.equal(f.calls.length, 2);
  }
});
test("lists every page of the channel, private videos too", async () => {
  const item = (id) => ({ contentDetails: { videoId: id } });
  const v = (id, privacyStatus, publishAt) => json({ items: [{ id, snippet: { title: id }, status: { privacyStatus, publishAt }, statistics: { viewCount: "7" } }] });
  const f = fake(json({ items: [{ contentDetails: { relatedPlaylists: { uploads: "UU1" } } }] }),
    json({ items: [item("a")], nextPageToken: "p2" }), v("a", "public"), json({ items: [item("b")] }), v("b", "private", "2027-01-05T00:00:00Z"));
  const r = await listMyVideos("t", f);
  assert.deepEqual(r.map((x) => [x.id, x.privacy, x.views]), [["a", "public", 7], ["b", "private", 7]]);
  assert.match(f.calls[3].url, /pageToken=p2/);
});
const processing = (processingStatus) => json({ items: [{ processingDetails: { processingStatus } }] });
test("waits for processing before setting the cover", async () => {
  const f = fake(processing("processing"), processing("succeeded"), json({}));
  let waits = 0;
  await setCover("t", "v1", Buffer.from("jpg"), { fetchFn: f, wait: async () => waits++ });
  assert.equal(waits, 1);
  assert.match(f.calls[2].url, /thumbnails\/set\?videoId=v1/);
});
test("sends no cover for a failed or endless video, and reports a refusal", async () => {
  for (const s of ["failed", "processing"]) {
    const f = fake(processing(s), processing(s));
    await assert.rejects(setCover("t", "v", Buffer.from("x"), { fetchFn: f, wait: async () => {}, tries: 2 }));
    assert.ok(!f.calls.some((c) => c.url.includes("thumbnails")));
  }
  await assert.rejects(setCover("t", "v", Buffer.from("x"), { fetchFn: fake(processing("succeeded"), json({ error: { message: "no" } }, 403)) }), /refused the cover/);
});
