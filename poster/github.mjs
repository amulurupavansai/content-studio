// Videos wait as files on an unpublished (draft) GitHub release named "videos", which only the owner can see.
export async function getReleaseVideo(name, { repo, token }, fetchFn = fetch) {
  const headers = { Authorization: `Bearer ${token}`, Accept: "application/vnd.github+json" };
  const res = await fetchFn(`https://api.github.com/repos/${repo}/releases?per_page=100`, { headers });
  if (!res.ok) throw new Error(`Could not list the videos (${res.status})`);
  const release = (await res.json()).find((r) => r.draft && r.name === "videos");
  if (!release) throw new Error('There is no draft release named "videos"');
  const asset = release.assets.find((a) => a.name === name);
  if (!asset) throw new Error(`No video named ${name} on the release`);
  const file = await fetchFn(asset.url, { headers: { ...headers, Accept: "application/octet-stream" } });
  if (!file.ok) throw new Error(`Could not download ${name} (${file.status})`);
  const bytes = Buffer.from(await file.arrayBuffer());
  if (bytes.length !== asset.size) throw new Error(`${name} arrived incomplete`);
  return bytes;
}
