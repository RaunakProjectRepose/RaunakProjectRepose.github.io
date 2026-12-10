# Game Developer Portfolio

A static portfolio site for my Unity, Unreal Engine 5 and Blender work. It is plain HTML, CSS and JS with no build step, hosted free on GitHub Pages.

## Edit the content
Almost everything lives in **`js/data.js`**; the page is drawn from it by `js/main.js`.

| What | Where |
|---|---|
| Name, tagline, hero typer words (and `typerSpoken`, the sentence screen readers hear instead), badge, availability, links, CVs (with their `size`), About text | `PROFILE` |
| Games: text, tech, links, screenshots, video, play link, course, key files | `GAMES` |
| Blender renders (with `alt`: what each picture shows) | `ART` |
| Achievements | `ACHIEVEMENTS` |
| Skills, and the courses shown in the Courses section (the quest log) | `SKILLS`, `COURSES` |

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
| `screenshots`, `thumb`, `mediaKind` | Images (`{ src, alt }`), and how they were made: see below. |
| `play`, `playKind`, `video` | Play link (`playKind: "download"` for a Windows build), and a YouTube link or `.mp4`/`.webm` path. |
| `accent`, `cover` | The project window's colour (cards use the engine colours: Unity silver, Unreal violet), and the drawn SVG used when there are no images. |
| `focus` | Featured game only, optional: the part of its card image the wide banner keeps, as a CSS `object-position` (e.g. `"50% 75%"`). |

## Share a filtered view
`…/#unreal` and `…/#unity` open the site with the games filtered to that engine; `…/#game/<id>` opens one project.
The browser's Back button closes an open project, and its "Copy link" button copies that `…/#game/<id>` address.
Ids match in any letter case; an old or mistyped `#game/<id>` lands on the projects with a short "not found" note.

## Add screenshots and video to a game
Several games currently show Blender renders or key art, and their alt text says so. Keep it that way: every image must say truthfully how it was made (the images carry no on-screen label).
Each project window shows its images as a row of pictures with no heading or caption; the first one is also its top picture and its card image (unless `thumb` names another one).

1. Capture 3–5 shots at 1920×1080 (Unity: maximise the Game view or use the Recorder package, or `tools/unity/PortfolioCapture.cs`;
   Unreal: `HighResShot 1920x1080` in the console). `tools/CAPTURE_PLAN.md` has a step-by-step plan.
2. Save them as JPG (quality ~85, under ~400 KB) in `assets/screenshots/<folder>/` with **new** names, e.g. `capture-1.jpg`, `capture-2.jpg`.
   Never overwrite the existing renders (`1.jpg`, `keyart.jpg`, `world.jpg` …): their alt text describes how *they* were made.
3. In `js/data.js`, add the paths to the game's `screenshots` and say what they are. Either mark each new one:
   ```js
   screenshots: [{ src: "assets/screenshots/royalrun/capture-1.jpg", alt: "The King running down a lane towards a row of coins", kind: "In-game capture" }, …],
   ```
   or, if every image is now an in-game capture, set `mediaKind: "In-game capture"`.
   `alt` says only what the picture shows (look at it while you write it); the page adds the title, the image number and the kind,
   e.g. "Royal Run image 1: The King running … (In-game capture)".
   The first screenshot is the card image unless `thumb` names another one.
4. Run `python3 tools/make-thumbs.py` (needs Pillow) to make the small WebP copies the page actually loads
   (`thumb/<name>-640/720/960/1280.webp`, plus `-1920.webp` from sources at least 1920 px wide; the widths must match `THUMB_W` and `BIG_W`
   in `js/main.js`). The 1920 copy is only offered for the featured banner and the project window's top image, so keep a game's first
   screenshot 1920 px wide. Without the copies the page still works, using the full-size files.
5. Optional `video: "https://youtu.be/XXXXXXXXXXX"` adds a player to the project window and a "▶ Watch" button to the card.

New Blender renders go in `assets/art/` as `<name>-card.jpg` (card) plus `<name>.jpg` (full size); run the thumbs script for those too
(it makes `<name>-card.webp` and the phone-sized `<name>-card-540.webp`), and give the `ART` entry an `alt`.

