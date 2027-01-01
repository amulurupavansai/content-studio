// The keys live in the owner's home folder, never in a project folder.
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";

const folder = join(homedir(), ".content-studio-poster");
export const keysFile = join(folder, "keys.json");
export const CHANNEL_ID = "UCriLPumrJtSw6AOw4U4j5eQ";

export async function readKeys() {
  try {
    return JSON.parse(await readFile(keysFile, "utf8"));
  } catch {
    throw new Error("Not signed in yet. Run login.mjs first.");
  }
}
export async function saveKeys(keys) {
  await mkdir(folder, { recursive: true, mode: 0o700 });
  await writeFile(keysFile, JSON.stringify(keys), { mode: 0o600 });
}
