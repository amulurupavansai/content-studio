// node post.mjs list                 what is on the channel, scheduled videos included
// node post.mjs preview POST.json    every check, no upload
// node post.mjs upload POST.json     uploads if the post says "approved": true, then sets its cover
// node post.mjs cover POST.json      sets the cover of a video that is already uploaded
import { createHash } from "node:crypto";
import { readdir, readFile, rename, writeFile } from "node:fs/promises";
import { basename, dirname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { CHANNEL_ID, readKeys } from "./keys.mjs";
import { runPost } from "./queue.mjs";
import { getAccessToken, getMyChannel, listMyVideos, setCover, uploadVideo } from "./youtube.mjs";

// Hashtags, emoji and punctuation are often changed by hand, so they do not count.
const plain = (title) => title.toLowerCase().replace(/#[\p{L}\p{N}_]+/gu, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim();

export function duplicateReason(post, sha256, channelVideos, otherPosts) {
  const same = channelVideos.find((v) => plain(v.title) === plain(post.title));
  if (same) return `the channel already has this title (${same.id}, ${same.privacy})`;
  const other = otherPosts.find((p) => p.sha256 === sha256);
  if (other) return `this video file was already used by ${other.name}`;
}

async function otherPosts(file) {
  const posts = [];
  for (const name of await readdir(dirname(file))) {
    if (!name.endsWith(".json") || name === basename(file)) continue;
    const { youtube } = JSON.parse(await readFile(join(dirname(file), name), "utf8"));
    if (youtube?.sha256) posts.push({ name, sha256: youtube.sha256 });
  }
  return posts;
}

async function main([command, path]) {
  if (!["list", "preview", "upload", "cover"].includes(command) || (command !== "list" && !path)) throw new Error("Use: list, or preview, upload or cover with a POST.json");
  const token = await getAccessToken(await readKeys());
  const channel = await getMyChannel(token);
  if (channel.id !== CHANNEL_ID) throw new Error(`Signed in to the wrong channel: ${channel.title}`);
  const videos = await listMyVideos(token);
  if (command === "list") {
    for (const v of videos) console.log([v.id, v.publishAt ? `goes public ${v.publishAt}` : v.privacy, `${v.views} views`, v.title].join(" | "));
    return;
  }

  const file = resolve(path);
  const post = JSON.parse(await readFile(file, "utf8"));
  const cover = post.cover && (await readFile(resolve(dirname(file), post.cover))); // a missing cover stops here, before any upload
  const addCover = async (id) => {
    await setCover(token, id, cover);
    console.log(`${basename(file)}: cover set on ${id}`);
  };
  if (command === "cover") {
    if (!cover || !post.youtube?.id) throw new Error("This post has no cover file or has not been uploaded");
    return addCover(post.youtube.id);
  }
  let sha256;
  const { post: after, outcome, error } = await runPost(command === "preview" ? { ...post, approved: true, dryRun: true } : post, {
    getVideo: (name) => readFile(resolve(dirname(file), name)),
    findDuplicate: async (p, bytes) => {
      sha256 = createHash("sha256").update(bytes).digest("hex");
      return duplicateReason(p, sha256, videos, await otherPosts(file));
    },
    upload: (bytes, video) => uploadVideo(token, bytes, video),
    save: async (p) => {
      await writeFile(file + ".tmp", JSON.stringify({ ...p, youtube: { ...p.youtube, sha256 } }, null, 2) + "\n");
      await rename(file + ".tmp", file);
    },
  });
  console.log(`${basename(file)}: ${outcome}`);
  if (error) process.exitCode = 1;
  else if (command === "upload" && cover && after.youtube?.state === "done" && post.youtube?.state !== "done") await addCover(after.youtube.id);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2)).catch((e) => {
    console.error(`Stopped: ${e.message}`);
    process.exitCode = 1;
  });
}
