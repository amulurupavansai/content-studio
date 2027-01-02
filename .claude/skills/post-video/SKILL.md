---
name: post-video
description: Post or schedule a finished video on the owner's YouTube channel (Hallucination Station), or show what is uploaded and scheduled there. Use for "post the next video", "schedule this on YouTube", "what is scheduled", "how are my videos doing".
---

# Post a video to YouTube

The uploader runs on the owner's Windows PC, in `D:\Claude\poster` (source: `poster/` in the content-studio repository). From a cloud session, connect to the PC's `Claude` folder first. Instagram is not covered yet.

1. **See what is there.** `node D:/Claude/poster/post.mjs list` shows every video on the channel with its views, and when scheduled ones go public. Finished videos are in `D:\Claude\Videos to post`, each series with a `what-to-paste.txt` that holds its titles and descriptions.
2. **Pick the next one.** Skip anything already listed. Keep parts of a series in order.
3. **Write the post file** `D:\Claude\poster\posts\<video-name>.json`:
   ```json
   {
     "video": "D:/Claude/Videos to post/quiet-one/quiet-one-part-1.mp4",
     "cover": "D:/Claude/Videos to post/quiet-one/covers/cover-part-1.jpg",
     "title": "at most 100 characters",
     "description": "text with hashtags",
     "publishAt": "2027-01-03T19:00:00+05:30",
     "ai": true,
     "approved": false
   }
   ```
   Times are India time (`+05:30`). Use 7:30 PM by default, and 12:30 PM for a second video the same day; never late at night. Basis, 2 January 2027: all recorded viewers were in India, both videos that passed 700 views went up around 12:15 to 12:40 PM, and the strongest niche hits clustered at 7:30 to 9:30 PM. It is a small sample, so check again once there are more videos. `ai` is YouTube's altered or synthetic content label.
4. **Preview.** `node D:/Claude/poster/post.mjs preview <post file>` runs every check and uploads nothing.
5. **Ask.** Show the owner the video name, title, description, date and time. Set `"approved": true` only after the owner says yes to that post in this conversation. If anything in it changes afterwards, ask again.
6. **Upload.** `node D:/Claude/poster/post.mjs upload <post file>`, with a 10-minute limit. YouTube makes the video public at the set time; the PC can be off by then.
7. **Confirm** with `list` and give the owner the link and time. The cover is set right after the upload; if that step fails, run `post.mjs cover <post file>` and never upload again. Playlists are set by hand in YouTube Studio.

## When something goes wrong
- **State `started` or `check`:** the upload may have gone through. Run `list` and tell the owner what is there. Never upload again or clear the state before that.
- **State `failed`:** YouTube refused it. Fix the cause, remove the `youtube` part of the post file, and ask before trying again.
- **"Not signed in" or `invalid_grant`:** the owner runs `login.mjs` in their own terminal.
- Never open, print or copy `keys.json`, and never ask for a key in chat.
