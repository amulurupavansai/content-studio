// YouTube Data API v3: sign in, check the channel, upload one video.
const TOKEN_URL = "https://oauth2.googleapis.com/token";
const API = "https://www.googleapis.com/youtube/v3";
const UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos";

/** An upload that may have reached YouTube. Never retry it without looking at the channel first. */
export class UncertainUploadError extends Error {}

async function readError(res) {
  const text = await res.text();
  try {
    const body = JSON.parse(text);
    if (typeof body.error === "string") return [body.error, body.error_description].filter(Boolean).join(": ");
    if (body.error) return [body.error.errors?.[0]?.reason, body.error.message].filter(Boolean).join(": ");
  } catch {}
  return text.slice(0, 200);
}

export async function getAccessToken({ clientId, clientSecret, refreshToken }, fetchFn = fetch) {
  for (const [name, value] of Object.entries({ clientId, clientSecret, refreshToken })) {
    if (!value?.trim()) throw new Error(`Missing key ${name}; run login.mjs`);
  }
  const res = await fetchFn(TOKEN_URL, {
    method: "POST",
    body: new URLSearchParams({
      client_id: clientId.trim(),
      client_secret: clientSecret.trim(),
      refresh_token: refreshToken.trim(),
      grant_type: "refresh_token",
    }),
  });
  if (!res.ok) throw new Error(`Google sign-in failed (${res.status}): ${await readError(res)}`);
  return (await res.json()).access_token;
}

export async function getMyChannel(token, fetchFn = fetch) {
  const res = await fetchFn(`${API}/channels?part=snippet&mine=true`, { headers: { Authorization: `Bearer ${token}` } });
  if (!res.ok) throw new Error(`Channel check failed (${res.status}): ${await readError(res)}`);
  const channel = (await res.json()).items?.[0];
  if (!channel) throw new Error("This Google sign-in has no YouTube channel");
  return { id: channel.id, title: channel.snippet.title };
}

/** Every video on the channel, newest first, including private and scheduled ones. */
export async function listMyVideos(token, fetchFn = fetch) {
  const get = async (path) => {
    const res = await fetchFn(`${API}/${path}`, { headers: { Authorization: `Bearer ${token}` } });
    if (!res.ok) throw new Error(`Could not list the channel (${res.status}): ${await readError(res)}`);
    return res.json();
  };
  const uploads = (await get("channels?part=contentDetails&mine=true")).items?.[0]?.contentDetails.relatedPlaylists.uploads;
  if (!uploads) throw new Error("Could not find the channel's uploads");
  const videos = [];
  let page = "";
  do {
    const list = await get(`playlistItems?part=contentDetails&maxResults=50&playlistId=${uploads}${page && `&pageToken=${page}`}`);
    const ids = list.items.map((i) => i.contentDetails.videoId).join(",");
    if (ids) {
      for (const v of (await get(`videos?part=snippet,status,statistics&id=${ids}`)).items) {
        videos.push({ id: v.id, title: v.snippet.title, privacy: v.status.privacyStatus, publishAt: v.status.publishAt, views: Number(v.statistics?.viewCount ?? 0) });
      }
    }
    page = list.nextPageToken ?? "";
  } while (page);
  return videos;
}

/** Sets a JPEG cover. YouTube may ignore it on a Short that is still processing, so this waits first. */
export async function setCover(token, videoId, bytes, { fetchFn = fetch, wait = (ms) => new Promise((r) => setTimeout(r, ms)), tries = 20 } = {}) {
  const headers = { Authorization: `Bearer ${token}` };
  for (let i = 0; ; i++) {
    const res = await fetchFn(`${API}/videos?part=processingDetails&id=${videoId}`, { headers });
    if (!res.ok) throw new Error(`Could not check the video (${res.status}): ${await readError(res)}`);
    const status = (await res.json()).items?.[0]?.processingDetails?.processingStatus;
    if (status === "succeeded") break;
    if (!status || status === "failed" || status === "terminated") throw new Error(`The video is not ready for a cover (${status ?? "not found"})`);
    if (i + 1 >= tries) throw new Error("YouTube is still processing the video; run the cover command later");
    await wait(15_000);
  }
  const res = await fetchFn(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${videoId}`, {
    method: "POST",
    headers: { ...headers, "Content-Type": "image/jpeg" },
    body: bytes,
  });
  if (!res.ok) throw new Error(`YouTube refused the cover (${res.status}): ${await readError(res)}`);
}

export function buildVideo({ title, description = "", publishAt, privacy = "private", ai = true }, now = Date.now()) {
  if (!title?.trim()) throw new Error("A title is required");
  if (title.length > 100) throw new Error(`Title is ${title.length} characters; YouTube allows 100`);
  if (/[<>]/.test(title + description)) throw new Error("YouTube does not allow < or > in a title or description");
  const status = { privacyStatus: privacy, selfDeclaredMadeForKids: false, containsSyntheticMedia: ai };
  if (publishAt) {
    const when = Date.parse(publishAt);
    if (Number.isNaN(when)) throw new Error(`Not a valid time: ${publishAt}`);
    if (when <= now) throw new Error("publishAt is in the past; YouTube would publish at once");
    status.privacyStatus = "private"; // required by YouTube for scheduled videos
    status.publishAt = new Date(when).toISOString();
  }
  return { snippet: { title, description, categoryId: "1" }, status };
}

export async function uploadVideo(token, bytes, video, fetchFn = fetch) {
  const start = await fetchFn(`${UPLOAD}?uploadType=resumable&part=snippet,status`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json; charset=UTF-8",
      "X-Upload-Content-Type": "video/mp4",
      "X-Upload-Content-Length": String(bytes.length),
    },
    body: JSON.stringify(video),
  });
  if (!start.ok) throw new Error(`YouTube refused the upload (${start.status}): ${await readError(start)}`);
  const location = start.headers.get("location");
  if (!location) throw new Error("YouTube gave no upload address");

  let res;
  try {
    res = await fetchFn(location, { method: "PUT", headers: { "Content-Type": "video/mp4" }, body: bytes });
  } catch (e) {
    throw new UncertainUploadError(`Connection lost during upload: ${e.message}`);
  }
  if (res.status >= 500) throw new UncertainUploadError(`YouTube error during upload (${res.status})`);
  if (!res.ok) throw new Error(`Upload failed (${res.status}): ${await readError(res)}`);
  const body = await res.json();
  return { id: body.id, url: `https://www.youtube.com/shorts/${body.id}`, privacy: body.status?.privacyStatus };
}
