// One-time sign-in, run by the owner in their own terminal: node login.mjs CLIENT_ID
import { spawn } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { createServer } from "node:http";
import { createInterface } from "node:readline";
import { Writable } from "node:stream";
import { CHANNEL_ID, keysFile, saveKeys } from "./keys.mjs";
import { getMyChannel } from "./youtube.mjs";

const REDIRECT = "http://127.0.0.1:8765";
const SCOPES = ["youtube.upload", "youtube.readonly", "yt-analytics.readonly"].map((s) => `https://www.googleapis.com/auth/${s}`);

function askHidden(question) {
  process.stdout.write(question);
  const silent = new Writable({ write: (_c, _e, done) => done() });
  const rl = createInterface({ input: process.stdin, output: silent, terminal: true });
  return new Promise((resolve) => rl.question("", (answer) => { rl.close(); process.stdout.write("\n"); resolve(answer.trim()); }));
}

function waitForCode(state) {
  return new Promise((resolve, reject) => {
    const server = createServer((req, res) => {
      const q = new URL(req.url, REDIRECT).searchParams;
      if (!q.has("code") && !q.has("error")) return res.writeHead(404).end();
      const ok = q.get("state") === state && q.has("code");
      res.writeHead(200, { "Content-Type": "text/plain", Connection: "close" }).end(ok ? "Done. You can close this tab." : "Sign-in failed. Look at the terminal.");
      server.close();
      ok ? resolve(q.get("code")) : reject(new Error(`Google said: ${q.get("error") ?? "the reply did not match"}`));
    });
    server.on("error", reject).listen(8765, "127.0.0.1");
    setTimeout(() => { server.close(); reject(new Error("No answer within 10 minutes")); }, 600_000).unref();
  });
}

try {
  const clientId = process.argv[2];
  if (!clientId?.endsWith(".apps.googleusercontent.com")) throw new Error("Usage: node login.mjs CLIENT_ID");
  const clientSecret = await askHidden("Paste your Client secret and press Enter (nothing will show): ");
  if (!clientSecret) throw new Error("No secret was pasted");

  const state = randomBytes(16).toString("hex");
  const verifier = randomBytes(32).toString("base64url");
  const url = "https://accounts.google.com/o/oauth2/v2/auth?" + new URLSearchParams({
    client_id: clientId, redirect_uri: REDIRECT, response_type: "code", scope: SCOPES.join(" "), access_type: "offline", prompt: "consent",
    state, code_challenge: createHash("sha256").update(verifier).digest("base64url"), code_challenge_method: "S256",
  });
  const waiting = waitForCode(state);
  console.log(`Opening your browser. If it does not open, use this link:\n${url}\n`);
  if (process.platform === "win32") spawn("rundll32", ["url.dll,FileProtocolHandler", url], { detached: true, stdio: "ignore" }).on("error", () => {}).unref();
  const code = await waiting;

  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    body: new URLSearchParams({ client_id: clientId, client_secret: clientSecret, code, code_verifier: verifier, redirect_uri: REDIRECT, grant_type: "authorization_code" }),
  });
  const body = await res.json();
  if (!res.ok) throw new Error(`Google refused (${body.error}): ${body.error_description ?? ""}`);
  if (!body.refresh_token) throw new Error("Google gave no lasting key");
  const channel = await getMyChannel(body.access_token);
  if (channel.id !== CHANNEL_ID) throw new Error(`That is the channel "${channel.title}", not Hallucination Station. Run this again and choose the right one.`);
  await saveKeys({ clientId, clientSecret, refreshToken: body.refresh_token });
  console.log(`Signed in to ${channel.title}. Keys saved in ${keysFile}`);
} catch (e) {
  console.error(`Not signed in: ${e.message}`);
  process.exitCode = 1;
}
