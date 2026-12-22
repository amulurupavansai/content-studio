# Faceless channels: what works, what pays, which tools

Researched 22 December 2026. "Official" means read on the platform's own page. Vendor numbers are estimates.

## Rules that decide the strategy

| Topic | Finding | Source |
|---|---|---|
| Ad revenue | 1,000 subscribers plus 4,000 watch hours (12 months) or 10M Shorts views (90 days) | [Official](https://support.google.com/youtube/answer/72851?hl=en) |
| From 1 Feb 2027 | New channels need 8,000 watch hours or 20M Shorts views, plus 1,000 subscribers | [Official](https://support.google.com/youtube/answer/12843009?hl=en) |
| Early tier (fan funding, Shopping) | 500 subscribers plus 3,000 watch hours or 3M Shorts views | [Official](https://support.google.com/youtube/answer/12843009?hl=en) |
| Review time | Typically about 1 month | [Official](https://support.google.com/youtube/answer/72851?hl=en) |
| Payout | US$100 threshold for USD accounts | [Official](https://support.google.com/adsense/answer/1709871?hl=en) |
| Mass production | "We don't allow use of these tools to flood our platform with repetitive content"; channels can be terminated | [Official](https://support.google.com/youtube/answer/2801973?hl=en) |
| Copied content | Not monetisable without substantive changes, even with permission; can cost the whole channel its monetisation | [Official](https://support.google.com/youtube/answer/1311392?hl=en) |
| AI disclosure | Required for realistic altered or synthetic scenes; not for clearly unrealistic animation | [Official](https://support.google.com/youtube/answer/14328491?hl=en) |
| India IT Rules | AI content that looks real must be labelled, from 20 Feb 2026 (law-firm summaries; gazette text not read) | [Chambers](https://chambers.com/articles/who-must-label-ai-content-in-india-it-rules-2026) |

Enforcement: 16 AI channels with 35M subscribers and 4.7B views were removed in January 2026 ([TNW](https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage)). A Google research paper describes a system that terminated 130,000 channels in six months by spotting groups that share a template; it is not confirmed as YouTube's live system ([Fstoppers](https://fstoppers.com/artificial-intelligence/how-google-machine-terminated-130000-ai-slop-youtube-channels-six-months-903645)).

## What performs

| Channel or niche | Number | Format | Source |
|---|---|---|---|
| 5-Minute Crafts | 80.5M subscribers | Hands-only footage | [AWISEE](https://awisee.com/blog/successful-faceless-youtube-channels/) |
| BRIGHT SIDE | 44.5M | Animated explainers | AWISEE |
| Zack D. Films | 29.7M | Short 3D animation | AWISEE |
| Kurzgesagt | 25.8M | High-end animation | AWISEE |
| Bandar Apna Dost (India) | 2.07B views, Oct 2025 | AI monkey stories | [Kapwing](https://www.kapwing.com/blog/ai-slop-report-the-global-rise-of-low-quality-ai-videos/) |
| Hindi Nature & Animals | median 66,303 views per video (33 channels) | n/a | [TubeMind](https://tubemind.io/blog/faceless-youtube-channels), vendor estimate |
| Hindi Facts & Mystery | median about 35,000 to 38,000 | n/a | TubeMind |
| Hindi Health & Wellness | median 33,402 | n/a | TubeMind |
| Hindi Space & Science | median 11,677 | n/a | TubeMind |

No source had Telugu or Tamil data. TubeMind estimates net revenue of about $0.50 per 1,000 views for Hindi facts.

## Tools

| Job | Pick | Cost |
|---|---|---|
| 3D | Blender | Free |
| Motion graphics | Remotion plugin or HyperFrames | Free for individuals / Apache-2.0 |
| English voice | Kokoro | Free, Apache-2.0 |
| Hindi / Telugu voice | Google Cloud TTS (needs billing on) or Sarvam | First 1M characters a month free / Rs 100 free credit |
| Scheduling | Buffer connector | Free: 3 channels, 10 queued posts each |
| Topic research | vidIQ connector | Free: 150 credits a month, most lookups cost 5 |
| Payments, later | Razorpay connector | 2% plus GST on the fee |

Avoid: ElevenLabs free tier for monetised videos (non-commercial licence), edge-tts (no clear commercial licence), MoneyPrinterTurbo / MoneyPrinterV2 / ShortGPT (templated output, browser-profile automation, or abandoned), and any tool that wants account passwords or cookies.
