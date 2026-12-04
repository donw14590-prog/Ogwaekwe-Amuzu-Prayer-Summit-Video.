# OGWAEKWE AMUZU PRAYER SUMMIT 2026 — Video Renderer

This repository builds two MP4 announcement videos from the supplied flyer:
- `vertical.mp4` (9:16, 1080×1920)
- `landscape.mp4` (16:9, 1920×1080)

It creates animated title cards with camera motion, generates a neural male English voice-over with Edge TTS, and uses the original flyer as the factual source.

## Run it on GitHub from a phone

1. Create a **new public or private repository** named `Ogwaekwe-Amuzu-Prayer-Summit-Video`.
2. Upload the contents of this ZIP into the repository (keep the `.github` folder).
3. Open **Actions** → **Build Prayer Summit Videos** → **Run workflow**.
4. Wait for the workflow to finish. Open the completed run and download the artifact named `ogwaekwe-amuzu-videos`.
5. Extract the artifact. It contains both MP4s.

## Voice and music
- Default voice: `en-NG-AbeoNeural` if available, otherwise `en-US-GuyNeural`.
- The workflow tries the Nigerian voice first and falls back automatically.
- Add a licensed gospel instrumental as `assets/music.mp3` if you want music under the narration. If no music file is supplied, the video renders with voice-over only.
- Do not use copyrighted music unless you have permission.

## Event details
The script uses the flyer wording:
- 27th–29th December 2026
- Ogwaekwe Town Hall, Amuzu
- Theme: Operation Taking Over the Community Gate
- Day 1: Understanding the meaning of the community gate — Ruth 4:1–11 (Ps 24:7)
- Day 2: The gate as a place of authority and influence — Proverbs 31:23
- Day 3: Operation taking over the community gate — Proverbs 11:10 (Genesis 18:19)

The flyer displays `5pm Daily` and `7pm Till dawn` on Day 3. Check those exact time labels on the final flyer scene before publishing.

## Important
This is an automated motion-graphics video renderer, not a live-action AI film generator. It creates moving cinematic title cards, animated pans/zooms, and spoken narration. It does not invent footage of a real event or people.
