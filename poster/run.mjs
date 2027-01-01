// Uploads every approved post in poster/posts. Messages go out as GitHub notices; keys are never printed.
import { execFileSync } from "node:child_process";
import { readdir, readFile, writeFile } from "node:fs/promises";
import { getReleaseVideo } from "./github.mjs";
import { runPost } from "./queue.mjs";
import { getAccessToken, getMyChannel, uploadVideo } from "./youtube.mjs";

const EXPECTED_CHANNEL = "UCriLPumrJtSw6AOw4U4j5eQ";
const dir = new URL("./posts/", import.meta.url);
const env = process.env;
const say = (kind, text) => console.log(`::${kind}::${String(text).replace(/%/g, "%25").replace(/\r?\n/g, "%0A")}`);
const git = (...args) => execFileSync("git", args, { stdio: ["ignore", "ignore", "inherit"] });

function store(name) {
  git("add", "poster/posts/" + name);
  git("-c", "user.name=poster", "-c", "user.email=poster@users.noreply.github.com", "commit", "-m", `Poster: update ${name}`);
  git("pull", "--rebase");
  git("push");
}

try {
  const token = await getAccessToken({ clientId: env.YT_CLIENT_ID, clientSecret: env.YT_CLIENT_SECRET, refreshToken: env.YT_REFRESH_TOKEN });
  const channel = await getMyChannel(token);
  if (channel.id !== EXPECTED_CHANNEL) throw new Error(`Signed in to the wrong channel: ${channel.title}`);

  for (const name of (await readdir(dir)).filter((f) => f.endsWith(".json")).sort()) {
    const post = JSON.parse(await readFile(new URL(name, dir), "utf8"));
    const { outcome, error } = await runPost(post, {
      getVideo: (v) => getReleaseVideo(v, { repo: env.GITHUB_REPOSITORY, token: env.GITHUB_TOKEN }),
      upload: (bytes, video) => uploadVideo(token, bytes, video),
      save: async (p) => {
        await writeFile(new URL(name, dir), JSON.stringify(p, null, 2) + "\n");
        store(name);
      },
    });
    say(error ? "error" : "notice", `${name}: ${outcome}`);
    if (error) process.exitCode = 1;
  }
} catch (e) {
  say("error", e.message);
  process.exitCode = 1;
}
