// Runs what poster/request.json asks for. Messages go out as GitHub notices; keys are never printed.
import { readFile } from "node:fs/promises";
import { buildVideo, getAccessToken, getMyChannel, uploadVideo } from "./youtube.mjs";

const EXPECTED_CHANNEL = "UCriLPumrJtSw6AOw4U4j5eQ";
const say = (kind, text) => console.log(`::${kind}::${String(text).replace(/%/g, "%25").replace(/\r?\n/g, "%0A")}`);

try {
  const request = JSON.parse(await readFile(new URL("./request.json", import.meta.url), "utf8"));
  const env = process.env;
  const token = await getAccessToken({
    clientId: env.YT_CLIENT_ID,
    clientSecret: env.YT_CLIENT_SECRET,
    refreshToken: env.YT_REFRESH_TOKEN,
  });
  const channel = await getMyChannel(token);
  if (channel.id !== EXPECTED_CHANNEL) throw new Error(`Signed in to the wrong channel: ${channel.title}`);
  say("notice", `Connected to YouTube channel ${channel.title}`);

  if (request.action === "test-upload") {
    const bytes = await readFile(new URL("./test/clip.mp4", import.meta.url));
    const video = buildVideo({ title: "Poster test (private)", description: "Test upload. Safe to delete.", ai: false });
    const result = await uploadVideo(token, bytes, video);
    say("notice", `Uploaded ${result.url} as ${result.privacy}`);
  } else if (request.action !== "check") {
    throw new Error(`Unknown action: ${request.action}`);
  }
} catch (e) {
  say("error", e.message);
  process.exitCode = 1;
}
