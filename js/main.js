(() => {
  "use strict";
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  // no-break spaces where a line break reads badly: "·" never starts a line, and "June 2027" or "49 KB" never split
  const MONTH_YEAR = /\b(Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)([a-z]*) (\d{4})\b/g;
  const tidy = (s = "") => String(s).replace(/ ·/g, " ·").replace(MONTH_YEAR, "$1$2 $3").replace(/(\d) (KB|MB)\b/g, "$1 $2");
  const esc = (s = "") => tidy(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const safeUrl = (u = "") => (/^\s*[a-z][\w+.-]*:/i.test(u) && !/^\s*(https?|mailto):/i.test(u) ? "#" : String(u));   // http(s), mailto and relative links only
  const url = u => esc(safeUrl(u));
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const list = v => (Array.isArray(v) ? v : v ? [v] : []);
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const setText = (sel, t) => { const el = $(sel); if (el) el.textContent = tidy(t); return el; };
  // each section renders inside part(): one bad entry in data.js logs an error instead of blanking everything below it
  const part = (name, fn) => { try { fn(); } catch (e) { console.error(`[portfolio] the ${name} section failed to render:`, e); } };
  const warn = msg => console.warn(`[portfolio] data.js: ${msg}`);
  const ext = 'target="_blank" rel="noopener"', extMe = 'target="_blank" rel="me noopener"';
  const vh = t => `<span class="vh">${esc(t)}</span>`;                    // read by screen readers, not shown
  const NEW_TAB = " (new tab)";
  // ↗ / ↓ and the other glyphs are decoration, not part of a name; ↗ links open a new tab, and screen readers are told so
  const arrow = c => `<span aria-hidden="true">${c}</span>${c === "↗" ? vh(NEW_TAB) : ""}`;
  const glyph = c => (c ? `<span aria-hidden="true">${c}</span> ` : "");   // ★ ▶ ⤓ ✓ ◔ before a label
  const label = (text, more = "", arr = "", icon = "") => `<span>${glyph(icon)}${esc(text)}${more ? vh(more) : ""}${arr ? " " + arrow(arr) : ""}</span>`;

  /* ---------- motion: the OS "reduce motion" setting or the page's own "Reduce motion" switch turn every effect off ---------- */
  const root = document.documentElement;
  const store = {   // localStorage can throw (blocked storage, private modes): the switch then lasts for this visit only
    get: k => { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: (k, v) => { try { if (v) localStorage.setItem(k, v); else localStorage.removeItem(k); } catch (e) { /* not saved */ } }
  };
  const reduceMQ = matchMedia("(prefers-reduced-motion: reduce)");
  let calm = store.get("motion") === "reduce";   // the switch; the inline script in <head> applies it before the first paint
  let reduce = reduceMQ.matches || calm;
  const canHover = matchMedia("(hover: hover)").matches, coarse = matchMedia("(pointer: coarse)").matches;
  const saveData = !!navigator.connection?.saveData;   // Data Saver on: the hero viewport is painted once, like under reduced motion
  // long in-page jumps are instant: a smooth glide would play every scroll effect on the way in fast-forward
  const far = el => Math.abs(el.getBoundingClientRect().top) > innerHeight * 1.5;
  const instantly = fn => { const was = root.style.scrollBehavior; root.style.scrollBehavior = "auto"; try { fn(); } finally { root.style.scrollBehavior = was; } };
  let pinned = false, lite = false;   // set by layout(): the art gallery is pinned; phone/touch "lite" mode skips per-frame parallax
  const docTop = el => { let t = 0; for (let n = el; n; n = n.offsetParent) t += n.offsetTop; return t; };   // ignores transforms

  /* ---------- data: a missing list becomes [], and likely mistakes are reported in the console ---------- */
  const haveData = typeof PROFILE === "object" && !!PROFILE;   // false when js/data.js failed to load or has a syntax error
  const P = haveData ? PROFILE : {};
  P.links = P.links || {}; P.resume = list(P.resume); P.about = list(P.about);
  const games = typeof GAMES !== "undefined" ? list(GAMES).filter(g => g && typeof g === "object") : [];
  const art = typeof ART !== "undefined" ? list(ART) : [];
  const achievements = typeof ACHIEVEMENTS !== "undefined" ? list(ACHIEVEMENTS) : [];
  const skills = typeof SKILLS !== "undefined" ? list(SKILLS) : [];
  const courses = typeof COURSES !== "undefined" ? list(COURSES) : [];
  games.forEach((g, i) => {
    ["tech", "features", "screenshots", "deepDive"].forEach(k => { g[k] = list(g[k]); });
    g.code = list(g.code).filter(c => Array.isArray(c) && c[1]);
    ["id", "title", "engine"].forEach(k => { if (!g[k]) warn(`game #${i + 1} (${g.title || g.id || "untitled"}) has no "${k}"`); });
    if (!g.id) g.id = `game-${i + 1}`;
    if (g.course && !courses.some(c => c.title === g.course)) warn(`${g.id}: course "${g.course}" matches no COURSES title`);
    if (g.code.length && !g.repo) warn(`${g.id}: key files in "code" need a "repo" to link to`);
  });
  games.forEach((g, i) => { if (games.findIndex(x => x.id === g.id) !== i) warn(`two games share the id "${g.id}"`); });
  if (games.filter(g => g.featured).length > 1) warn("more than one game has featured: true; the first is featured, the others stay in the grid");

  const byId = id => games.find(g => g.id === id) || games.find(g => g.id.toLowerCase() === String(id).toLowerCase());   // a phone keyboard may capitalise a shared link
  const LANG = { Unity: "C#", Unreal: "C++" };
  const versionOf = engine => games.find(g => g.engine === engine && g.version)?.version || "";
  const engineTag = (engine, version) => {   // "UNITY 6 · C#" / "UE 5.6 · C++", from the project's exact engine version
    const n = (String(version || versionOf(engine)).match(/\d+(?:\.\d+)?/) || [])[0];
    const short = engine === "Unity" ? `UNITY${n ? " " + Math.floor(n >= 6000 ? n / 1000 : n) : ""}`   // 6000.x is Unity 6
      : engine === "Unreal" ? (n ? `UE ${n}` : "UNREAL") : `${String(engine || "").toUpperCase()}${n ? " " + n : ""}`;
    return esc(LANG[engine] ? `${short} · ${LANG[engine]}` : short);
  };
  const engineClass = e => `engine-${String(e || "").replace(/[^\w-]/g, "")}`;
  const providerOf = g => (courses.find(c => c.title === g.course)?.org || "").split("·")[0].trim();   // "GameDev.tv · Udemy" → "GameDev.tv"
  const cvFor = engine => P.resume.find(r => r.engine === engine);
  const blob = (g, path) => `${g.repo}/blob/main/${String(path).split("/").map(encodeURIComponent).join("/")}`;   // key files on the repo's main branch
  const availFrom = String(P.availability || "").replace(/^Available\s+/i, "");
  const WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split(" ");
  const word = n => WORDS[n] || String(n);
  const courseGames = games.filter(g => g.course);
  const fill = t => String(t ?? "").replace(/\{(games|courseGames)\}/g, (m, k) => word(k === "games" ? games.length : courseGames.length));   // counts in data.js prose

  /* ---------- images: small WebP copies (tools/make-thumbs.py) in cards and modals, originals for full size ---------- */
  const THUMB_W = [640, 720, 960, 1280], BIG_W = 1920;   // the widths tools/make-thumbs.py writes (BIG_W only from sources at least that wide)
  // `sizes` follow the CSS layout: one card column up to 760 px, two up to 1083 px, three at the 1200 px max width;
  // the featured banner spans the content width (the page minus its gutters, at most 1120 px).
  const SIZES = { card: "(max-width: 760px) 100vw, (max-width: 1083px) 50vw, 380px", feat: "(max-width: 1200px) 92vw, 1120px",
                  // the modal is full-width up to 520 px and has 20 px padding above that; its image grid is one column up to ~400 px
                  hero: "(max-width: 520px) 100vw, (max-width: 1000px) calc(100vw - 40px), 960px", shot: "(max-width: 400px) calc(100vw - 40px), (max-width: 600px) 50vw, 240px",
                  art: "(max-width: 759px) 72vw, 560px" };   // the phone strip's 72vw cards; pinned cards are at most 560 px wide
  const smallOf = (src, big) => (/^assets\/screenshots\/.+\.(jpe?g|png)$/i.test(src) ? (big ? [...THUMB_W, BIG_W] : THUMB_W).map(w => [src.replace(/([^/]+)\.\w+$/, `thumb/$1-${w}.webp`), w])
    : /^assets\/art\/.+-card\.jpe?g$/i.test(src) ? [[src.replace(/\.\w+$/, "-540.webp"), 540], [src.replace(/\.\w+$/, ".webp"), 900]] : null);
  // big: also offer the 1920 px copy (the featured banner and the project window's top image, for high-density screens)
  const imgTag = (src, alt, { sizes = "", lazy = true, fallback = "", extra = "", big = false } = {}) => {
    const v = smallOf(src, big), set = v && v.length > 1 ? v.map(([u, w]) => `${encodeURI(u)} ${w}w`).join(", ") : "";
    return `<img src="${url(v ? v[Math.min(1, v.length - 1)][0] : src)}"${set ? ` srcset="${esc(set)}" sizes="${sizes}"` : ""}${v ? ` data-full="${url(src)}"` : ""}` +
      `${fallback && fallback !== src ? ` data-fallback="${url(fallback)}"` : ""} alt="${esc(alt)}"${lazy ? ' loading="lazy"' : ""} decoding="async"${extra}>`;
  };
  // a missing small copy falls back to the original file, and a missing original to the game's drawn cover
  document.addEventListener("error", e => {
    const i = e.target; if (!i || i.tagName !== "IMG") return;
    const next = i.dataset.full || i.dataset.fallback;
    if (!next) {   // nothing left to try (a 3D-art card, a project image, a missing cover): a plain panel instead of a broken-image icon
      const box = i.closest(".art a, .shots a, .modal-hero, .card-media, .featured-media");
      if (box && !box.classList.contains("img-failed")) {
        box.classList.add("img-failed");
        const kinds = i.closest(".card, .featured")?.querySelectorAll(".card-kind, .media-kind") || [];
        kinds.forEach(k => { k.textContent = "Image did not load"; });   // a card's caption band says it; elsewhere the panel does
        box.insertAdjacentHTML("beforeend", `<span class="img-missing" aria-hidden="true">${kinds.length ? "" : "Image did not load"}</span>`);
      }
      return;
    }
    const toCover = !i.dataset.full;
    delete i.dataset[toCover ? "fallback" : "full"];
    i.removeAttribute("srcset"); i.src = next;
    if (toCover) {   // the drawn cover is not the render the caption describes, so the caption says what is shown instead
      if (i.alt) i.alt = "Drawn cover image (the project image did not load)";
      i.closest(".card, .featured")?.querySelectorAll(".card-kind, .media-kind").forEach(k => { k.textContent = "Drawn cover (the image did not load)"; });
    }
  }, true);
  // screenshots: "path" or { src, alt } (made as described by the game's mediaKind), or { src, alt, kind } for an image made another way
  const shotOf = (g, s) => (typeof s === "string" ? { src: s, alt: "", kind: g.mediaKind || "" } : { src: s?.src || "", alt: s?.alt || "", kind: s?.kind ?? g.mediaKind ?? "" });
  const cardShot = g => (g.thumb ? shotOf(g, g.thumb) : g.screenshots.length ? shotOf(g, g.screenshots[0]) : { src: g.cover || "", alt: "", kind: "" });
  // what the image shows, then how it was made: "Royal Run image 2: High view along the track … (Blender render · not in-game)"
  const altFor = (g, s, n) => `${g.title}${n ? ` image ${n}` : ""}${s.alt ? `: ${s.alt}` : ""}${s.kind ? ` (${s.kind})` : ""}`;

  /* ---------- page hooks ---------- */
  const modal = $("#modal"), mbody = $("#modalBody"), grid = $("#gameGrid"), featCard = $("#featuredCard");
  const nav = $("#nav"), toggle = $("#navToggle"), links = $("#navLinks");
  let closing = false, closeT = 0;   // the modal's exit plays for 180 ms; it counts as closed from its first frame
  const isOpen = () => !!modal && !modal.hidden && !closing;
  let colDx = () => {};   // set with the reveals below: which side each card and award slides in from
  const chips = $$(".filters .chip");
  const hashFilter = h => chips.find(c => c.dataset.filter !== "all" && "#" + c.dataset.filter.toLowerCase() === String(h).toLowerCase())?.dataset.filter;
  const feat = games.find(g => g.featured) || games[0];
  const gridGames = games.filter(g => g !== feat);

  /* ---------- profile bindings ---------- */
  const baseTitle = P.name && P.role ? `${P.name} — ${P.role}` : document.title;
  part("profile", () => {
    // without data the static hero (CVs, LinkedIn, GitHub, logistics) stays as written in index.html: nothing is removed
    if (!haveData) { warn("PROFILE is missing (did js/data.js fail to load?); the hero keeps its built-in links"); return; }
    document.title = baseTitle;
    $$("[data-bind]").forEach(el => { const v = P[el.dataset.bind]; if (v && typeof v === "string") el.textContent = tidy(v); });
    const initial = (P.name || "R").charAt(0).toUpperCase();
    $$("#avatarInitial, .brand-mark").forEach(el => { el.textContent = initial; });
    [["#heroGithub", P.links.github], ["#heroLinkedin", P.links.linkedin]].forEach(([s, h]) => { const a = $(s); if (a) { if (h) a.href = safeUrl(h); else a.remove(); } });
    $$("[data-cv]").forEach(a => { const r = cvFor(a.dataset.cv); if (r) { a.href = safeUrl(r.file); a.innerHTML = label(`${r.short || r.label} (PDF)`, "", "↗"); } else a.remove(); });
    const meta = [P.education, P.locationShort, availFrom && `${P.seeking ? P.seeking + " " : ""}${availFrom}`].filter(Boolean).join(" · ");
    if (meta) setText("#heroMeta", meta);
    if (!P.available) $("#availBadge")?.remove();
    else if (availFrom) setText("#availText", `${P.badge || "Open to opportunities"} · ${availFrom}`);
    setText("#contactMeta", [P.availability, P.location].filter(Boolean).join(" · "));
    const rm = $("#resumeMeta");
    if (rm) rm.innerHTML = [[P.availability, P.locationShort].filter(Boolean).join(" · "), !P.email && P.contactNote].filter(Boolean).map(t => `<span>${esc(t)}</span>`).join("");
    const sg = setText("#statGames", games.length); if (sg) sg.dataset.count = games.length;
    setText("#statGamesLabel", `Game projects · ${games.filter(g => g.original).length} original`);
    setText("#year", new Date().getFullYear());
    const about = $("#aboutText"); if (about && P.about.length) about.innerHTML = P.about.map(p => `<p>${esc(fill(p))}</p>`).join("");
  });

  /* ---------- hero: an editor viewport + typer, both idle unless the hero is on screen, the tab is visible and no modal is open.
     The viewport: grid points that lean toward the cursor (a slow "ghost" cursor on touch screens or when the mouse rests),
     and, on wide screens, a small Blueprint-style node graph in the side margins whose wires pulse in order.
     The graph is decoration about this page, not code from the projects. ---------- */
  const cv = $("#graph"), ctx = cv?.getContext?.("2d");
  let W = 0, H = 0, DPR = 0, gfxRaf = 0, lastT = 0, heroVisible = true;
  let cx = -1e4, cy = -1e4, ptrX = 0, ptrY = 0, ptrAt = -1e9, ring = 0, compileAt = -1e9;   // eased cursor, last real pointer, brush ring
  const GRID = 32, PULL = 150, GRAPH_MIN_W = 1280;   // grid step (the CSS lines use it too), the cursor's reach, the width that has room for the graph
  const MONO = "'JetBrains Mono', ui-monospace, monospace";
  const NODE_W = 160, HEAD = 22, ROW = 18;
  // [title, header colour, data rows [label, value] (true = a ticked checkbox, as the editor shows a bool), out pins ("" = plain exec), has an exec input]
  const NODES = {
    begin: ["Event BeginPlay", "#9c3b3b", [], [""], false],
    load: ["Load Portfolio", "#2c5d96", [["Player", "You"]], [""], true],
    branch: ["Branch", "#4a505c", [["Is hiring?", true]], ["True", "False"], true],
    cv: ["Open CV", "#2c5d96", [["Engine", "Unity | UE5"]], [], true]
  };
  let nodes = [], wires = [], layer = null, lctx = null;
  const rr = (c, x, y, w, h, r) => { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); };
  const textW = (c, s) => (c.measureText?.(s) || {}).width || s.length * 6.5;
  const bez = (w, u) => {   // a point on a wire's cubic curve
    const v = 1 - u, a = v * v * v, b = 3 * v * v * u, d = 3 * v * u * u, e = u * u * u;
    return [a * w[0] + b * w[2] + d * w[4] + e * w[6], a * w[1] + b * w[3] + d * w[5] + e * w[7]];
  };
  const wire = (x1, y1, x2, y2) => { const dx = Math.max(50, Math.abs(x2 - x1) * .45); return [x1, y1, x1 + dx, y1, x2 - dx, y2, x2, y2]; };
  const execPin = (c, x, y, filled) => {
    c.beginPath(); c.moveTo(x - 4, y - 4); c.lineTo(x + 1, y - 4); c.lineTo(x + 5, y); c.lineTo(x + 1, y + 4); c.lineTo(x - 4, y + 4); c.closePath();
    if (filled) c.fill(); else c.stroke();
  };
  const placeGraph = () => {   // node rectangles and wires for this size; none when the margins are too narrow
    nodes = []; wires = [];
    if (W < GRAPH_MIN_W) return;
    const top = Math.max(110, Math.round(H * .2)), gap = 150, L = 16, R = W - 16 - NODE_W;
    const at = (id, x, y) => { const n = NODES[id], rows = Math.max(1 + n[2].length, n[3].length); nodes.push({ id, x, y, h: HEAD + rows * ROW + 8, n }); };
    at("begin", L, top); at("load", L, top + gap); at("branch", R, top); at("cv", R, top + gap);
    const N = id => nodes.find(n => n.id === id), pinY = (n, r) => n.y + HEAD + 9 + r * ROW;
    const link = (a, out, b) => { const A = N(a), B = N(b); wires.push(wire(A.x + NODE_W + 6, pinY(A, out), B.x - 6, pinY(B, 0))); };
    link("begin", 0, "load");
    const br = N("branch");   // the flow arrives at Branch from off-graph: a short stub that fades in from the left
    wires.push(wire(br.x - 70, pinY(br, 0) + 26, br.x - 6, pinY(br, 0)));
    link("branch", 0, "cv");
  };
  const drawLayer = () => {   // the still parts (axes, wires, nodes), drawn once per size into an offscreen canvas
    if (!lctx) return;
    const c = lctx; c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, W, H);
    const ox = Math.round(W * .14 / GRID) * GRID, oy = Math.round(H * .84 / GRID) * GRID;   // the world axes, like an editor viewport: X red, Y green
    c.globalAlpha = .22; c.fillStyle = "#e5484d"; c.fillRect(0, oy, W, 1);
    c.globalAlpha = .16; c.fillStyle = "#94d86a"; c.fillRect(ox, 0, 1, H);
    c.globalAlpha = 1; c.lineWidth = 1.5;
    wires.forEach((w, i) => {
      c.strokeStyle = "rgba(46,230,197,.34)";
      if (i === 1) { const g = c.createLinearGradient?.(w[0], 0, w[6], 0); if (g) { g.addColorStop(0, "rgba(46,230,197,0)"); g.addColorStop(1, "rgba(46,230,197,.34)"); c.strokeStyle = g; } }
      c.beginPath(); c.moveTo(w[0], w[1]); c.bezierCurveTo(w[2], w[3], w[4], w[5], w[6], w[7]); c.stroke();
    });
    for (const { x, y, h, n } of nodes) {
      const [title, head, rows, outs, hasIn] = n;
      c.fillStyle = "rgba(0,0,0,.35)"; rr(c, x + 3, y + 4, NODE_W, h, 6); c.fill();
      c.fillStyle = "rgba(24,26,31,.94)"; rr(c, x, y, NODE_W, h, 6); c.fill();
      c.save(); rr(c, x, y, NODE_W, h, 6); c.clip?.(); c.fillStyle = head; c.globalAlpha = .9; c.fillRect(x, y, NODE_W, HEAD); c.restore();
      c.strokeStyle = "rgba(190,200,215,.28)"; c.lineWidth = 1; rr(c, x + .5, y + .5, NODE_W - 1, h - 1, 6); c.stroke();
      c.font = `600 11px ${MONO}`; c.textBaseline = "middle"; c.fillStyle = "#e9ecf1"; c.fillText(title, x + 10, y + HEAD / 2 + 1);
      c.fillStyle = "rgba(233,236,241,.85)"; c.strokeStyle = "rgba(233,236,241,.85)";
      const r0 = y + HEAD + 9;
      if (hasIn) execPin(c, x + 10, r0, true);
      outs.forEach((o, i) => {
        const py = r0 + i * ROW; c.fillStyle = "rgba(233,236,241,.85)"; execPin(c, x + NODE_W - 14, py, i === 0);
        if (o) { c.font = `400 10px ${MONO}`; c.fillStyle = "#c4cad4"; c.fillText(o, x + NODE_W - 22 - textW(c, o), py); }
      });
      rows.forEach(([k, v], i) => {
        const py = r0 + (i + 1) * ROW;
        c.strokeStyle = "rgba(46,230,197,.8)"; c.beginPath(); c.arc(x + 10, py, 3.5, 0, Math.PI * 2); c.stroke();
        c.font = `400 10px ${MONO}`; c.fillStyle = "#929bab"; c.fillText(k, x + 20, py);
        if (v === true) {   // a ticked checkbox right after the label, clear of the output on the same row
          const bx = x + 26 + textW(c, k);
          c.strokeStyle = "rgba(190,200,215,.6)"; rr(c, bx, py - 5, 10, 10, 2); c.stroke();
          c.strokeStyle = "#e9ecf1"; c.lineWidth = 1.5; c.beginPath(); c.moveTo(bx + 2.5, py); c.lineTo(bx + 4.5, py + 2.5); c.lineTo(bx + 8, py - 2.5); c.stroke(); c.lineWidth = 1;
          return;
        }
        const vw = textW(c, v) + 10, vx = x + NODE_W - 10 - vw;
        c.fillStyle = "rgba(255,255,255,.07)"; rr(c, vx, py - 7, vw, 14, 3); c.fill();
        c.fillStyle = "#c4cad4"; c.fillText(v, vx + 5, py + .5);
      });
    }
  };
  const sizeGfx = () => {   // true when the canvas changed size
    if (!ctx) return false;
    const dpr = Math.min(devicePixelRatio || 1, coarse ? 1 : 2), w = cv.clientWidth, h = cv.clientHeight;   // phones: 1x is plenty for 2 px points
    if (w === W && h === H && dpr === DPR) return false;
    W = w; H = h; DPR = dpr;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (!layer) { layer = document.createElement("canvas"); lctx = layer.getContext?.("2d") || null; }
    layer.width = W * dpr; layer.height = H * dpr;
    placeGraph(); drawLayer();
    return true;
  };
  const paint = (t, k) => {   // k = frames elapsed at 60 fps; k = 0 paints a still viewport (reduced motion, Data Saver)
    if (!ctx) return;
    ctx.clearRect(0, 0, W, H);
    const now = performance.now(), live = k > 0;
    if (live) {   // the lens follows the real pointer, or drifts on its own once the mouse has rested for 4 s (and always on touch screens)
      const idle = now - ptrAt > 4000;
      const tx = idle ? W * (.5 + .38 * Math.sin(t / 5200)) : ptrX, ty = idle ? H * (.42 + .26 * Math.sin(t / 3700 + 1)) : ptrY;
      if (cx < -1e3) { cx = tx; cy = ty; }
      const e = 1 - Math.pow(idle ? .97 : .8, k); cx += (tx - cx) * e; cy += (ty - cy) * e;
      ring += ((idle ? 0 : 1) - ring) * (1 - Math.pow(.9, k));
    }
    const cols = Math.ceil(W / GRID), rows = Math.ceil(H / GRID), P2 = PULL * PULL, near = [];
    ctx.fillStyle = "rgb(190,200,215)";
    for (let j = 0; j <= rows; j++) for (let i = 0; i <= cols; i++) {
      const x = i * GRID, y = j * GRID, major = i % 5 === 0 && j % 5 === 0;
      if (live) { const dx = cx - x, dy = cy - y, d2 = dx * dx + dy * dy; if (d2 < P2) { near.push(x, y, dx, dy, d2); continue; } }
      ctx.globalAlpha = major ? .3 : .16; const s = major ? 2 : 1.5; ctx.fillRect(x - s / 2, y - s / 2, s, s);
    }
    if (near.length) {   // the points in reach lean in and light up in the selection orange
      ctx.fillStyle = "rgb(255,138,61)";
      for (let n = 0; n < near.length; n += 5) {
        const f = Math.pow(1 - Math.sqrt(near[n + 4]) / PULL, 2), x = near[n] + near[n + 2] * f * .35, y = near[n + 1] + near[n + 3] * f * .35, s = 1.5 + f * 1.8;
        ctx.globalAlpha = .18 + .7 * f; ctx.fillRect(x - s / 2, y - s / 2, s, s);
      }
    }
    ctx.globalAlpha = 1;
    if (layer && lctx) ctx.drawImage(layer, 0, 0, W, H);   // axes, wires and nodes
    if (!live) return;
    if (ring > .02) {   // the brush ring of a real mouse
      ctx.globalAlpha = .28 * ring; ctx.strokeStyle = "rgb(255,138,61)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(cx, cy, PULL * .55, 0, Math.PI * 2); ctx.stroke(); ctx.globalAlpha = 1;
    }
    if (!nodes.length) return;
    for (const nd of nodes) {   // the node under the mouse is selected: an orange outline, like the editor
      if (ring > .5 && cx >= nd.x && cx <= nd.x + NODE_W && cy >= nd.y && cy <= nd.y + nd.h) {
        ctx.strokeStyle = "rgb(255,138,61)"; ctx.lineWidth = 2; rr(ctx, nd.x - 1, nd.y - 1, NODE_W + 2, nd.h + 2, 7); ctx.stroke();
      }
    }
    // execution pulses run along the wires one after another, like a debug run; after the secret, all at once
    const compiling = now - compileAt < 1600, cyc = compiling ? (now - compileAt) / 1600 : (t / 900) % (wires.length + 1);   // one slot per wire, then a pause
    wires.forEach((w, i) => {
      const u = compiling ? cyc : cyc - i; if (u < 0 || u > 1) return;
      const [x, y] = bez(w, u * u * (3 - 2 * u));
      ctx.fillStyle = "rgba(46,230,197,.22)"; ctx.beginPath(); ctx.arc(x, y, 7, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#e9fffb"; ctx.beginPath(); ctx.arc(x, y, 2.5, 0, Math.PI * 2); ctx.fill();
    });
  };
  const heroLive = () => !reduce && heroVisible && !isOpen() && !document.hidden;
  const gfxOn = () => !!ctx && !saveData && heroLive();
  const loop = t => {
    gfxRaf = 0;
    if (!gfxOn()) { lastT = 0; return; }
    const k = lastT ? clamp((t - lastT) / 16.667, 0, 4) : 1; lastT = t;   // motion per unit of time, not per frame (120/144 Hz screens)
    paint(t, k);
    gfxRaf = requestAnimationFrame(loop);
  };
  const startGfx = () => { if (!gfxRaf && gfxOn()) gfxRaf = requestAnimationFrame(loop); };
  sizeGfx();
  document.fonts?.ready?.then(() => { drawLayer(); if (reduce || saveData) paint(0, 0); });   // the node labels use the web font
  addEventListener("pointermove", e => {   // a mouse or pen only: a finger dragging is scrolling, and the ghost cursor covers touch
    if (reduce || !ctx || e.pointerType === "touch") return;
    const r = cv.getBoundingClientRect(); ptrX = e.clientX - r.left; ptrY = e.clientY - r.top; ptrAt = performance.now();
  }, { passive: true });
  addEventListener("pointerout", e => { if (!e.relatedTarget) ptrAt = -1e9; }, { passive: true });   // the mouse left the window: the ghost takes over

  // the typer runs through the words once and comes to rest on the first; screen readers read PROFILE.typerSpoken instead
  const typer = $("#typer"), heroRole = $(".hero-role"), words = list(P.typer).length ? list(P.typer) : [typer?.textContent || "games"];
  let tw = 0, ti = words[0].length, tdel = true, typerT = 0, typed = false;
  const typerOn = () => !!typer && !typed && words.length > 1 && heroLive();
  const tick = () => {
    typerT = 0;
    if (!typerOn()) return;
    const w = words[tw];
    typer.textContent = w.slice(0, ti);
    if (tdel) { ti--; if (ti < 0) { tdel = false; tw = (tw + 1) % words.length; ti = 0; } }
    else {
      ti++;
      if (ti > words[tw].length) {
        if (tw === 0) { typed = true; heroRole?.classList.add("is-typed"); return; }   // back on the first word: done, and the caret stops
        tdel = true; typerT = setTimeout(tick, 1800); return;
      }
    }
    typerT = setTimeout(tick, tdel ? 45 : 85);
  };
  const startTyper = delay => { if (!typerT && typerOn()) typerT = setTimeout(tick, delay); };
  const stopTyper = () => { clearTimeout(typerT); typerT = 0; };
  let typerDelay = 2200;   // first run waits a moment; later resumes are quicker
  const heroFx = () => {
    if (typerOn()) { startTyper(typerDelay); typerDelay = 700; } else stopTyper();
    startGfx();
  };
  if (cv && typeof IntersectionObserver !== "undefined") {
    new IntersectionObserver(es => { heroVisible = es[es.length - 1].isIntersecting; heroFx(); }).observe(cv);   // newest entry wins
  }
  document.addEventListener("visibilitychange", heroFx);

  /* ---------- nav ---------- */
  const menuOpen = () => !!links?.classList.contains("is-open");
  const setMenu = o => { links?.classList.toggle("is-open", o); toggle?.setAttribute("aria-expanded", o); };   // the name stays "Menu"; aria-expanded says open or closed
  toggle?.addEventListener("click", () => setMenu(!menuOpen()));
  links?.addEventListener("click", e => { if (e.target.closest("a")) setMenu(false); });
  nav?.addEventListener("focusout", e => { if (menuOpen() && e.relatedTarget && !nav.contains(e.relatedTarget)) setMenu(false); });   // Tab out of the menu closes it
  // a tap outside the bar, or scrolling the page, closes it too (iOS doesn't move focus on a tap, so focusout alone never fires);
  // a keyboard user scrolling with focus inside the menu keeps it open
  document.addEventListener("pointerdown", e => { if (menuOpen() && !nav?.contains(e.target)) setMenu(false); }, { passive: true });
  addEventListener("scroll", () => { if (menuOpen() && !links.contains(document.activeElement)) setMenu(false); }, { passive: true });

  /* ---------- the "Reduce motion" switch (hidden when the OS already asks for reduced motion) ---------- */
  const motionBtn = $("#motionToggle");
  const syncMotion = () => {
    if (calm) root.setAttribute("data-motion", "reduce"); else root.removeAttribute("data-motion");
    if (motionBtn) { motionBtn.hidden = reduceMQ.matches; motionBtn.setAttribute("aria-pressed", String(reduce)); }
  };
  syncMotion();
  part("nav", () => {
    if (!links || typeof IntersectionObserver === "undefined") return;
    const navMap = new Map($$("a", links).map(a => [a.getAttribute("href").slice(1), a]));
    if (navMap.has("featured")) navMap.set("games", navMap.get("featured"));   // "Games" covers the featured game and the grid
    const navIO = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      $$("a", links).forEach(a => { a.classList.remove("is-current"); a.removeAttribute("aria-current"); });
      const a = navMap.get(e.target.id); if (a) { a.classList.add("is-current"); a.setAttribute("aria-current", "true"); }
    }), { rootMargin: "-45% 0px -50% 0px" });
    $$("section[id]").forEach(s => navMap.has(s.id) && navIO.observe(s));
  });

  /* ---------- project actions: one helper for the featured card, the grid cards and the modal ---------- */
  const embed = (u, title) => {
    const yt = String(u).match(/(?:youtu\.be\/|[?&]v=|\/(?:embed|shorts|live)\/)([\w-]{11})/);
    if (yt) return `<iframe src="https://www.youtube-nocookie.com/embed/${yt[1]}" title="${esc(title)} gameplay video" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`;
    if (/\.(mp4|webm)(\?|#|$)/i.test(u)) return `<video src="${url(u)}" controls playsinline preload="metadata"></video>`;
    return "";   // any other link is offered as "Watch the clip ↗"
  };
  const actions = (g, where) => {   // where: "feat" | "card" | "modal"
    const id = esc(g.id), cv = where === "modal" && cvFor(g.engine), btn = (cls, href, attrs, inner) => `<a class="btn ${cls} btn-sm" href="${href}" ${attrs}>${inner}</a>`;
    return [
      where === "feat" && btn("btn-primary", `#game/${id}`, `data-open="${id}"`, label("View project", `: ${g.title}`)),
      g.play && btn("btn-primary", url(g.play), ext, g.playKind === "download" ? label("Download the build", ` of ${g.title}`, "↗", "⤓")
        : label(where === "modal" ? "Play in browser" : "Play", ` ${g.title}`, "↗", "▶")),
      g.video && where !== "modal" && btn("btn-ghost", `#game/${id}`, `data-open="${id}"`, label("Watch", ` the ${g.title} video`, "", "▶")),
      g.video && where === "modal" && !embed(g.video, g.title) && btn("btn-ghost", url(g.video), ext, label("Watch the clip", ` of ${g.title}`, "↗", "▶")),
      g.repo && btn("btn-ghost", url(g.repo), ext, label(where === "modal" ? "GitHub source" : "Source", ` code for ${g.title}`, "↗")),
      where === "card" && g.repo && g.code[0] && btn("btn-ghost btn-code", url(blob(g, g.code[0][1])), `${ext} title="Key file: ${esc(g.code[0][1])}"`, label(g.code[0][0], ` (${g.title})`, "↗")),
      where !== "card" && g.devlog?.href && btn("btn-ghost", url(g.devlog.href), ext, label(`Dev log${g.devlog.days ? ` · ${g.devlog.days} days` : ""}`, ` for ${g.title}`, "↗")),
      cv && btn("btn-ghost", url(cv.file), ext, label(`${cv.short || cv.label} (PDF)`, "", "↗")),
      where === "modal" && `<button class="btn btn-ghost btn-sm" type="button" data-copy="${id}">${label("Copy link", ` to ${g.title}`)}</button>`
    ].filter(Boolean).join("");
  };
  const originText = g => (g.course ? (providerOf(g) ? `${providerOf(g)} course` : "Course project") : g.original ? "Original" : "");
  const originTag = g => (originText(g) ? `<span class="tag-origin${g.course ? "" : " origin-own"}">${esc(originText(g))}</span>` : "");   // inside the card's engine tag
  const engineSpoken = (engine, version) => {   // "Unity 6, C#" / "Unreal Engine 5.6, C++": the engine tag in words
    const n = (String(version || versionOf(engine)).match(/\d+(?:\.\d+)?/) || [])[0];
    const name = engine === "Unity" ? `Unity${n ? " " + Math.floor(n >= 6000 ? n / 1000 : n) : ""}` : engine === "Unreal" ? `Unreal Engine${n ? " " + n : ""}` : String(engine || "");
    return LANG[engine] ? `${name}, ${LANG[engine]}` : name;
  };

  /* ---------- featured ---------- */
  const featLCP = /^#featured$/i.test(location.hash) || (!!feat && hashFilter(location.hash) === feat.engine);   // only then is its image the first big paint
  // headings come first in the markup (screen readers hear the title before its tags); CSS shows badges and images above them
  part("featured project", () => {
    if (!feat || !featCard) return;
    const shot = cardShot(feat);
    if (feat.accent) featCard.style.setProperty("--accent", feat.accent);
    setText("#featuredKicker", feat.original ? "original work" : "featured project");
    // `focus` (e.g. "50% 75%") picks the part of the image the wide banner keeps
    const focus = /^[\w\s.%-]+$/.test(feat.focus || "") ? ` style="object-position: ${esc(feat.focus)}"` : "";
    featCard.innerHTML = `
    <div class="featured-body">
      <div class="feat-main">
        <h2 class="featured-title" id="featuredTitle">${esc(feat.title)}</h2>
        <div class="badge-row">
          <span class="badge badge-star">${glyph("★")}Featured${feat.original ? " · Original project" : ""}</span>
          <span class="engine-tag ${engineClass(feat.engine)}">${engineTag(feat.engine, feat.version)}</span>
          <span class="badge">${esc([feat.dim, feat.genre].filter(Boolean).join(" · "))}</span>
        </div>
        <p class="card-blurb">${esc(feat.blurb)}</p>
        ${feat.scope ? `<p class="feat-scope">${esc(feat.scope)}</p>` : ""}
        <div class="modal-actions">${actions(feat, "feat")}</div>
      </div>
      <ul class="mini-list" role="list">${feat.features.slice(0, 4).map(f => `<li>${esc(f)}</li>`).join("")}</ul>
    </div>
    <div class="featured-media" data-open="${esc(feat.id)}">
      ${imgTag(shot.src, altFor(feat, shot), { sizes: SIZES.feat, lazy: false, big: true, fallback: feat.cover, extra: (featLCP ? ' fetchpriority="high"' : "") + focus })}
      ${shot.kind ? `<span class="media-kind" aria-hidden="true">${esc(shot.kind)}</span>` : ""}
    </div>`;
  });

  /* ---------- game grid ---------- */
  const TECH_SKIP = /^(Unity( \d+)?|C#|C\+\+|Unreal Engine( \d+(\.\d+)?)?)$/;   // already said by the engine tag
  part("project grid", () => {
    if (!grid) return;
    // the title link is stretched over the whole card (.card-open::after); the image's tags are spoken once, right after the title
    grid.innerHTML = gridGames.map(g => { const shot = cardShot(g), facts = [engineSpoken(g.engine, g.version), originText(g)].filter(Boolean).join(", "); return `
    <article class="card reveal" data-engine="${esc(g.engine)}" data-dim="${esc(g.dim)}">
      <div class="card-media">
        ${imgTag(shot.src, "", { sizes: SIZES.card, fallback: g.cover })}
        <div class="card-engine" aria-hidden="true"><span class="engine-tag ${engineClass(g.engine)}">${engineTag(g.engine, g.version)}${originTag(g)}</span></div>
      </div>
      <div class="card-body">
        <h3 class="card-title"><a class="card-open" href="#game/${esc(g.id)}" data-open="${esc(g.id)}">${esc(g.title)}</a>${g.genre ? `<span class="card-genre"><span class="vh">, </span>${esc(g.genre)}</span>` : ""}</h3>
        ${facts || shot.kind ? `<p class="vh">${esc(facts)}${shot.kind ? `. Image: ${esc(shot.kind)}` : ""}.</p>` : ""}
        ${shot.kind ? `<p class="card-kind" aria-hidden="true">${esc(shot.kind)}</p>` : ""}
        <p class="card-blurb">${esc(g.blurb)}</p>
        <div class="card-tech">${g.tech.filter(t => !TECH_SKIP.test(t)).slice(0, 4).map(t => `<span class="tech">${esc(t)}</span>`).join("")}</div>
        <div class="card-foot">${actions(g, "card")}</div>
      </div>
    </article>`; }).join("");
    // the heading and the count in the lead follow the data
    const n = gridGames.filter(g => g.course).length;
    setText("#gamesTitle", n === gridGames.length ? "Course projects" : "More projects");
    setText("#gamesCount", cap(word(n)));
    // the section's giant outline word says PLAY only once a game has a playable build
    const head = grid.closest("section")?.querySelector(".section-head[data-word]");
    if (head) head.dataset.word = games.some(g => g.play) ? "PLAY" : "LIBRARY";
  });

  // filters: #unity, #unreal, #2d and #3d are linkable (e.g. send an Unreal studio …/#unreal)
  let activeFilter = "all";
  const here = () => location.pathname + location.search;
  const filterHash = () => (activeFilter === "all" ? "" : `#${activeFilter.toLowerCase()}`);
  const fStatus = $("#filterStatus");
  const applyFilter = f => {
    activeFilter = f;
    chips.forEach(c => { const on = c.dataset.filter === f; c.classList.toggle("is-active", on); c.setAttribute("aria-pressed", on); });
    if (!grid) return;
    const cards = $$(".card", grid);
    cards.forEach(c => c.classList.toggle("is-hidden", !(f === "all" || c.dataset.engine === f || c.dataset.dim === f)));
    // a polite status line tells screen readers what the filter did: "Showing 3 of 8 course projects (Unreal · C++)"
    const chip = chips.find(c => c.dataset.filter === f), what = ($("#gamesTitle")?.textContent || "projects").toLowerCase();
    if (fStatus) fStatus.textContent = `Showing ${cards.filter(c => !c.classList.contains("is-hidden")).length} of ${cards.length} ${what}${f !== "all" && chip ? ` (${chip.textContent.trim()})` : ""}`;
    colDx();   // the cards changed columns
  };
  // a filter change deals the cards it shows back in: a short fade and rise, 40 ms apart (not under reduced motion)
  const dealCards = () => {
    if (reduce || !grid) return;
    $$(".card:not(.is-hidden):not(.reveal)", grid).slice(0, 6).forEach((c, k) =>
      c.animate?.([{ opacity: 0, translate: "0 16px" }, { opacity: 1, translate: "0 0" }], { duration: 240, delay: k * 40, easing: "cubic-bezier(.2,.8,.2,1)", fill: "backwards" }));
  };
  chips.forEach(chip => chip.addEventListener("click", () => {
    const was = activeFilter;
    applyFilter(chip.dataset.filter); history.replaceState(null, "", here() + filterHash());
    if (activeFilter !== was) dealCards();
  }));
  // the featured game's engine starts at the featured card, everything else at the grid. how = "click": focus follows to the
  // first project shown (a keyboard user's next Tab continues there); "arrive" (a shared …/#unreal link): the section takes focus
  const showFilter = (f, how = "") => {
    applyFilter(f);
    const sec = $(f === feat?.engine ? "#featured" : "#games"); if (!sec?.scrollIntoView) return;
    if (far(sec)) instantly(() => sec.scrollIntoView()); else sec.scrollIntoView();
    if (how === "click") $(f === feat?.engine ? "#featured a[data-open]" : "#games .card:not(.is-hidden) .card-open")?.focus({ preventScroll: true });
    else if (how === "arrive" && document.activeElement === document.body) { sec.tabIndex = -1; sec.focus({ preventScroll: true }); }
  };

  /* ---------- modal: its own history entry, so Back closes it ---------- */
  const builtHeading = g => (g.course ? "What I implemented (course-guided)" : g.original ? "Systems I built" : "What I built");
  const modalHTML = g => {
    const shots = g.screenshots.map(s => shotOf(g, s)).filter(s => s.src), hero = shots[0] || cardShot(g), prov = providerOf(g);
    const video = g.video ? embed(g.video, g.title) : "";
    return `
      <div class="modal-hero">${video || (hero.src ? imgTag(hero.src, hero === shots[0] ? "" : altFor(g, hero), { sizes: SIZES.hero, lazy: false, fallback: g.cover, extra: ' fetchpriority="high"' }) : "")}</div>
      <div class="modal-content">
        <div class="modal-head">
          <h2 id="modalTitle" tabindex="-1">${esc(g.title)}</h2>
          <div class="badge-row modal-badges">
            <span class="engine-tag ${engineClass(g.engine)}">${engineTag(g.engine, g.version)}</span>
            ${g.dim ? `<span class="badge">${esc(g.dim)}</span>` : ""}${g.genre ? `<span class="badge">${esc(g.genre)}</span>` : ""}
            ${g.original ? `<span class="badge badge-star">Original project</span>` : ""}
            ${g.course ? `<span class="badge badge-course">Course project${prov ? ` · ${esc(prov)}` : ""}</span>` : ""}
          </div>
          <p class="lead">${esc(g.blurb)}</p>
          ${g.course ? `<p class="modal-origin">Built while following ${prov ? `${esc(prov)}’s` : "the"} <i>${esc(g.course)}</i> course.</p>` : ""}
          ${g.scope ? `<p class="modal-origin">${esc(g.scope)}</p>` : ""}
        </div>
        <div class="modal-cols">
          <div>
            <h3>${builtHeading(g)}</h3>
            <ul class="mini-list" role="list">${g.features.map(f => `<li>${esc(f)}</li>`).join("")}</ul>
            ${g.codeNote ? `<p class="code-note">${esc(g.codeNote)}</p>` : ""}
          </div>
          <div>
            ${g.tech.length ? `<h3>Tech</h3><div class="card-tech">${g.tech.map(t => `<span class="tech">${esc(t)}</span>`).join("")}</div>` : ""}
            <p class="modal-fact">${g.version ? `Engine: ${esc(g.version)}` : ""}</p>
            ${g.code.length && g.repo ? `<h3>Read the code</h3><ul class="code-links" role="list">${g.code.map(([name, path]) => `<li><a href="${url(blob(g, path))}" ${ext} title="${esc(path)}">${esc(name)} ${arrow("↗")}</a></li>`).join("")}</ul>` : ""}
            <h3>Links</h3>
            <div class="modal-actions">${actions(g, "modal")}</div>
            <p class="copy-status" role="status"></p>
          </div>
        </div>
        ${g.deepDive.length ? `<div>
          <h3>Under the hood</h3>
          ${g.devlog?.arc ? `<p class="devlog-arc"><a href="${url(g.devlog.href)}" ${ext}>${g.devlog.days ? `${esc(g.devlog.days)}-day dev log` : "Dev log"} ${arrow("↗")}</a> ${esc(g.devlog.arc).replace(/→/g, `${arrow("→")}${vh(",")}`)}</p>` : ""}
          <div class="deep">${g.deepDive.map(d => `
            <div class="deep-item"><h4>${esc(d.title)}</h4><p>${esc(d.text)}</p>${d.file && g.repo ? `<a href="${url(blob(g, d.file))}" ${ext}>${esc(String(d.file).split("/").pop())} ${arrow("↗")}</a>` : ""}</div>`).join("")}
          </div>
        </div>` : ""}
        <div>
          <h3>Images</h3>
          ${g.shotsNote && shots.length ? `<p class="shots-note">${esc(g.shotsNote)}</p>` : ""}
          ${shots.length ? `<div class="shots">${shots.map((s, i) => `<a href="${url(s.src)}" ${ext}>${imgTag(s.src, altFor(g, s, i + 1), { sizes: SIZES.shot })}${vh(NEW_TAB)}</a>`).join("")}</div>`
            : `<p class="shots-empty">No images yet: the source and key files are linked above.</p>`}
        </div>
      </div>`;
  };
  let openId = null, lastFocus = null, pushed = false, backPending = false;
  const behind = () => [$(".skip"), nav, $("main"), $(".footer")].filter(Boolean);   // made inert while the dialog is open
  const NO_INERT = !("inert" in HTMLElement.prototype);   // older browsers: the page behind is hidden from screen readers instead
  const mcard = modal && $(".modal-card", modal);
  const finishClose = () => {   // the end of the exit: hide the dialog and empty it
    clearTimeout(closeT); closeT = 0;
    if (!closing) return;
    closing = false; modal.classList.remove("is-closing");
    modal.hidden = true; mbody.innerHTML = "";
  };
  const open = (id, push = true) => {
    const g = byId(id); if (!g || !modal || !mbody) return false;
    id = g.id;
    if (closing) finishClose();   // reopened during the exit: start clean
    if (openId !== id) {
      const swap = isOpen() && !reduce;   // project to project (Back/Forward): a quick cross-fade instead of a hard cut
      mbody.innerHTML = modalHTML(g);
      // the project's own colour frames its window (the cards use the engine colours)
      if (g.accent) mcard?.style.setProperty("--accent", g.accent); else mcard?.style.removeProperty("--accent");
      if (swap) { mbody.animate?.([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: "ease-out" }); if (mcard) mcard.scrollTop = 0; }
    }
    if (!isOpen()) {
      lastFocus = document.activeElement;
      modal.hidden = false;
      document.documentElement.style.overflow = "hidden";   // lock the root: html's overflow-x: clip means body's overflow would not reach the viewport
      root.classList.add("modal-open");   // printing with a project open prints that project (css @media print)
      behind().forEach(el => { el.setAttribute("inert", ""); if (NO_INERT) el.setAttribute("aria-hidden", "true"); });
    }
    openId = id;
    document.title = P.name ? `${g.title} — ${P.name}` : g.title;
    // focus the title, not ✕: the dialog is read from the top, and Space scrolls it instead of closing it
    ($("#modalTitle", modal) || $(".modal-close", modal))?.focus();
    if (!push) pushed = false;
    else if (location.hash !== `#game/${id}`) { history.pushState({ modal: id }, "", `${here()}#game/${id}`); pushed = true; }
    heroFx();
    return true;
  };
  const hideModal = () => {
    if (!isOpen()) return;
    const id = openId;
    behind().forEach(el => { el.removeAttribute("inert"); if (NO_INERT) el.removeAttribute("aria-hidden"); });
    root.classList.remove("modal-open");
    openId = null; pushed = false;
    if (reduce || modal.hidden) { modal.hidden = true; mbody.innerHTML = ""; }
    else { closing = true; modal.classList.add("is-closing"); closeT = setTimeout(finishClose, 180); }   // a short fade and drop (css .modal.is-closing), then hidden
    document.documentElement.style.overflow = "";
    document.title = baseTitle;
    // back to the opener; a project opened from a shared link (or Back/Forward) has none, so focus goes to its own card
    if (lastFocus && lastFocus !== document.body && lastFocus.isConnected && lastFocus.focus) lastFocus.focus({ preventScroll: true });
    else $$("a[data-open]").find(a => a.dataset.open === id && !a.closest(".is-hidden"))?.focus();
    lastFocus = null;
    heroFx();
  };
  const close = () => {   // ✕, Esc, backdrop: undo our own history entry, or rewrite the URL back to the filtered view
    if (!isOpen()) return;
    const back = pushed;
    hideModal();
    if (back) { backPending = true; history.back(); }
    else history.replaceState(null, "", here() + filterHash());
  };
  const route = () => {   // #game/<id> opens a project; #unity / #unreal / #2d / #3d filter the grid; anything else closes the modal
    const h = location.hash, deep = h.match(/^#game\/([\w-]+)/i), f = hashFilter(h), quiet = backPending || isOpen();
    backPending = false;
    if (deep && open(deep[1], false)) {
      if (deep[1] !== openId) history.replaceState(history.state, "", `${here()}#game/${openId}`);   // the link's spelling of the id
      return;
    }
    hideModal();
    if (deep && games.length) { lost(deep[1]); return; }
    if (f) (quiet ? applyFilter : showFilter)(f);   // coming back from a modal re-applies the filter without jumping
  };
  const lost = id => {   // an old or mistyped project link: say so, and land on the projects instead of nowhere
    history.replaceState(null, "", `${here()}#featured`);
    const sec = $("#featured"); if (sec?.scrollIntoView) instantly(() => sec.scrollIntoView());
    notice(`<b>NOT FOUND</b> There’s no project called “${esc(id)}” here. These are all of them.`);
  };
  addEventListener("hashchange", route);
  // "Copy link": the project's share address (…/#game/<id>). Without clipboard access the address is shown, to copy by hand
  const copyLink = (id, btn) => {
    const link = `${location.href.replace(/[?#].*$/, "")}#game/${id}`, status = $(".copy-status", btn.closest(".modal-content") || modal);
    const say = t => { if (status) status.textContent = t; };
    const manual = () => say(`Copy this link: ${link}`);
    try { navigator.clipboard?.writeText(link).then(() => say(`Link copied: ${link}`), manual) ?? manual(); } catch (e) { manual(); }
  };
  const focusHeading = sec => { const h = sec && $("h2", sec); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } };
  document.addEventListener("click", e => {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   // Ctrl/Cmd/Shift-click keeps opening new tabs
    const t = e.target.closest?.("[data-open]");
    if (t && open(t.dataset.open)) { e.preventDefault(); return; }
    const fl = e.target.closest?.('a[href^="#"]'), f = fl && hashFilter(fl.getAttribute("href"));   // #unity / #unreal links work on every click
    if (f) { e.preventDefault(); showFilter(f, "click"); history.replaceState(null, "", here() + filterHash()); return; }
    if (fl?.matches(".art-skip")) {   // past the gallery in one cut (no fast-forward sweep), and on into the next section
      const next = document.getElementById(fl.getAttribute("href").slice(1));
      if (next) { e.preventDefault(); instantly(() => next.scrollIntoView()); focusHeading(next); return; }
    }
    if (fl && fl.getAttribute("href").length > 1) {   // any other far in-page jump (nav, brand) is instant too; near ones still glide
      const to = document.getElementById(fl.getAttribute("href").slice(1));
      if (to && far(to)) { root.style.scrollBehavior = "auto"; setTimeout(() => { root.style.scrollBehavior = ""; }, 0); }
    }
    const cp = e.target.closest?.("[data-copy]");
    if (cp) { copyLink(cp.dataset.copy, cp); return; }
    if (e.target.closest?.("[data-close]")) close();
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && menuOpen()) {   // Esc closes the menu; focus goes back to ☰ only if it was in the menu
      const inMenu = links.contains(document.activeElement) || document.activeElement === toggle;
      setMenu(false); if (inMenu) toggle?.focus();
    }
    if (!isOpen()) return;
    if (e.key === "Escape") close();
    if (e.key === "Tab") {   // focus trap
      const f = $$("a[href], button, iframe, video, [tabindex]:not([tabindex='-1'])", modal); const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  /* ---------- art ---------- */
  const artSVG = (i) => {
    const hues = [[190, 260], [320, 20], [140, 200], [30, 280]][i % 4];
    const pts = Array.from({ length: 7 }, (_, k) => `${k * 70},${200 - (Math.sin(k * 1.7 + i) * 50 + 60)}`).join(" ");
    return `<svg viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <defs><linearGradient id="ag${i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="hsl(${hues[0]} 70% 18%)"/><stop offset="1" stop-color="hsl(${hues[1]} 60% 8%)"/></linearGradient></defs>
      <rect width="400" height="400" fill="url(#ag${i})"/>
      <circle cx="${280 - i * 30}" cy="110" r="40" fill="hsl(${hues[0]} 90% 70% / .5)"/>
      <polygon points="0,400 0,260 ${pts} 400,250 400,400" transform="translate(0,90)" fill="hsl(${hues[1]} 50% 14%)" stroke="hsl(${hues[0]} 90% 65% / .5)" stroke-width="1.2"/>
      <g fill="none" stroke="hsl(${hues[0]} 90% 70% / .55)" stroke-width="1.2" transform="translate(200 250)">
        <polygon points="0,-70 60,-35 60,35 0,70 -60,35 -60,-35"/><path d="M0,-70V0M60,35L0,0M-60,35L0,0"/><path d="M-60,-35L0,0 60,-35" stroke-dasharray="4 4"/>
      </g></svg>`;
  };
  part("3D art", () => {
    const track = $("#artTrack"); if (!track) return;
    track.style.setProperty("--n", art.length);   // the unpinned grid has one column per piece
    // the link's name is the image's alt: title, what the picture shows, then "full-size image (new tab)"
    track.insertAdjacentHTML("beforeend", art.map((a, i) => `
    <figure class="art" style="--i:${i}">
      ${a.image ? `<a href="${url(a.full || a.image)}" ${ext}>${imgTag(a.image, a.alt ? `${a.title}: ${a.alt}` : a.title, { sizes: SIZES.art })}${vh(`, full-size image${NEW_TAB}`)}</a>` : artSVG(i) + `<span class="placeholder-note">render coming soon</span>`}
      <figcaption><span class="art-no" aria-hidden="true">${String(i + 1).padStart(2, "0")}</span><b>${esc(a.title)}</b><span>${esc(a.note)}</span></figcaption>
    </figure>`).join(""));
    // the pinned track clips its later cards, so start their downloads once the section is near;
    // the phone strip (not pinned) keeps native lazy loading, so cards nobody swipes to are never fetched
    const imgs = $$("img", track), sec = $("#art");
    if (imgs.length && sec && typeof IntersectionObserver !== "undefined") {
      const aio = new IntersectionObserver(es => { if (pinned && es.some(e => e.isIntersecting)) { imgs.forEach(i => i.setAttribute("loading", "eager")); aio.disconnect(); } }, { rootMargin: "100% 0px" });
      aio.observe(sec);
    }
  });

  /* ---------- skills / timeline ---------- */
  const gameLink = g => `<a href="#game/${esc(g.id)}" data-open="${esc(g.id)}">${esc(g.title)}</a>`;
  const skillItem = i => {
    if (!Array.isArray(i)) return esc(i);
    const [name, href = ""] = i, id = (String(href).match(/^#game\/([\w-]+)/) || [])[1];
    if (id && !byId(id)) { warn(`skill "${name}" links to #game/${id}, but no game has that id`); return esc(name); }
    return `<a href="${url(href)}"${id ? ` data-open="${esc(id)}"` : ""}>${esc(name)}${id ? vh(` (${byId(id).title})`) : ""}</a>`;   // says which project it opens
  };
  part("skills", () => {
    const sg = $("#skillGrid"); if (!sg) return;
    sg.innerHTML = skills.map(s => `<div class="skill reveal"><h3>${esc(s.group)}</h3><ul role="list">${list(s.items).map((i, k) => `<li style="--i:${k}"${Array.isArray(i) ? ' class="has-link"' : ""}>${skillItem(i)}</li>`).join("")}</ul></div>`).join("");
  });
  part("learning journey", () => {
    const tlEl = $("#timeline"); if (!tlEl) return;
    tlEl.innerHTML = courses.map(c => {
      const built = games.filter(g => g.course && g.course === c.title).map(gameLink).concat(c.alsoBuilt ? esc(c.alsoBuilt) : []);   // projects come from GAMES[].course
      const done = c.status === "Completed";
      return `
    <li class="tl reveal ${done ? "" : "is-progress"}">
      <h3>${esc(c.title)}</h3>
      <span class="status">${done ? `${glyph("✓")}COMPLETED` : `${glyph("◔")}${esc(String(c.status || "").toUpperCase())}`}</span>
      <p>${esc(c.org)}${built.length ? " · Built: " + built.join(", ") : ""}</p>
    </li>`; }).join("");
    const done = courses.filter(c => c.status === "Completed").length;
    if (courses.length) setText("#journeyKicker", `training · ${done} of ${courses.length} complete`);
  });

  /* ---------- contact ---------- */
  part("contact", () => {
    // LinkedIn is the primary contact while email stays off the page; email and phone live in the CV PDFs
    const L = P.links, items = [
      P.email && [`mailto:${P.email}`, label("✉ Email me"), "btn-primary"],
      L.linkedin && [L.linkedin, label("Message me on LinkedIn", "", "↗"), P.email ? "btn-ghost" : "btn-primary", extMe],
      ...P.resume.map(r => [r.file, label(`${r.short || r.label} (PDF)`, "", "↗")]),
      L.github && [L.github, label("GitHub", "", "↗"), "btn-ghost", extMe], L.itch && [L.itch, label("itch.io", "", "↗")],
      L.artstation && [L.artstation, label("ArtStation", "", "↗")], L.youtube && [L.youtube, label("YouTube", "", "↗")]
    ].filter(Boolean);
    const cl = $("#contactLinks");
    if (cl) cl.innerHTML = items.map(([h, t, c = "btn-ghost", rel = ext]) => `<a class="btn ${c}" href="${url(h)}" ${/^(mailto|#)/.test(h) ? "" : rel}>${t}</a>`).join("");
    if (!P.email && P.contactNote) setText("#contactNote", P.contactNote); else $("#contactNote")?.remove();
  });

  /* ---------- achievements ---------- */
  const ICON = {
    trophy: '<path d="M8 4h16v5a8 8 0 01-16 0V4z"/><path d="M8 6H4v2a5 5 0 005 5M24 6h4v2a5 5 0 01-5 5"/><path d="M16 17v5M11 27h10M13 22h6v5h-6z"/>',
    medal: '<path d="M10 3l4 9M22 3l-4 9"/><circle cx="16" cy="20" r="8"/><path d="M16 15l1.6 3.2 3.4.5-2.5 2.4.6 3.4-3.1-1.6-3.1 1.6.6-3.4-2.5-2.4 3.4-.5z"/>',
    pad: '<path d="M9 11h14a6 6 0 016 6v2a4 4 0 01-7 2.6L20 19h-8l-2 2.6A4 4 0 013 19v-2a6 6 0 016-6z"/><path d="M10 14v4M8 16h4"/><circle cx="21" cy="15.5" r="1"/><circle cx="24" cy="18" r="1"/>',
    bolt: '<path d="M18 3L7 18h8l-2 11 12-16h-8z"/>',
    flag: '<path d="M7 29V4"/><path d="M7 5h16l-3 5 3 5H7"/>',
    tool: '<path d="M20 4a6 6 0 00-5.6 8.1L4 22.5 9.5 28l10.4-10.4A6 6 0 0028 12l-4 4-4-1-1-4 4-4a6 6 0 00-3-3z"/>'
  };
  const ACH_LABEL = { gold: "Achievement unlocked", silver: "Achievement unlocked", event: "Took part", lead: "Leadership" };
  const lab = a => a.label || ACH_LABEL[a.tier] || "Achievement";   // shown above the title (CSS order), read after it; skipped when it repeats the title
  part("achievements", () => {
    const ag = $("#achGrid"); if (!ag) return;
    ag.innerHTML = achievements.map((a, i) => `
    <article class="ach reveal tier-${esc(a.tier)}" style="--i:${i}">
      <div class="ach-icon" aria-hidden="true"><svg viewBox="0 0 32 32">${ICON[a.icon] || ICON.trophy}</svg>${a.times ? `<span class="ach-x">×${esc(a.times)}</span>` : ""}</div>
      <div class="ach-body">
        <h3>${esc(a.title)}</h3>
        ${lab(a) !== a.title ? `<span class="ach-label">${esc(lab(a))}</span>` : ""}
        ${a.detail ? `<p>${esc(a.detail)}</p>` : ""}
      </div>
      ${a.when ? `<span class="ach-when">${esc(a.when)}</span>` : ""}
    </article>`).join("");
  });

  /* ---------- résumé builds ---------- */
  part("résumé", () => {
    const b = $("#builds"); if (!b) return;
    b.style.setProperty("--n", P.resume.length);
    b.innerHTML = P.resume.map((r, i) => `
    <article class="build build-${esc(r.engine)} reveal" id="cv-${esc(String(r.engine || i).toLowerCase())}" style="--i:${i}">
      <span class="build-glyph" aria-hidden="true" data-nosnippet>${esc(LANG[r.engine] || "")}</span>
      <div class="build-top">
        <span class="engine-tag ${engineClass(r.engine)}">${engineTag(r.engine)}</span>
        <span class="build-select" aria-hidden="true" data-nosnippet><span class="bs-idle">BUILD ${String(i + 1).padStart(2, "0")}</span><span class="bs-on"><i>▸</i> SELECT</span></span>
      </div>
      <h3>${esc(r.label)}</h3>
      <p class="build-role">${esc(r.role)}</p>
      ${r.bestFor ? `<p class="build-best">${esc(r.bestFor)}</p>` : ""}
      <p class="build-lead">${esc(fill(r.lead))}</p>
      <div class="build-actions">
        <a class="btn btn-primary btn-sm build-view" href="${url(r.file)}" ${ext}>${label(`View ${r.short || "CV"} (PDF${r.size ? `, ${r.size}` : ""})`, "", "↗")}</a>
        <a class="btn btn-ghost btn-sm" href="${url(r.file)}" download>${label("Download", ` the ${r.short || "CV"} (PDF)`, "", "⤓")}</a>
      </div>
    </article>`).join("");
    // the whole card selects its build: a click anywhere but a link opens that CV, like its View button (text can still be selected)
    b.addEventListener("click", e => {
      const card = e.target.closest?.(".build");
      if (!card || e.target.closest("a, button") || String(getSelection?.() || "")) return;
      $(".build-view", card)?.click();
    });
  });

  /* ---------- pointer: panel spotlight + card tilt, one read per move ---------- */
  if (canHover) {
    let tilted = null;
    const untilt = () => { if (tilted) { tilted.style.transform = ""; tilted.classList.remove("is-tilting"); tilted = null; } };
    document.addEventListener("pointermove", e => {
      const el = e.target.closest?.(".card, .build"), card = el && !reduce && el.matches(".card") ? el : null;
      if (tilted !== card) untilt();
      if (!el) return;
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", `${e.clientX - r.left}px`); el.style.setProperty("--my", `${e.clientY - r.top}px`);
      if (card) {
        const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        card.style.transform = `perspective(900px) rotateY(${(x * 6).toFixed(2)}deg) rotateX(${(-y * 6).toFixed(2)}deg) translateY(-4px)`; card.classList.add("is-tilting"); tilted = card;
      }
    }, { passive: true });
    document.addEventListener("pointerout", e => { if (tilted && !tilted.contains(e.relatedTarget)) untilt(); }, { passive: true });
  }

  /* ---------- reveal on scroll ---------- */
  // what scrolls in together is staggered in reading order (row by row, then by column), 60 ms apart and at most 240 ms.
  // Cards and awards in the outer columns slide in from their own side: colDx reads the real columns (none on one column)
  const reveals = $$(".reveal");
  colDx = () => ["#gameGrid", "#achGrid"].forEach(sel => {
    const box = $(sel), waiting = box ? $$(":scope > .reveal:not(.is-in)", box) : []; if (!waiting.length) return;
    const lefts = [...new Set([...box.children].filter(c => !c.classList.contains("is-hidden")).map(c => c.offsetLeft))].sort((a, b) => a - b);
    waiting.forEach(c => {
      const i = lefts.indexOf(c.offsetLeft), dx = lefts.length < 2 || i < 0 ? 0 : i === 0 ? -40 : i === lefts.length - 1 ? 40 : 0;
      if (dx) c.style.setProperty("--dx", `${dx}px`); else c.style.removeProperty("--dx");
    });
  });
  const showAll = () => reveals.forEach(el => el.classList.add("is-in"));
  if (typeof IntersectionObserver === "undefined") showAll();
  else try {
    const io = new IntersectionObserver(es => {
      const ins = es.filter(e => e.isIntersecting).map(e => e.target).sort((a, b) => docTop(a) - docTop(b) || a.offsetLeft - b.offsetLeft);
      ins.forEach((el, k) => {
        const d = reduce ? 0 : Math.min(k, 4) * 60;
        el.style.setProperty("--d", `${d}ms`); el.classList.add("is-in"); io.unobserve(el);
        // once the entrance has played, cards and builds drop the slow entrance transition and its delay so hover stays snappy,
        // and skill panels drop their chip stagger (1000 ms: longer than the slowest entrance, the .7 s CV fan)
        setTimeout(() => {
          if (el.matches(".card, .build")) { el.classList.remove("reveal", "is-in"); el.style.removeProperty("--d"); el.style.removeProperty("--dx"); }
          else if (el.matches(".skill")) el.classList.add("is-settled");
        }, 1000 + d);
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach(el => io.observe(el));
  } catch (e) { console.error("[portfolio] the scroll-in reveals failed, so everything is shown at once:", e); showAll(); }   // never leave a section invisible

  /* ---------- stat counters ---------- */
  const statsEl = $(".stats");
  if (statsEl && typeof IntersectionObserver !== "undefined") {
    const statIO = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return; statIO.disconnect();
      if (reduce) return;
      $$("dd[data-count]", statsEl).forEach((dd, k) => {
        const n = +dd.dataset.count, suf = dd.dataset.suffix || "", t0 = performance.now();
        // counting 0 → 3 reads as a glitch: a small number gets one bump instead
        if (n < 10) { dd.animate?.([{ transform: "none" }, { transform: "scale(1.18)", offset: .35 }, { transform: "none" }], { duration: 450, delay: 200 + k * 90, easing: "cubic-bezier(.3,1.3,.5,1)" }); return; }
        const step = t => { const k = reduce ? 1 : clamp((t - t0) / 1100); dd.textContent = Math.round(n * (1 - Math.pow(1 - k, 3))) + suf; if (k < 1) requestAnimationFrame(step); };   // the switch mid-count jumps to the total
        requestAnimationFrame(step);
      });
    }, { threshold: .6 });
    statIO.observe(statsEl);
  }

  /* ---------- scroll engine: one rAF frame reads every rect first, then only writes ---------- */
  const xp = $(".xp"), xpFill = $(".xp-fill"), runner = $(".xp-runner"), footer = $(".footer");
  // checkpoints on the progress bar, one per section in the menu, lit once passed. They stay under reduced motion,
  // like the fill: they only mark the scroll position
  const tickSecs = links ? $$("a", links).map(a => document.getElementById(a.getAttribute("href").slice(1))).filter(Boolean) : [];
  const ticks = xp ? tickSecs.map(() => { const t = document.createElement("i"); t.className = "xp-tick"; xp.insertBefore(t, runner); return t; }) : [];
  const heroIn = $(".hero-inner"), featSec = $("#featured"), featMedia = featCard && $(".featured-media", featCard), featImg = featMedia && $("img", featMedia);
  const pin = $("#artPin"), sticky = $(".art-sticky"), track = $("#artTrack"), artSec = $("#art"), artCards = track ? $$(".art", track) : [];
  const tl = $("#timeline"), tlItems = tl ? $$(".tl", tl) : [];
  const pImgs = $$(".card-media img");
  $$(".section-head[data-word]").forEach(h => {
    const w = document.createElement("span"); w.className = "bgword"; w.setAttribute("aria-hidden", "true"); w.setAttribute("data-nosnippet", "");
    w.textContent = `${h.dataset.word} · ${h.dataset.word}`; h.prepend(w);
  });
  const bgWords = $$(".bgword");
  const ART_SPEED = 1.6;   // px of sideways gallery travel per px of vertical scroll
  const TL_NODE = 24;      // px from a quest-log item's top to its node (.tl::before top: 22px)
  let travel = 0, lastY = scrollY, runStop = 0, raf = 0, xpW = 0, runW = 0, cardGeo = [], tlTops = [], heroSpare = 0;
  let tickAt = [], tlCap = 1, lastFrameT = 0, runPace = "", printing = false;
  const lastDone = tlItems.map(li => !li.classList.contains("is-progress")).lastIndexOf(true);   // the quest log's last completed course

  const layout = () => {   // measurements that only change on resize, font load or layout: cached for frame()
    xpW = xp ? xp.clientWidth : innerWidth; runW = runner ? runner.offsetWidth : 0;
    tlTops = tlItems.map(li => li.offsetTop + TL_NODE);
    // how far the hero's content runs below the first screen (zoomed in, or a phone): the fade waits until it has all been on screen
    heroSpare = heroIn ? Math.max(0, docTop(heroIn) + heroIn.offsetHeight - innerHeight) : 0;
    // phones and touch screens skip the per-frame image parallax and sliding words: less work per frame, nothing lost
    const wasLite = lite; lite = !canHover || innerWidth < 760;
    if (lite && !wasLite) { [featImg, ...pImgs].forEach(i => i?.style.removeProperty("--py")); bgWords.forEach(w => { w.style.transform = ""; }); }
    pinned = !reduce && !printing && !!(pin && track && artSec) && innerWidth >= 760 && innerHeight >= 520;   // 760 = the CSS breakpoint where the art row becomes a phone strip
    artSec?.classList.toggle("is-pinned", pinned);
    if (!pinned) {
      if (pin) pin.style.height = ""; if (track) track.style.transform = "";
      artCards.forEach(c => ["--ry", "--sc", "--lift"].forEach(v => c.style.removeProperty(v)));
    } else {
      travel = Math.max(0, track.scrollWidth - innerWidth);
      pin.style.height = `${(sticky ? sticky.offsetHeight : innerHeight) + travel / ART_SPEED}px`;   // the sticky stage is 100svh, so size the pin from it
      cardGeo = artCards.map(c => c.offsetLeft + c.offsetWidth / 2);   // card centres along the untransformed track
    }
    // after the pin height: checkpoint positions along the bar, and where the quest line stops filling (its last completed node)
    const max = document.documentElement.scrollHeight - innerHeight;
    tickAt = tickSecs.map(s => (max > 0 ? clamp((docTop(s) - 80) / max) : 0));
    ticks.forEach((t, i) => { t.style.left = `${(tickAt[i] * 100).toFixed(2)}%`; });
    tlCap = lastDone < 0 ? 0 : lastDone === tlItems.length - 1 || !tl ? 1 : clamp(tlTops[lastDone] / Math.max(1, tl.offsetHeight));
    colDx();
  };

  const frame = () => {
    raf = 0;
    // ---- read
    const y = scrollY, vh = innerHeight, vw = innerWidth, max = document.documentElement.scrollHeight - vh;
    const dy = y - lastY; lastY = y;
    const now = performance.now(), v = dy / clamp(now - lastFrameT, 8, 50) * 16.67; lastFrameT = now;   // scroll speed, px per 60 Hz frame
    const p = max > 0 ? clamp(y / max) : 0;
    const fr = !reduce && featSec ? featSec.getBoundingClientRect() : null;
    const mr = fr && featMedia && !lite ? featMedia.getBoundingClientRect() : null;
    const imgRects = reduce || lite ? [] : pImgs.map(img => img.parentElement.getBoundingClientRect());
    const wordRects = reduce || lite ? [] : bgWords.map(w => w.parentElement.getBoundingClientRect());
    const pr = pinned ? pin.getBoundingClientRect() : null;
    const tr = !reduce && tl ? tl.getBoundingClientRect() : null;
    // ---- write
    nav?.classList.toggle("is-scrolled", y > 30);
    if (xpFill) xpFill.style.transform = `scaleX(${p.toFixed(4)})`;   // the progress bar is the one thing that moves under reduced motion
    xp?.classList.toggle("is-done", p > .995);
    ticks.forEach((t, i) => t.classList.toggle("is-passed", p >= tickAt[i] - .0005));
    if (reduce) return;   // every effect below is off under reduced motion: add new scroll effects below this line
    if (p > .995 && footer && !footer.classList.contains("is-clear")) footer.classList.add("is-clear");   // STAGE CLEAR pops once
    if (runner) runner.style.transform = `translate3d(${(p * Math.max(0, xpW - runW - 24)).toFixed(1)}px, 0, 0)`;   // stops beside the flag
    if (dy && runner) {
      runner.classList.add("is-running"); runner.classList.toggle("is-back", dy < 0);
      clearTimeout(runStop); runStop = setTimeout(() => runner.classList.remove("is-running"), 160);
      const pace = (Math.round(clamp(.3 - Math.abs(v) * .006, .12, .3) * 50) / 50).toFixed(2);   // faster scrolling, quicker steps (20 ms steps)
      if (pace !== runPace) { runner.style.setProperty("--run", `${pace}s`); runPace = pace; }
    }

    // the hero drifts and fades once its last line has been on screen (heroSpare), so a tall zoomed or phone hero is read
    // in full first. It stays in the accessibility tree: faded links only stop taking clicks, and focusing one brings it back
    if (heroIn && y < heroSpare + vh * 1.3) {
      const s = Math.max(0, y - heroSpare), h = clamp(s / vh);
      heroIn.style.transform = s ? `translate3d(0, ${(s * .38).toFixed(1)}px, 0)` : "";
      heroIn.style.opacity = s ? (1 - h * 1.25).toFixed(3) : "";
      heroIn.style.pointerEvents = h >= .6 ? "none" : "";
    }
    if (fr && featCard) {   // featured card tilts up into place, fully settled by the time its top reaches mid-screen
      const k = clamp(1 - (fr.top - vh * .45) / (vh * .5));
      if (k < 1) {
        featCard.style.transform = `perspective(1400px) rotateX(${((1 - k) * 6).toFixed(2)}deg) scale(${(.97 + .03 * k).toFixed(4)})`;
        featCard.style.opacity = (.55 + .45 * k).toFixed(3);
      } else if (featCard.style.transform) { featCard.style.transform = ""; featCard.style.opacity = ""; }
      // the image drifts by its own position, at most the 6% it overhangs the box at each end, so no edge ever shows
      if (featImg && mr) featImg.style.setProperty("--py", `${(((mr.top + mr.height / 2) - vh / 2) / vh * -mr.height * .12).toFixed(1)}px`);
    }
    if (!lite) pImgs.forEach((img, i) => {   // card images drift against the scroll
      const r = imgRects[i]; if (r.bottom < 0 || r.top > vh) return;
      img.style.setProperty("--py", `${(((r.top + r.height / 2) - vh / 2) / vh * -r.height * .14).toFixed(1)}px`);
    });
    if (!lite) bgWords.forEach((w, i) => {   // giant outline words slide sideways (gently: about a tenth of the screen per screen scrolled)
      const r = wordRects[i]; if (r.bottom < -300 || r.top > vh + 300) return;
      w.style.transform = `translate3d(${(((r.top - vh / 2) / vh) * 10).toFixed(2)}vw, 0, 0)`;
    });
    if (pinned && travel > 0) {   // 3D art: vertical scroll drives a sideways gallery; the swing is kept small (±8°, 95%, 16 px)
      const k = clamp(-pr.top / (travel / ART_SPEED)), x = k * travel;
      track.style.transform = `translate3d(${(-x).toFixed(1)}px, 0, 0)`;
      artCards.forEach((c, i) => {
        const d = (cardGeo[i] - x - vw / 2) / vw;
        c.style.setProperty("--ry", `${clamp(-d * 8, -8, 8).toFixed(2)}deg`);
        c.style.setProperty("--sc", (1 - Math.min(.05, Math.abs(d) * .06)).toFixed(3));
        c.style.setProperty("--lift", `${Math.min(16, Math.abs(d) * 14).toFixed(1)}px`);
      });
    }
    if (tr) {   // quest log: each node lights as you pass it (and pings the first time); the line fills up to the last completed course
      const k = clamp((vh * .62 - tr.top) / tr.height), lim = k * tr.height;
      tl.style.setProperty("--fill", Math.min(k, tlCap).toFixed(4));
      tlItems.forEach((li, i) => {
        const lit = tlTops[i] < lim; li.classList.toggle("is-lit", lit);
        if (lit && !li.classList.contains("was-lit")) li.classList.add("was-lit");
      });
    }
  };
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener("scroll", kick, { passive: true });
  let resizeRaf = 0;
  addEventListener("resize", () => {   // one throttled resize path for the hero viewport and the engine
    if (!resizeRaf) resizeRaf = requestAnimationFrame(() => { resizeRaf = 0; if (sizeGfx() && (reduce || saveData)) paint(0, 0); layout(); kick(); });
  });
  addEventListener("load", () => { layout(); kick(); });
  // printing (or "Save as PDF"): unpin the gallery for the print layout, and put it back afterwards
  addEventListener("beforeprint", () => { printing = true; layout(); });
  addEventListener("afterprint", () => { printing = false; layout(); kick(); });
  document.fonts?.ready?.then(() => { layout(); kick(); });

  // keyboard focus inside the pinned gallery scrolls the page (in one step) until that card is in view
  track?.addEventListener("focusin", e => {
    const i = artCards.indexOf(e.target.closest?.(".art")); if (!pinned || !travel || i < 0) return;
    const top = pin.getBoundingClientRect().top + scrollY;
    instantly(() => scrollTo({ top: top + clamp(cardGeo[i] - innerWidth / 2, 0, travel) / ART_SPEED }));
  });
  // Tab or Shift+Tab into a faded hero scrolls it back into full view, so focus never lands on a see-through link
  heroIn?.addEventListener("focusin", e => {
    if (reduce || scrollY <= heroSpare + innerHeight * .3) return;
    instantly(() => scrollTo({ top: Math.max(0, Math.min(heroSpare, docTop(e.target) - 96)) }));
  });

  /* ---------- reduced motion can change while the page is open ---------- */
  const onReduce = () => {
    reduce = reduceMQ.matches || calm;
    syncMotion();
    if (reduce) {   // drop every scroll-driven style so the page settles into its static layout
      if (heroIn) { heroIn.style.transform = ""; heroIn.style.opacity = ""; heroIn.style.pointerEvents = ""; }
      if (runner) { runner.style.transform = ""; runner.style.removeProperty("--run"); runPace = ""; runner.classList.remove("is-running", "is-back"); }
      if (closing) finishClose();
      compileAt = -1e9; $(".compile-scan")?.remove();
      if (featCard) { featCard.style.transform = ""; featCard.style.opacity = ""; }
      [featImg, ...pImgs].forEach(i => i?.style.removeProperty("--py"));
      bgWords.forEach(w => { w.style.transform = ""; });
      tl?.style.removeProperty("--fill"); tlItems.forEach(li => li.classList.remove("is-lit"));
      if (grid) $$(".card", grid).forEach(c => { c.style.transform = ""; c.classList.remove("is-tilting"); c.getAnimations?.().forEach(a => a.finish()); });
      cx = cy = -1e4; ring = 0;
      stopTyper(); if (typer) typer.textContent = words[0];
      tw = 0; ti = words[0].length; tdel = true;   // a later restart begins from the first word
      paint(0, 0);
    }
    layout(); kick(); heroFx();
  };
  if (reduceMQ.addEventListener) reduceMQ.addEventListener("change", onReduce); else reduceMQ.addListener?.(onReduce);
  motionBtn?.addEventListener("click", () => {   // the page's own switch: remembered on this device, applied through the same path
    calm = !calm; store.set("motion", calm ? "reduce" : "");
    onReduce();
  });

  /* ---------- cues: PRESS START blinks and "keep scrolling" nudges the first time each is fully on screen, not on page load ---------- */
  const cues = $$(".press, .art-hint");
  if (typeof IntersectionObserver === "undefined") cues.forEach(c => c.classList.add("is-cued"));
  else {
    const cio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("is-cued"); cio.unobserve(e.target); } }), { threshold: 1 });
    cues.forEach(c => cio.observe(c));
  }
  // iOS Safari only shows :active (the pressed look) on pages that listen for touches
  addEventListener("touchstart", () => {}, { passive: true });

  /* ---------- the end of the page: STAGE CLEAR, counted from the data ---------- */
  part("footer", () => {
    const sc = $("#stageClear"); if (!sc) return;
    const n = (k, one, many = `${one}s`) => `${k} ${k === 1 ? one : many}`;
    const podium = achievements.filter(a => a.tier === "gold" || a.tier === "silver").reduce((s, a) => s + (+a.times || 1), 0);   // 1st and 2nd places
    const counts = [games.length && n(games.length, "game project"), art.length && `${n(art.length, "piece")} of 3D art`,
      podium && n(podium, "podium finish", "podium finishes"), P.resume.length && n(P.resume.length, "CV")].filter(Boolean);
    sc.innerHTML = `<span class="sc-title" aria-hidden="true" data-nosnippet>STAGE CLEAR</span>${counts.length ? `<span><span class="vh">End of page: </span>${esc(counts.join(" · "))}</span>` : ""}<a href="#top"><span aria-hidden="true">▲</span> Back to top</a>`;
  });

  /* ---------- secrets: a hello in the console, and ↑ ↑ ↓ ↓ ← → ← → B A on the page ---------- */
  if (haveData) console.info("%c▶ PLAYER 2 HAS ENTERED THE CONSOLE", "font: 600 13px monospace; color: #94d86a",
    `\nNo framework, no build step: plain HTML, CSS and JavaScript.${P.links.github ? `\nSource for the projects on this page: ${P.links.github}` : ""}\npsst: try ↑ ↑ ↓ ↓ ← → ← → B A on the page.`);
  const KONAMI = ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight", "ArrowLeft", "ArrowRight", "b", "a"];
  const toast = document.createElement("p");   // a polite status message, never focused; empty while hidden
  toast.className = "toast"; toast.id = "toast"; toast.setAttribute("role", "status"); document.body.append(toast);
  let kPos = 0, toastT = 0;
  const hideToast = () => { clearTimeout(toastT); toast.classList.remove("is-on"); toastT = setTimeout(() => { toast.textContent = ""; }, 300); };
  const notice = (html, ms = 6000) => { clearTimeout(toastT); toast.innerHTML = html; toast.classList.add("is-on"); toastT = setTimeout(hideToast, ms); };   // shown, never focused
  const secret = () => {   // a "compile": one scan line sweeps down the screen and every wire in the hero fires at once. It is motion, so under reduced motion only the message shows
    if (!reduce) {
      compileAt = performance.now(); startGfx();
      $(".compile-scan")?.remove();
      const scan = document.createElement("div"); scan.className = "compile-scan"; scan.setAttribute("aria-hidden", "true");
      scan.addEventListener("animationend", () => scan.remove()); document.body.append(scan);
      setTimeout(() => scan.remove(), 2000);   // in case animationend never comes
    }
    notice(`<b>SECRET FOUND</b> ${reduce ? "Cheat code accepted." : "Compiling… Build succeeded: 0 errors, 0 warnings."} No extra lives here, but every project shown here has its source on GitHub.`);
  };
  document.addEventListener("keydown", e => {   // never blocks a key: the arrows still scroll
    if (e.key === "Escape" && toast.classList.contains("is-on")) { hideToast(); return; }
    if (isOpen() || e.ctrlKey || e.metaKey || e.altKey || e.target.closest?.("input, textarea, select, [contenteditable]")) { kPos = 0; return; }
    const k = String(e.key || "").length === 1 ? e.key.toLowerCase() : e.key;
    kPos = k === KONAMI[kPos] ? kPos + 1 : k === "ArrowUp" ? (kPos === 2 ? 2 : 1) : 0;
    if (kPos === KONAMI.length) { kPos = 0; secret(); }
  });

  /* ---------- start ---------- */
  if (reduce || saveData) paint(0, 0);
  layout(); frame();
  let userMoved = false;
  ["wheel", "touchstart", "keydown"].forEach(t => addEventListener(t, () => { userMoved = true; }, { once: true, passive: true }));
  const f0 = hashFilter(location.hash);
  if (f0) {   // filter right away; scroll once the fonts have settled the layout, unless the visitor has already moved
    applyFilter(f0);
    (document.fonts?.ready || Promise.resolve()).then(() => { if (!userMoved && scrollY < 50) showFilter(f0, "arrive"); });
  } else route();
  heroFx();
  window.portfolioReady = games.length > 0;   // index.html shows the plain-HTML essentials when this is missing or false
})();
