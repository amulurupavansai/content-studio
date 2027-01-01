# Channel poster: design

## Status
**Changed by the owner on 2 January 2027:** the uploader runs on the owner's PC instead of GitHub, and a `post-video` skill drives it. Instagram is on hold.
- `poster/post.mjs` lists the channel, previews a post and uploads it with its publish time. YouTube does the scheduling, so the PC is needed only during the upload.
- `poster/login.mjs` is a one-time sign-in. The keys stay in the owner's home folder on the PC.
- A post is refused if its title is already on the channel or its file was already used.
The rules on approval and on never posting twice still hold. The GitHub parts below are the earlier plan, kept for when Instagram returns.

## Why
Post finished videos to the owner's YouTube channel and Instagram account, and read their numbers, without a paid scheduling service. The owner does the account set-up once; after that they only say yes or no to each post.

## Goals
- Upload a Short to YouTube with its publish time set.
- Publish the same file as an Instagram Reel when it is due.
- Never post without the owner's yes, and never post the same video twice.
- Save the post links, and daily views, likes and comments.

## Not in scope
A dashboard, other platforms, other people's accounts, replying to comments.

## Approaches
1. **GitHub Actions robot (picked by the owner).** Free on this public repository and runs with the laptop off. Scheduled runs can start some minutes late.
2. **Script on the laptop.** Simplest, but nothing posts while the laptop sleeps.
3. **Hosted website with a dashboard.** Nicer to click, but much more to build and maintain.

## How it works
- **Code:** `poster/`, plain Node 22 with no extra packages. One small module each for YouTube, Instagram, the queue and the numbers.
- **Queue:** one JSON file per post on a separate `posting-queue` branch: video name, title, description, caption, publish time, AI label, `approved`, and a result per platform.
- **Videos:** files attached to a GitHub release. Instagram fetches the file from that public link.
- **Robot:** `.github/workflows/poster.yml`, run about every 15 minutes and by hand, one run at a time. Scheduled workflows run only from the default branch, so this must be merged to `main` before it works.
- **YouTube:** uploaded as private with `publishAt`, so YouTube itself publishes on time.
- **Instagram:** create a Reel container, wait until it is ready, publish. Done when the post is due.

## Rules
- A post with `approved` not set to true is skipped. It is set only after the owner says yes to that post.
- Before calling a platform the robot saves "started". If a later run finds "started" with no result, it does not retry: it reports the post for a person to check. This is what prevents doubles.
- Each platform succeeds or fails on its own. Errors are saved with the post, never with a key in them.
- The workflow never runs on pull requests, so outside contributors cannot reach the keys.

## Keys
Kept only in GitHub Actions secrets: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_ACCESS_TOKEN`.
- The Google app is **External** and **In production**, unverified, used only by the owner. Left in Testing, its key would expire every 7 days.
- The Instagram key lasts 60 days and can be refreshed. First version: the robot opens a reminder issue before it expires.

## To prove by testing
- Done 2027-01-02 IST: the key opens the right channel and a private test video uploaded.
- Instagram accepts a GitHub release link, which redirects.
- Which Reel numbers Instagram gives this kind of app.

## Known limits
- The repository is public, so a video can be seen there before it is posted. Add it close to its posting time if that matters.
- Saving results must not rebuild the website each time: turn off Vercel deployments for the `posting-queue` branch.

## Build order
1. YouTube upload, tested with one private video.
2. Instagram, tested with one real Reel chosen by the owner.
3. Queue, approval and schedule.
4. Daily numbers.

The code is tested against fake platform replies first. The current posting tool stays in use until step 2 has passed.
