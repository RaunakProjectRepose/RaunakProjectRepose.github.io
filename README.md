# Game Developer Portfolio

A static portfolio site for my Unity, Unreal Engine 5 and Blender work. It is plain HTML, CSS and JS with no build step, hosted free on GitHub Pages.

## Edit the content
Almost everything lives in **`js/data.js`**; the page is drawn from it by `js/main.js`.

| What | Where |
|---|---|
| Name, tagline, hero typer words, badge, availability, links, CVs, About text | `PROFILE` |
| Games: text, tech, links, screenshots, video, play link, course, key files | `GAMES` |
| Blender renders | `ART` |
| Achievements | `ACHIEVEMENTS` |
| Skills, and the courses shown in the Learning Journey | `SKILLS`, `COURSES` |

- Empty fields (`""`) and empty lists are hidden on the site. A missing field never blanks the page: the browser console
  shows a `[portfolio] data.js: …` warning instead, so open DevTools after an edit.
- `{games}` and `{courseGames}` in the About text and CV leads are filled in with the number of games (and of course games), in words.

### Game fields
The comment above `GAMES` in `js/data.js` is the reference; in short:

| Field | |
|---|---|
| `id` | **Required.** Also the share link `…/#game/<id>`, so don't rename it once shared. |
| `title`, `engine` | **Required.** `engine` is `"Unity"` or `"Unreal"`. |
| `dim`, `genre`, `blurb`, `repo` | Expected. `dim` (`"2D"`/`"3D"`) and `engine` drive the filter buttons. `repo: ""` hides the Source links. |
| `featured` | Exactly one game should have it: that game gets the big card above the grid (the first game is used if none has it). |
| `original` / `course` | `original: true` for your own projects; `course` is the exact `COURSES` title it was built in. The course badge, the provider name ("GameDev.tv") and the course's "Built:" line all come from it. |
| `version` | Exact engine version (`ProjectSettings/ProjectVersion.txt`, or the `.uproject` `EngineAssociation`). The card's engine tag ("UNITY 6 · C#", "UE 5.6 · C++") is built from it. |
| `features`, `tech`, `deepDive`, `scope`, `devlog` | What you built, shown on the card and in the project window. |
| `code`, `codeNote` | `[label, path]` key files, linked on the repo's `main` branch: check they exist (`git ls-tree -r --name-only origin/main`). |
| `screenshots`, `thumb`, `mediaKind`, `shotsNote` | Images, and how they were made: see below. |
| `play`, `playKind`, `video` | Play link (`playKind: "download"` for a Windows build), and a YouTube link or `.mp4`/`.webm` path. |
| `accent`, `cover` | Card colour, and the drawn SVG used when there are no images. |

## Share a filtered view
`…/#unreal` and `…/#unity` open the site with the games filtered to that engine; `…/#game/<id>` opens one project.
The browser's Back button closes an open project.

## Add screenshots and video to a game
Several games currently show Blender renders or key art, and their captions say so. Keep it that way: every image must say truthfully how it was made.

1. Capture 3–5 shots at 1920×1080 (Unity: maximise the Game view or use the Recorder package, or `tools/unity/PortfolioCapture.cs`;
   Unreal: `HighResShot 1920x1080` in the console). `tools/CAPTURE_PLAN.md` has a step-by-step plan.
2. Save them as JPG (quality ~85, under ~400 KB) in `assets/screenshots/<folder>/` with **new** names, e.g. `capture-1.jpg`, `capture-2.jpg`.
   Never overwrite the existing renders (`1.jpg`, `keyart.jpg`, `world.jpg` …): their captions describe how *they* were made.
3. In `js/data.js`, add the paths to the game's `screenshots` and say what they are. Either mark each new one:
   ```js
   screenshots: [{ src: "assets/screenshots/royalrun/capture-1.jpg", kind: "In-game capture" }, "assets/screenshots/royalrun/1.jpg"],
   ```
   or, if every image is now an in-game capture, set `mediaKind: "In-game capture"` and rewrite `shotsNote` to match.
   The first screenshot is the card image unless `thumb` names another one.
4. Run `python3 tools/make-thumbs.py` (needs Pillow) to make the small WebP copies the page actually loads
   (`thumb/<name>-640/960/1280.webp`). Without them the page still works, using the full-size files.
5. Optional `video: "https://youtu.be/XXXXXXXXXXX"` adds a player to the project window and a "▶ Watch" button to the card.

New Blender renders go in `assets/art/` as `<name>-card.jpg` (card) plus `<name>.jpg` (full size); run the thumbs script for those too.

## Update by hand
These copies of the data live in `index.html` and don't update themselves:
- `<head>`: the title, the meta description (keep it under 160 characters; it counts the course projects), the `og:`/`twitter:` text,
  `og:image` (`assets/og/wanderer-1200x630.jpg`, a 1200×630 crop of a Wanderer render) and the JSON-LD block (education, awards, profile links).
- The `<noscript>` block under the featured project: CV links and one repo link per game.
- No-JavaScript fallbacks the script overwrites: hero badge, tagline, logistics line, stat labels, the games-section lead, contact lead.
- The "3×" Construct-a-thon stat in the hero.
- Prose numbers in `js/data.js` that are not tokens, e.g. "an 18-day dev log" and the CV leads' "nine GameDev.tv course projects".

## Keep it fast
- Images: always run `tools/make-thumbs.py` after adding one, and keep originals under ~400 KB.
- Only the opening hero is above the fold; everything else loads lazily. Don't add `loading="eager"` to cards.
- Motion respects the visitor's "reduce motion" setting: the starfield draws once, the typer stops, and scroll effects turn off.
  Test new effects with it on (DevTools → Rendering → Emulate `prefers-reduced-motion`).
- No trackers or third-party scripts. The only outside request is Google Fonts.

## Make Unity games playable in the browser
1. Unity → `File > Build Profiles` → **Web** → *Switch Platform*.
2. Player Settings → Publishing Settings → **Compression Format: Disabled** (or Gzip + "Decompression Fallback" on).
3. Build. Upload the zipped build folder to **itch.io** as an HTML project ("This file will be played in the browser").
4. Paste the itch.io page link into the game's `play` field. A **▶ Play** button appears.

Unreal 5 has no web export, so link a Windows build on itch.io (`playKind: "download"`) or a gameplay video instead.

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
index.html              page layout, <head> metadata, no-JS fallbacks
404.html                "page not found" page (GitHub Pages serves it for any missing path)
robots.txt, sitemap.xml for search engines
favicon.svg, favicon.ico, apple-touch-icon.png
css/style.css           all styles; the scroll effects and the reduced-motion rules are at the end
js/data.js              ← all content
js/main.js              rendering, filters, project window, starfield, scroll effects
assets/covers/          drawn SVG cover art per game (used when a game has no images)
assets/screenshots/     per-game images; thumb/ holds the generated WebP copies
assets/art/             Blender renders (<name>-card.jpg + .webp for the gallery, <name>.jpg full size)
assets/og/              the share-card image
assets/resume/          the two CVs (Unity C# and Unreal C++)
tools/make-thumbs.py    makes the WebP copies
tools/blender-art/      the Blender scripts behind the renders
tools/unity/            the screenshot capture script for Unity projects
tools/CAPTURE_PLAN.md   step-by-step plan for in-engine captures
```