## Update by hand
These copies of the data live in `index.html` and don't update themselves:
- `<head>`: the title, the meta description (keep it under 160 characters; it counts the course projects), the `og:`/`twitter:` text,
  `og:image` (`assets/og/wanderer-1200x630.jpg`, a 1200×630 crop of a Wanderer render) and the JSON-LD block (education, awards, profile links).
- The `<noscript>` block under the featured project: CV links and one repo link per game.
- No-JavaScript fallbacks the script overwrites: hero badge, tagline, logistics line, stat labels, the games-section lead, contact lead,
  and the `<noscript>` contact buttons and note in the Contact section.
- The Achievements lead ("Three Construct-a-thon wins in a row, a 2nd place at Script to Console…") and the CV lead
  ("…the headline, summary and project order are tuned to the engine…"): check them against `ACHIEVEMENTS` and the PDFs.
  They use `&nbsp;` before "·" and inside "June&nbsp;2027" so a line never starts with "·" or splits a date; the script does the same
  for text from `js/data.js`. Write apostrophes and quotes curly (’ “ ”) in visible text.
- The footer line ("Static HTML, CSS and JavaScript · hosted on GitHub Pages"); the STAGE CLEAR counts above it come from the data.
- The "3×" Construct-a-thon stat in the hero.
- The hero heading's hidden sentence (`data-bind="typerSpoken"`): keep it the same as `PROFILE.typerSpoken`.
- The CV sizes (`size: "49 KB"` in `PROFILE.resume`) whenever a PDF is replaced.
- Prose numbers in `js/data.js` that are not tokens, e.g. "an 18-day dev log" and the CV leads' "nine GameDev.tv course projects".
- Each game's `scope` counts ("14 C# scripts (about 500 lines)"): counted from the repo's `main` branch (C# files under
  `Assets/Scripts`, or the C++ files in `Source/` without Epic's copyright header, with `wc -l`). Recount after a big change.

## Keep it fast
- Images: always run `tools/make-thumbs.py` after adding one, and keep originals under ~400 KB.
- Only the opening hero is above the fold; everything else loads lazily. Don't add `loading="eager"` to cards.
- Phones and touch screens skip the per-frame image parallax, the sliding outline words and the bar's blur.
- No trackers or third-party scripts. The only outside request is Google Fonts, loaded without blocking the first paint.

## Theme: a game-engine editor
- Colours live at the top of `css/style.css`: graphite panels, **orange** for selection (focus rings, links, the main accent),
  **teal** for wires, green for "done", gold only for awards. Unity silver and Unreal violet stay the engine colours.
- The page grid and the hero grid share one step (32 px, stronger lines every 160 px). Project and CV cards show orange
  selection corners on hover or keyboard focus.
- The hero's node graph (`NODES` in `js/main.js`) is decoration about this page, not code from the projects. It only draws on
  screens 1280 px and wider, where it fits in the margins beside the text.

## Motion and accessibility
Reduced motion means the visitor's system setting **or** the page's own "Reduce motion" switch in the top bar. The switch is
remembered on that device (`localStorage`), applied before the first paint by the small script in `<head>`, and hidden when the
system already asks for reduced motion (it can only calm the page, never re-enable motion). Both feed the same `reduce` flag in
`js/main.js`; in `css/style.css` the `@media (prefers-reduced-motion: reduce)` block and the `:root[data-motion="reduce"]` rules
below it must stay in step.

| Effect | Starts | Ends | With reduced motion |
|---|---|---|---|
| Hero viewport: grid points lean toward the mouse (a slow ghost cursor on touch screens or when the mouse rests); on screens 1280 px and wider, pulses run along the node graph's wires | hero on screen (tab visible, no project open) | pauses off-screen | one still frame (also on Data Saver) |
| Typer | hero on screen | after one pass, on the first word | first word only |
| Caret, "open to work" pulse, scroll hint | page load | 5 blinks / 2 pulses / 2 cycles | still |
| Hero fade, featured tilt, quest-log fill (up to the last completed course; a node pings once when first lit) | scrolling | follows the scroll | off |
| Card image parallax, sliding outline words | scrolling (mouse screens ≥ 760 px) | follows the scroll | off |
| Card, achievement, build and skill entrances (staggered in reading order, outer columns from their side; gold and silver awards pop) | first time on screen | once | shown in place |
| Hero stats bump | first time on screen | once | still |
| Filter change: cards dealt back in | a filter button | 0.24 s | instant |
| 3D art sideways gallery | scrolling (≥ 760 × 520 px) | follows the scroll | a normal swipe row |
| Level-progress bar fill and its checkpoints (one per menu section) | scrolling | follows the scroll | **stays**: it only shows how far down you are |
| Progress runner and flag | scrolling / reaching the end | runner stops beside the flag with the scroll, flag waves 3 s | hidden |
| STAGE CLEAR pop in the footer | reaching the end | once | still |
| Hover lifts and zooms, ▸ SELECT nudge | mouse hover | 2 nudges | off (colour changes stay) |
| Pressed buttons, chips and cards | press | while pressed | colour only |
| Project window | open / close | 0.28 s in, 0.18 s out | instant |
| "PRESS START" blink, "keep scrolling" nudge | first time fully on screen | 4 blinks / 3 nudges | still |
| ↑ ↑ ↓ ↓ ← → ← → B A (the console says so) | the keys | a 1.2 s "compile" scan line down the screen, every hero wire fires + a 6 s message | the message only |
| Smooth scrolling | in-page links | jumps farther than 1.5 screens are instant | instant |

Test new effects with reduced motion on (DevTools → Rendering → Emulate `prefers-reduced-motion`, or the page's switch).
On screens 500 px tall or less (landscape phones, 300–400 % zoom) the top bar, and the switch in it, scroll away with the page on
purpose, so the bar never covers a third of the screen; the switch is back at the top of the page.

Release checks that don't need a device:
- Without JavaScript the menu links sit in the bar (no ☰), and Contact still has LinkedIn, GitHub and both CVs.
- Print preview (or "Save as PDF") shows every section on white paper, the 3D art two to a row, and the profile and source addresses.
  With a project open, only that project prints.
- Older browsers get plain fallbacks: `overflow-x: hidden` before `clip` (on `<html>` only), a plain colour line before every
  `color-mix()`, and `-webkit-` twins for `backdrop-filter`, `mask-image` and `user-select`. Keep them when editing those lines.

Keyboard checks before publishing:
- Tab from the top: skip link, name, Reduce motion, ☰ (narrow windows), menu links, hero buttons. Every stop shows an orange ring, also over images.
- Narrow window: ☰ opens the menu, Tab goes into it, Esc closes it and returns to ☰.
- "Unreal C++ projects" in the hero moves focus to the first Unreal project; a screen reader hears "Showing 3 of 8 …".
- Enter on a card opens the project with focus on its title; Tab stays inside; Esc closes it and focus returns to the card.
  A shared `#game/<id>` link: closing it focuses that project's card.
- "Skip the 3D art" stays on screen over the gallery and lands on Achievements.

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
favicon.svg, favicon.ico, apple-touch-icon.png   (the PNG and ICO come from tools/make-icons.py)
css/style.css           all styles; the scroll effects and the reduced-motion rules are at the end
js/data.js              ← all content
js/main.js              rendering, filters, project window, hero viewport, scroll effects
assets/covers/          drawn SVG cover art per game (used when a game has no images)
assets/screenshots/     per-game images; thumb/ holds the generated WebP copies
assets/art/             Blender renders (<name>-card.jpg + .webp for the gallery, <name>.jpg full size)
assets/og/              the share-card image
assets/resume/          the two CVs (Unity C# and Unreal C++)
tools/make-thumbs.py    makes the WebP copies
tools/make-icons.py     draws favicon.ico and apple-touch-icon.png (Pillow)
tools/blender-art/      the Blender scripts behind the renders
tools/unity/            the screenshot capture script for Unity projects
tools/CAPTURE_PLAN.md   step-by-step plan for in-engine captures
```
