# Game Developer Portfolio

A static portfolio site for my Unity, Unreal Engine 5 and Blender work. It uses plain HTML, CSS and JS, needs no build step, and is hosted free on GitHub Pages.

## Edit the content
Everything lives in **`js/data.js`**:

| What | Where |
|---|---|
| Name, tagline, email, LinkedIn, itch.io, résumé | `PROFILE` |
| Games (text, tech, links, screenshots, video, play link, course, key files) | `GAMES` |
| Blender renders | `ART` |
| Achievements | `ACHIEVEMENTS` |
| Skills / courses | `SKILLS`, `COURSES` |

Empty fields (`""`) are simply hidden on the site. The comment above `GAMES` lists the optional per-game fields
(`course`, `version`, `mediaKind`, `code`, `codeNote`). Key-file paths in `code` are linked on the repo's `main` branch,
so check they exist there (`git ls-tree -r --name-only origin/main`).

## Share a filtered view
`…/#unreal` and `…/#unity` open the site with the games filtered to that engine; `…/#game/<id>` opens one project.

## Add screenshots & video to a game
1. Open the project in Unity/Unreal, press Play, and capture 3–5 screenshots at 1920×1080
   (Unity: `Game` view → maximize, or use the Recorder package; Unreal: `HighResShot 1` console command).
2. Save them as `assets/screenshots/<game-id>/1.jpg`, `2.jpg`… (compress to JPG/WebP under ~300 KB).
3. In `js/data.js` set, e.g.:
   ```js
   screenshots: ["assets/screenshots/royalrun/1.jpg", "assets/screenshots/royalrun/2.jpg"],
   video: "https://youtu.be/XXXXXXXXXXX",   // optional, YouTube or an .mp4 path
   ```
   The first screenshot replaces the drawn cover art on the card.

## Make Unity games playable in the browser
1. Unity → `File > Build Profiles` → **Web** → *Switch Platform*.
2. Player Settings → Publishing Settings → **Compression Format: Disabled** (or Gzip + "Decompression Fallback" on).
3. Build. Upload the zipped build folder to **itch.io** as an HTML project ("This file will be played in the browser").
4. Paste the itch.io page link into the game's `play` field. A **▶ Play** button appears.

Unreal 5 has no web export, so link a Windows build on itch.io or a gameplay video instead.

## Publish on GitHub Pages
1. Repo → **Settings → General → Danger Zone → Change visibility → Public**
   (Pages on private repos needs a paid GitHub plan).
2. **Settings → Pages → Source: Deploy from a branch → `main` / `(root)`** → Save.
3. After about a minute the site is live at `https://raunakprojectrepose.github.io/`.

## Run locally
```bash
python3 -m http.server 8000
```
Then open http://localhost:8000.

## Structure
```
index.html          page layout
css/style.css       styles (dark game-studio theme)
js/data.js          ← all content
js/main.js          rendering, filters, modal, starfield
assets/covers/      drawn SVG cover art per game
assets/screenshots/ your gameplay captures
assets/blender/     your Blender renders
assets/resume/      your résumé PDF
```
