// The queue: one JSON file per post. Decides what may be uploaded and records what happened.
import { buildVideo, UncertainUploadError } from "./youtube.mjs";

/** "ready", or the reason this post is left alone. */
export function decide(post) {
  const state = post.youtube?.state;
  if (state === "done") return "already uploaded";
  if (state === "started" || state === "check") return "needs a person to check the channel";
  if (state === "failed") return "failed earlier; clear its youtube result to try again";
  if (post.approved !== true) return "not approved";
  return "ready";
}

/**
 * deps: findDuplicate(post, bytes) -> reason or nothing, getVideo(name) -> bytes, save(post) -> stored for good, upload(bytes, video) -> {id, url, privacy}
 * "started" is stored before the upload, so a crash can never lead to a second upload.
 */
export async function runPost(post, deps, now = Date.now()) {
  const verdict = decide(post);
  if (verdict !== "ready") return { post, outcome: verdict };
  const stamp = () => new Date().toISOString();

  let bytes, video;
  try {
    if (!post.publishAt) throw new Error("publishAt is missing");
    video = buildVideo(post, now);
    bytes = await deps.getVideo(post.video);
    const duplicate = await deps.findDuplicate(post, bytes);
    if (duplicate) throw new Error(duplicate);
  } catch (e) {
    return { post, outcome: `not uploaded: ${e.message}`, error: true };
  }
  if (post.dryRun) return { post, outcome: `dry run passed (${bytes.length} bytes, goes public ${video.status.publishAt})` };

  post = { ...post, youtube: { state: "started", at: stamp() } };
  await deps.save(post); // if this throws, nothing is uploaded
  try {
    const result = await deps.upload(bytes, video);
    post = { ...post, youtube: { state: "done", at: stamp(), ...result, publishAt: video.status.publishAt } };
  } catch (e) {
    post = { ...post, youtube: { state: e instanceof UncertainUploadError ? "check" : "failed", at: stamp(), error: e.message } };
  }
  await deps.save(post);
  const y = post.youtube;
  return { post, outcome: y.state === "done" ? `uploaded ${y.url}, goes public ${y.publishAt}` : `${y.state}: ${y.error}`, error: y.state !== "done" };
}
