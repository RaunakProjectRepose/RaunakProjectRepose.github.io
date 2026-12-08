(() => {
  "use strict";
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (s = "") => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const safeUrl = (u = "") => (/^\s*[a-z][\w+.-]*:/i.test(u) && !/^\s*(https?|mailto):/i.test(u) ? "#" : String(u));   // http(s), mailto and relative links only
  const url = u => esc(safeUrl(u));
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const list = v => (Array.isArray(v) ? v : v ? [v] : []);
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const setText = (sel, t) => { const el = $(sel); if (el) el.textContent = t; return el; };
  // each section renders inside part(): one bad entry in data.js logs an error instead of blanking everything below it
  const part = (name, fn) => { try { fn(); } catch (e) { console.error(`[portfolio] the ${name} section failed to render:`, e); } };
  const warn = msg => console.warn(`[portfolio] data.js: ${msg}`);
  const ext = 'target="_blank" rel="noopener"', extMe = 'target="_blank" rel="me noopener"';
  const vh = t => `<span class="vh">${esc(t)}</span>`;                    // read by screen readers, not shown
  const arrow = c => `<span aria-hidden="true">${c}</span>`;               // ↗ / ↓ are decoration, not part of a link's name
  const label = (text, more = "", arr = "") => `<span>${esc(text)}${more ? vh(more) : ""}${arr ? " " + arrow(arr) : ""}</span>`;

  const reduceMQ = matchMedia("(prefers-reduced-motion: reduce)");
  let reduce = reduceMQ.matches;
  const canHover = matchMedia("(hover: hover)").matches;

  /* ---------- data: a missing list becomes [], and likely mistakes are reported in the console ---------- */
  const P = typeof PROFILE === "object" && PROFILE ? PROFILE : {};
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

  const byId = id => games.find(g => g.id === id);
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
  const THUMB_W = [640, 960, 1280];
  // `sizes` follow the CSS layout: one card column up to 760 px, two up to 1083 px, three at the 1200 px max width;
  // the featured image stacks at 900 px (see css/style.css RESPONSIVE).
  const SIZES = { card: "(max-width: 760px) 100vw, (max-width: 1083px) 50vw, 380px", feat: "(max-width: 900px) 100vw, 710px",
                  hero: "(max-width: 1000px) 100vw, 960px", shot: "(max-width: 600px) 100vw, 240px" };
  const smallOf = src => (/^assets\/screenshots\/.+\.(jpe?g|png)$/i.test(src) ? THUMB_W.map(w => [src.replace(/([^/]+)\.\w+$/, `thumb/$1-${w}.webp`), w])
    : /^assets\/art\/.+-card\.jpe?g$/i.test(src) ? [[src.replace(/\.\w+$/, ".webp")]] : null);
  const imgTag = (src, alt, { sizes = "", lazy = true, fallback = "", extra = "" } = {}) => {
    const v = smallOf(src), set = v && v.length > 1 ? v.map(([u, w]) => `${encodeURI(u)} ${w}w`).join(", ") : "";
    return `<img src="${url(v ? v[Math.min(1, v.length - 1)][0] : src)}"${set ? ` srcset="${esc(set)}" sizes="${sizes}"` : ""}${v ? ` data-full="${url(src)}"` : ""}` +
      `${fallback && fallback !== src ? ` data-fallback="${url(fallback)}"` : ""} alt="${esc(alt)}"${lazy ? ' loading="lazy"' : ""} decoding="async"${extra}>`;
  };
  // a missing small copy falls back to the original file, and a missing original to the game's drawn cover
  document.addEventListener("error", e => {
    const i = e.target; if (!i || i.tagName !== "IMG") return;
    const next = i.dataset.full || i.dataset.fallback; if (!next) return;
    delete i.dataset[i.dataset.full ? "full" : "fallback"];
    i.removeAttribute("srcset"); i.src = next;
  }, true);
  // screenshots: "path" (made as described by the game's mediaKind) or { src, kind } for an image made another way
  const shotOf = (g, s) => (typeof s === "string" ? { src: s, kind: g.mediaKind || "" } : { src: s?.src || "", kind: s?.kind ?? g.mediaKind ?? "" });
  const cardShot = g => (g.thumb ? shotOf(g, g.thumb) : g.screenshots.length ? shotOf(g, g.screenshots[0]) : { src: g.cover || "", kind: "" });
  const altFor = (g, s, n) => `${g.title}${n ? ` image ${n}` : ""}${s.kind ? ` (${s.kind})` : ""}`;

  /* ---------- page hooks ---------- */
  const modal = $("#modal"), mbody = $("#modalBody"), grid = $("#gameGrid"), featCard = $("#featuredCard");
  const nav = $("#nav"), toggle = $("#navToggle"), links = $("#navLinks");
  const isOpen = () => !!modal && !modal.hidden;
  const chips = $$(".filters .chip");
  const hashFilter = h => chips.find(c => c.dataset.filter !== "all" && "#" + c.dataset.filter.toLowerCase() === String(h).toLowerCase())?.dataset.filter;
  const feat = games.find(g => g.featured) || games[0];
  const gridGames = games.filter(g => g !== feat);

  /* ---------- profile bindings ---------- */
  const baseTitle = P.name && P.role ? `${P.name} — ${P.role}` : document.title;
  part("profile", () => {
    document.title = baseTitle;
    $$("[data-bind]").forEach(el => { const v = P[el.dataset.bind]; if (v && typeof v === "string") el.textContent = v; });
    const initial = (P.name || "R").charAt(0).toUpperCase();
    $$("#avatarInitial, .brand-mark").forEach(el => { el.textContent = initial; });
    [["#heroGithub", P.links.github], ["#heroLinkedin", P.links.linkedin]].forEach(([s, h]) => { const a = $(s); if (a) { if (h) a.href = safeUrl(h); else a.remove(); } });
    $$("[data-cv]").forEach(a => { const r = cvFor(a.dataset.cv); if (r) { a.href = safeUrl(r.file); a.innerHTML = label(`${r.short || r.label} (PDF)`, "", "↗"); } else a.remove(); });
    setText("#heroMeta", [P.education, P.locationShort, availFrom && `${P.seeking ? P.seeking + " " : ""}${availFrom}`].filter(Boolean).join(" · "));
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

  /* ---------- hero: starfield + typer, both idle unless the hero is on screen, the tab is visible and no modal is open ---------- */
  const cv = $("#starfield"), ctx = cv?.getContext?.("2d");
  let stars = [], W = 0, H = 0, DPR = 0, mx = 0, my = 0, starRaf = 0, lastT = 0, heroVisible = true;
  let warp = 0, warpTarget = 0, lastScrollAt = 0;
  const STAR_AREA = 3500;   // one star per 3,500 px² of hero
  const BRIGHT = "rgb(160,245,255)", DIM = "rgb(220,225,255)";
  const sizeStars = () => {   // true when the canvas changed size; resizes keep the same sky, stretched
    if (!ctx) return false;
    const dpr = Math.min(devicePixelRatio || 1, 2), w = cv.clientWidth, h = cv.clientHeight;
    if (w === W && h === H && dpr === DPR) return false;
    stars.forEach(s => { if (W) s.x *= w / W; if (H) s.y *= h / H; });
    W = w; H = h; DPR = dpr;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = Math.round(W * H / STAR_AREA);
    while (stars.length < n) stars.push({ x: Math.random() * W, y: Math.random() * H, z: Math.random() * .9 + .1, t: Math.random() * 6 });
    stars.length = n;
    stars.sort((a, b) => a.z - b.z);   // dim stars first, so fillStyle changes once per frame
    return true;
  };
  const paint = (t, k) => {   // k = frames elapsed at 60 fps; k = 0 paints a still sky (reduced motion)
    if (!ctx) return;
    ctx.clearRect(0, 0, W, H);
    if (k) {
      if (performance.now() - lastScrollAt > 90) warpTarget = 0;
      warp += (warpTarget - warp) * (1 - Math.pow(.88, k));
    }
    let cur = "";
    for (const s of stars) {
      if (k) {
        s.y += (s.z * .25 - warp * s.z * 22) * k;
        if (s.y > H) { s.y = 0; s.x = Math.random() * W; } else if (s.y < 0) { s.y = H; s.x = Math.random() * W; }
      }
      const x = s.x - mx * 40 * s.z, y = s.y - my * 40 * s.z, len = k ? Math.abs(warp) * 34 * s.z : 0;
      const c = s.z > .8 ? BRIGHT : DIM; if (c !== cur) ctx.fillStyle = cur = c;
      ctx.globalAlpha = k ? .35 + .65 * Math.abs(Math.sin(t / 900 + s.t)) * s.z : .35 + .45 * s.z;
      ctx.fillRect(x, warp < 0 ? y - len : y, s.z * 2, s.z * 2 + len);
    }
    ctx.globalAlpha = 1;
  };
  const heroLive = () => !reduce && heroVisible && !isOpen() && !document.hidden;
  const starsOn = () => !!ctx && heroLive();
  const loop = t => {
    starRaf = 0;
    if (!starsOn()) { lastT = 0; return; }
    const k = lastT ? clamp((t - lastT) / 16.667, 0, 4) : 1; lastT = t;   // motion per unit of time, not per frame (120/144 Hz screens)
    paint(t, k);
    starRaf = requestAnimationFrame(loop);
  };
  const startStars = () => { if (!starRaf && starsOn()) starRaf = requestAnimationFrame(loop); };
  sizeStars();
  addEventListener("pointermove", e => { if (reduce || !W) return; mx = e.clientX / W - .5; my = e.clientY / H - .5; }, { passive: true });

  const typer = $("#typer"), words = list(P.typer).length ? list(P.typer) : [typer?.textContent || "games"];
  let tw = 0, ti = words[0].length, tdel = true, typerT = 0;
  const typerOn = () => !!typer && words.length > 1 && heroLive();
  const tick = () => {
    typerT = 0;
    if (!typerOn()) return;
    const w = words[tw];
    typer.textContent = w.slice(0, ti);
    if (tdel) { ti--; if (ti < 0) { tdel = false; tw = (tw + 1) % words.length; ti = 0; } }
    else { ti++; if (ti > words[tw].length) { tdel = true; typerT = setTimeout(tick, 1800); return; } }
    typerT = setTimeout(tick, tdel ? 45 : 85);
  };
  const startTyper = delay => { if (!typerT && typerOn()) typerT = setTimeout(tick, delay); };
  const stopTyper = () => { clearTimeout(typerT); typerT = 0; };
  let typerDelay = 2200;   // first run waits a moment; later resumes are quicker
  const heroFx = () => {
    if (typerOn()) { startTyper(typerDelay); typerDelay = 700; } else stopTyper();
    startStars();
  };
  if (cv && typeof IntersectionObserver !== "undefined") {
    new IntersectionObserver(es => { heroVisible = es[es.length - 1].isIntersecting; heroFx(); }).observe(cv);   // newest entry wins
  }
  document.addEventListener("visibilitychange", heroFx);

  /* ---------- nav ---------- */
  const setMenu = o => { links?.classList.toggle("is-open", o); toggle?.setAttribute("aria-expanded", o); };
  toggle?.addEventListener("click", () => setMenu(!links?.classList.contains("is-open")));
  links?.addEventListener("click", e => { if (e.target.closest("a")) setMenu(false); });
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
      g.play && btn("btn-primary", url(g.play), ext, label(g.playKind === "download" ? "⤓ Download the build" : where === "modal" ? "▶ Play in browser" : "▶ Play", ` ${g.title}`)),
      g.video && where !== "modal" && btn("btn-ghost", `#game/${id}`, `data-open="${id}"`, label("▶ Watch", ` the ${g.title} video`)),
      g.video && where === "modal" && !embed(g.video, g.title) && btn("btn-ghost", url(g.video), ext, label("▶ Watch the clip", ` of ${g.title}`, "↗")),
      g.repo && btn("btn-ghost", url(g.repo), ext, label(where === "modal" ? "GitHub source" : "Source", ` code for ${g.title}`, "↗")),
      where === "card" && g.repo && g.code[0] && btn("btn-ghost btn-code", url(blob(g, g.code[0][1])), `${ext} title="Key file: ${esc(g.code[0][1])}"`, label(g.code[0][0], ` (${g.title})`, "↗")),
      where !== "card" && g.devlog?.href && btn("btn-ghost", url(g.devlog.href), ext, label(`Dev log${g.devlog.days ? ` · ${g.devlog.days} days` : ""}`, ` for ${g.title}`, "↗")),
      cv && btn("btn-ghost", url(cv.file), ext, label(`${cv.short || cv.label} (PDF)`, "", "↗"))
    ].filter(Boolean).join("");
  };
  const originTag = g => (g.course ? `<span class="origin-tag">${esc(providerOf(g) ? `${providerOf(g)} course` : "Course project")}</span>`
    : g.original ? `<span class="origin-tag origin-own">Original</span>` : "");

  /* ---------- featured ---------- */
  const featLCP = /^#featured$/i.test(location.hash) || (!!feat && hashFilter(location.hash) === feat.engine);   // only then is its image the first big paint
  part("featured project", () => {
    if (!feat || !featCard) return;
    const shot = cardShot(feat);
    if (feat.accent) featCard.style.setProperty("--accent", feat.accent);
    setText("#featuredKicker", feat.original ? "// original work" : "// featured project");
    featCard.innerHTML = `
    <div class="featured-media" data-open="${esc(feat.id)}">
      ${imgTag(shot.src, altFor(feat, shot), { sizes: SIZES.feat, lazy: false, fallback: feat.cover, extra: featLCP ? ' fetchpriority="high"' : "" })}
      ${shot.kind ? `<span class="media-kind">${esc(shot.kind)}</span>` : ""}
    </div>
    <div class="featured-body">
      <div class="badge-row">
        <span class="badge badge-star">★ Featured${feat.original ? " · Original project" : ""}</span>
        <span class="engine-tag ${engineClass(feat.engine)}">${engineTag(feat.engine, feat.version)}</span>
        <span class="badge">${esc([feat.dim, feat.genre].filter(Boolean).join(" · "))}</span>
      </div>
      <h2 class="featured-title">${esc(feat.title)}</h2>
      <p class="card-blurb">${esc(feat.blurb)}</p>
      ${feat.scope ? `<p class="feat-scope">${esc(feat.scope)}</p>` : ""}
      <ul class="mini-list">${feat.features.slice(0, 4).map(f => `<li>${esc(f)}</li>`).join("")}</ul>
      <div class="modal-actions">${actions(feat, "feat")}</div>
    </div>`;
  });

  /* ---------- game grid ---------- */
  const TECH_SKIP = /^(Unity( \d+)?|C#|C\+\+|Unreal Engine( \d+(\.\d+)?)?)$/;   // already said by the engine tag
  part("project grid", () => {
    if (!grid) return;
    grid.innerHTML = gridGames.map(g => { const shot = cardShot(g); return `
    <article class="card reveal"${g.accent ? ` style="--accent:${esc(g.accent)}"` : ""} data-engine="${esc(g.engine)}" data-dim="${esc(g.dim)}">
      <a class="card-open" href="#game/${esc(g.id)}" data-open="${esc(g.id)}" aria-label="Open ${esc(g.title)} details"></a>
      <div class="card-media">
        ${imgTag(shot.src, altFor(g, shot), { sizes: SIZES.card, fallback: g.cover })}
        <div class="card-engine"><span class="engine-tag ${engineClass(g.engine)}">${engineTag(g.engine, g.version)}</span>${originTag(g)}</div>
        ${shot.kind ? `<span class="media-kind">${esc(shot.kind)}</span>` : ""}
      </div>
      <div class="card-body">
        <h3 class="card-title">${esc(g.title)} <span class="card-genre">${esc(g.genre)}</span></h3>
        <p class="card-blurb">${esc(g.blurb)}</p>
        <div class="card-tech">${g.tech.filter(t => !TECH_SKIP.test(t)).slice(0, 4).map(t => `<span class="tech">${esc(t)}</span>`).join("")}</div>
        <div class="card-foot">${actions(g, "card")}</div>
      </div>
    </article>`; }).join("");
    // the heading and the count in the lead follow the data
    const n = gridGames.filter(g => g.course).length;
    setText("#gamesTitle", n === gridGames.length ? "Course projects" : "More projects");
    setText("#gamesCount", cap(word(n)));
  });

  // filters: #unity, #unreal, #2d and #3d are linkable (e.g. send an Unreal studio …/#unreal)
  let activeFilter = "all";
  const here = () => location.pathname + location.search;
  const filterHash = () => (activeFilter === "all" ? "" : `#${activeFilter.toLowerCase()}`);
  const applyFilter = f => {
    activeFilter = f;
    chips.forEach(c => { const on = c.dataset.filter === f; c.classList.toggle("is-active", on); c.setAttribute("aria-pressed", on); });
    if (grid) $$(".card", grid).forEach(c => c.classList.toggle("is-hidden", !(f === "all" || c.dataset.engine === f || c.dataset.dim === f)));
  };
  chips.forEach(chip => chip.addEventListener("click", () => { applyFilter(chip.dataset.filter); history.replaceState(null, "", here() + filterHash()); }));
  const showFilter = f => {   // the featured game's engine starts at the featured card, everything else at the grid
    applyFilter(f);
    $(f === feat?.engine ? "#featured" : "#games")?.scrollIntoView?.();
  };

  /* ---------- modal: its own history entry, so Back closes it ---------- */
  const builtHeading = g => (g.course ? "What I implemented (course-guided)" : g.original ? "Systems I built" : "What I built");
  const modalHTML = g => {
    const shots = g.screenshots.map(s => shotOf(g, s)).filter(s => s.src), hero = shots[0] || cardShot(g), prov = providerOf(g);
    const video = g.video ? embed(g.video, g.title) : "";
    return `
      <div class="modal-hero">${video || (hero.src ? imgTag(hero.src, altFor(g, hero), { sizes: SIZES.hero, lazy: false, fallback: g.cover, extra: ' fetchpriority="high"' }) : "")}</div>
      <div class="modal-content"${g.accent ? ` style="--accent:${esc(g.accent)}"` : ""}>
        <div>
          <div class="badge-row modal-badges">
            <span class="engine-tag ${engineClass(g.engine)}">${engineTag(g.engine, g.version)}</span>
            ${g.dim ? `<span class="badge">${esc(g.dim)}</span>` : ""}${g.genre ? `<span class="badge">${esc(g.genre)}</span>` : ""}
            ${g.original ? `<span class="badge badge-star">Original project</span>` : ""}
            ${g.course ? `<span class="badge badge-course">Course project${prov ? ` · ${esc(prov)}` : ""}</span>` : ""}
          </div>
          <h2 id="modalTitle">${esc(g.title)}</h2>
          <p class="lead modal-lead">${esc(g.blurb)}</p>
          ${g.course ? `<p class="modal-origin">Built while following ${prov ? `${esc(prov)}'s` : "the"} <i>${esc(g.course)}</i> course.</p>` : ""}
          ${g.scope ? `<p class="modal-origin">${esc(g.scope)}</p>` : ""}
        </div>
        <div class="modal-cols">
          <div>
            <h3>${builtHeading(g)}</h3>
            <ul class="mini-list">${g.features.map(f => `<li>${esc(f)}</li>`).join("")}</ul>
            ${g.codeNote ? `<p class="code-note">${esc(g.codeNote)}</p>` : ""}
          </div>
          <div>
            ${g.tech.length ? `<h3>Tech</h3><div class="card-tech">${g.tech.map(t => `<span class="tech">${esc(t)}</span>`).join("")}</div>` : ""}
            <p class="modal-fact">${g.version ? `Engine: ${esc(g.version)}` : ""}</p>
            ${g.code.length && g.repo ? `<h3>Read the code</h3><ul class="code-links">${g.code.map(([name, path]) => `<li><a href="${url(blob(g, path))}" ${ext} title="${esc(path)}">${esc(name)} ${arrow("↗")}</a></li>`).join("")}</ul>` : ""}
            <h3>Links</h3>
            <div class="modal-actions">${actions(g, "modal")}</div>
          </div>
        </div>
        ${g.deepDive.length ? `<div>
          <h3>Under the hood</h3>
          ${g.devlog?.arc ? `<p class="devlog-arc"><a href="${url(g.devlog.href)}" ${ext}>${g.devlog.days ? `${esc(g.devlog.days)}-day dev log` : "Dev log"} ${arrow("↗")}</a> ${esc(g.devlog.arc)}</p>` : ""}
          <div class="deep">${g.deepDive.map(d => `
            <div class="deep-item"><h4>${esc(d.title)}</h4><p>${esc(d.text)}</p>${d.file && g.repo ? `<a href="${url(blob(g, d.file))}" ${ext}>${esc(String(d.file).split("/").pop())} ${arrow("↗")}</a>` : ""}</div>`).join("")}
          </div>
        </div>` : ""}
        <div>
          <h3>Images</h3>
          ${g.shotsNote && shots.length ? `<p class="shots-note">${esc(g.shotsNote)}</p>` : ""}
          ${shots.length ? `<div class="shots">${shots.map((s, i) => `<a href="${url(s.src)}" ${ext}>${imgTag(s.src, altFor(g, s, i + 1), { sizes: SIZES.shot })}</a>`).join("")}</div>`
            : `<p class="shots-empty">Gameplay captures coming soon.</p>`}
        </div>
      </div>`;
  };
  let openId = null, lastFocus = null, pushed = false, backPending = false;
  const open = (id, push = true) => {
    const g = byId(id); if (!g || !modal || !mbody) return false;
    if (openId !== id) mbody.innerHTML = modalHTML(g);
    if (!isOpen()) {
      lastFocus = document.activeElement;
      modal.hidden = false;
      document.documentElement.style.overflow = "hidden";   // lock the root: html's overflow-x: clip means body's overflow would not reach the viewport
    }
    openId = id;
    document.title = P.name ? `${g.title} — ${P.name}` : g.title;
    $(".modal-close", modal)?.focus();
    if (!push) pushed = false;
    else if (location.hash !== `#game/${id}`) { history.pushState({ modal: id }, "", `${here()}#game/${id}`); pushed = true; }
    heroFx();
    return true;
  };
  const hideModal = () => {
    if (!isOpen()) return;
    modal.hidden = true; mbody.innerHTML = ""; openId = null; pushed = false;
    document.documentElement.style.overflow = "";
    document.title = baseTitle;
    lastFocus?.focus?.({ preventScroll: true });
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
    const h = location.hash, deep = h.match(/^#game\/([\w-]+)/), f = hashFilter(h), quiet = backPending || isOpen();
    backPending = false;
    if (deep && open(deep[1], false)) return;
    hideModal();
    if (f) (quiet ? applyFilter : showFilter)(f);   // coming back from a modal re-applies the filter without jumping
  };
  addEventListener("hashchange", route);
  document.addEventListener("click", e => {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   // Ctrl/Cmd/Shift-click keeps opening new tabs
    const t = e.target.closest?.("[data-open]");
    if (t && open(t.dataset.open)) { e.preventDefault(); return; }
    const fl = e.target.closest?.('a[href^="#"]'), f = fl && hashFilter(fl.getAttribute("href"));   // #unity / #unreal links work on every click
    if (f) { e.preventDefault(); showFilter(f); history.replaceState(null, "", here() + filterHash()); return; }
    if (e.target.closest?.("[data-close]")) close();
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && links?.classList.contains("is-open")) { setMenu(false); toggle?.focus(); }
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
    track.insertAdjacentHTML("beforeend", art.map((a, i) => `
    <figure class="art" style="--i:${i}">
      ${a.image ? `<a href="${url(a.full || a.image)}" ${ext} aria-label="Open ${esc(a.title)} full size">${imgTag(a.image, a.title)}</a>` : artSVG(i) + `<span class="placeholder-note">render coming soon</span>`}
      <figcaption><span class="art-no">${String(i + 1).padStart(2, "0")}</span><b>${esc(a.title)}</b><span>${esc(a.note)}</span></figcaption>
    </figure>`).join(""));
    // the pinned track clips its later cards, so start their downloads once the section is near
    const imgs = $$("img", track), sec = $("#art");
    if (imgs.length && sec && typeof IntersectionObserver !== "undefined") {
      const aio = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { imgs.forEach(i => i.setAttribute("loading", "eager")); aio.disconnect(); } }, { rootMargin: "100% 0px" });
      aio.observe(sec);
    }
  });

  /* ---------- skills / timeline ---------- */
  const gameLink = g => `<a href="#game/${esc(g.id)}" data-open="${esc(g.id)}">${esc(g.title)}</a>`;
  const skillItem = i => {
    if (!Array.isArray(i)) return esc(i);
    const [name, href = ""] = i, id = (String(href).match(/^#game\/([\w-]+)/) || [])[1];
    if (id && !byId(id)) { warn(`skill "${name}" links to #game/${id}, but no game has that id`); return esc(name); }
    return `<a href="${url(href)}"${id ? ` data-open="${esc(id)}"` : ""} title="See the project">${esc(name)}</a>`;
  };
  part("skills", () => {
    const sg = $("#skillGrid"); if (!sg) return;
    sg.innerHTML = skills.map(s => `<div class="skill reveal"><h3>${esc(s.group)}</h3><ul>${list(s.items).map((i, k) => `<li style="--i:${k}"${Array.isArray(i) ? ' class="has-link"' : ""}>${skillItem(i)}</li>`).join("")}</ul></div>`).join("");
  });
  part("learning journey", () => {
    const tlEl = $("#timeline"); if (!tlEl) return;
    tlEl.innerHTML = courses.map(c => {
      const built = games.filter(g => g.course && g.course === c.title).map(gameLink).concat(c.alsoBuilt ? esc(c.alsoBuilt) : []);   // projects come from GAMES[].course
      const done = c.status === "Completed";
      return `
    <li class="tl reveal ${done ? "" : "is-progress"}">
      <span class="status">${done ? "✓ COMPLETED" : "◔ " + esc(String(c.status || "").toUpperCase())}</span>
      <h3>${esc(c.title)}</h3>
      <p>${esc(c.org)}${built.length ? " · Built: " + built.join(", ") : ""}</p>
    </li>`; }).join("");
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
  part("achievements", () => {
    const ag = $("#achGrid"); if (!ag) return;
    ag.innerHTML = achievements.map((a, i) => `
    <article class="ach reveal tier-${esc(a.tier)}" style="--i:${i}">
      <div class="ach-icon"><svg viewBox="0 0 32 32" aria-hidden="true">${ICON[a.icon] || ICON.trophy}</svg>${a.times ? `<span class="ach-x">×${esc(a.times)}</span>` : ""}</div>
      <div class="ach-body">
        <span class="ach-label">${esc(a.label || ACH_LABEL[a.tier] || "Achievement")}</span>
        <h3>${esc(a.title)}</h3>
        <p>${esc(a.detail)}</p>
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
        <span class="build-select" aria-hidden="true" data-nosnippet>PLAYER ${i + 1} ▸ SELECT</span>
      </div>
      <h3>${esc(r.label)}</h3>
      <p class="build-role">${esc(r.role)}</p>
      ${r.bestFor ? `<p class="build-best">${esc(r.bestFor)}</p>` : ""}
      <p class="build-lead">${esc(fill(r.lead))}</p>
      <div class="build-actions">
        <a class="btn btn-primary btn-sm" href="${url(r.file)}" ${ext}>${label(`View ${r.short || "CV"} (PDF)`, "", "↗")}</a>
        <a class="btn btn-ghost btn-sm" href="${url(r.file)}" download>${label("⤓ Download", ` the ${r.short || "CV"} (PDF)`)}</a>
      </div>
    </article>`).join("");
  });

  /* ---------- pointer: panel spotlight + card tilt, one read per move ---------- */
  if (canHover) {
    let tilted = null;
    const untilt = () => { if (tilted) { tilted.style.transform = ""; tilted = null; } };
    document.addEventListener("pointermove", e => {
      const el = e.target.closest?.(".card, .ach, .build, .skill"), card = el && !reduce && el.matches(".card") ? el : null;
      if (tilted !== card) untilt();
      if (!el) return;
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", `${e.clientX - r.left}px`); el.style.setProperty("--my", `${e.clientY - r.top}px`);
      if (card) {
        const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        card.style.transform = `perspective(900px) rotateY(${(x * 6).toFixed(2)}deg) rotateX(${(-y * 6).toFixed(2)}deg) translateY(-4px)`; tilted = card;
      }
    }, { passive: true });
    document.addEventListener("pointerout", e => { if (tilted && !tilted.contains(e.relatedTarget)) untilt(); }, { passive: true });
  }

  /* ---------- reveal on scroll ---------- */
  const reveals = $$(".reveal");
  if (typeof IntersectionObserver === "undefined") reveals.forEach(el => el.classList.add("is-in"));
  else {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target; el.classList.add("is-in"); io.unobserve(el);
      // once the entrance has played, drop its stagger, and on cards and builds the slow transition, so hover stays snappy
      setTimeout(() => { el.style.transitionDelay = ""; if (el.matches(".card, .build")) el.classList.remove("reveal", "is-in"); }, 1400);   // 1400 ms: longer than the slowest entrance (.9 s plus its stagger)
    }), { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach((el, i) => { if (!el.style.getPropertyValue("--i")) el.style.transitionDelay = `${(i % 3) * 70}ms`; io.observe(el); });
  }

  /* ---------- stat counters ---------- */
  const statsEl = $(".stats");
  if (statsEl && typeof IntersectionObserver !== "undefined") {
    const statIO = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return; statIO.disconnect();
      if (reduce) return;
      $$("dd[data-count]", statsEl).forEach(dd => {
        const n = +dd.dataset.count, suf = dd.dataset.suffix || "", t0 = performance.now();
        const step = t => { const k = clamp((t - t0) / 1100); dd.textContent = Math.round(n * (1 - Math.pow(1 - k, 3))) + suf; if (k < 1) requestAnimationFrame(step); };
        requestAnimationFrame(step);
      });
    }, { threshold: .6 });
    statIO.observe(statsEl);
  }

  /* ---------- scroll engine: one rAF frame reads every rect first, then only writes ---------- */
  const xp = $(".xp"), xpFill = $(".xp-fill"), runner = $(".xp-runner");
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
  let pinned = false, travel = 0, lastY = scrollY, runStop = 0, raf = 0, xpW = 0, runW = 0, cardGeo = [], tlTops = [];

  const layout = () => {   // measurements that only change on resize, font load or layout: cached for frame()
    xpW = xp ? xp.clientWidth : innerWidth; runW = runner ? runner.offsetWidth : 0;
    tlTops = tlItems.map(li => li.offsetTop + TL_NODE);
    pinned = !reduce && !!(pin && track && artSec) && innerWidth >= 760 && innerHeight >= 520;   // 760 = the CSS breakpoint where the art row becomes a phone strip
    artSec?.classList.toggle("is-pinned", pinned);
    if (!pinned) {
      if (pin) pin.style.height = ""; if (track) track.style.transform = "";
      artCards.forEach(c => ["--ry", "--sc", "--lift"].forEach(v => c.style.removeProperty(v)));
      return;
    }
    travel = Math.max(0, track.scrollWidth - innerWidth);
    pin.style.height = `${(sticky ? sticky.offsetHeight : innerHeight) + travel / ART_SPEED}px`;   // the sticky stage is 100svh, so size the pin from it
    cardGeo = artCards.map(c => c.offsetLeft + c.offsetWidth / 2);   // card centres along the untransformed track
  };

  const frame = () => {
    raf = 0;
    // ---- read
    const y = scrollY, vh = innerHeight, vw = innerWidth, max = document.documentElement.scrollHeight - vh;
    const dy = y - lastY; lastY = y;
    const p = max > 0 ? clamp(y / max) : 0;
    const fr = !reduce && featSec ? featSec.getBoundingClientRect() : null;
    const mr = fr && featMedia ? featMedia.getBoundingClientRect() : null;
    const imgRects = reduce ? [] : pImgs.map(img => img.parentElement.getBoundingClientRect());
    const wordRects = reduce ? [] : bgWords.map(w => w.parentElement.getBoundingClientRect());
    const pr = pinned ? pin.getBoundingClientRect() : null;
    const tr = !reduce && tl ? tl.getBoundingClientRect() : null;
    // ---- write
    nav?.classList.toggle("is-scrolled", y > 30);
    if (xpFill) xpFill.style.transform = `scaleX(${p.toFixed(4)})`;
    if (runner) runner.style.transform = `translate3d(${(p * (xpW - runW)).toFixed(1)}px, 0, 0)`;
    xp?.classList.toggle("is-done", p > .995);
    if (dy && runner) {
      runner.classList.add("is-running"); runner.classList.toggle("is-back", dy < 0);
      clearTimeout(runStop); runStop = setTimeout(() => runner.classList.remove("is-running"), 160);
    }
    if (reduce) return;
    if (dy) { warpTarget = clamp(dy / 50, -1, 1); lastScrollAt = performance.now(); }

    if (heroIn && y < vh * 1.3) {   // hero drifts up and fades; once invisible its links can't be clicked or focused
      const h = clamp(y / vh);
      heroIn.style.transform = `translate3d(0, ${(y * .38).toFixed(1)}px, 0) scale(${(1 - h * .08).toFixed(4)})`;
      heroIn.style.opacity = (1 - h * 1.25).toFixed(3);
      heroIn.style.visibility = h >= .8 ? "hidden" : "";
    }
    if (fr && featCard) {   // featured card tilts up into place, fully settled by the time its top reaches mid-screen
      const k = clamp(1 - (fr.top - vh * .45) / (vh * .5));
      if (k < 1) {
        featCard.style.transform = `perspective(1400px) rotateX(${((1 - k) * 12).toFixed(2)}deg) scale(${(.94 + .06 * k).toFixed(4)})`;
        featCard.style.opacity = (.55 + .45 * k).toFixed(3);
      } else if (featCard.style.transform) { featCard.style.transform = ""; featCard.style.opacity = ""; }
      // the image drifts by its own position, so the 1.14 overscan always covers the box
      if (featImg && mr) featImg.style.setProperty("--py", `${(((mr.top + mr.height / 2) - vh / 2) / vh * -mr.height * .12).toFixed(1)}px`);
    }
    pImgs.forEach((img, i) => {   // card images drift against the scroll
      const r = imgRects[i]; if (r.bottom < 0 || r.top > vh) return;
      img.style.setProperty("--py", `${(((r.top + r.height / 2) - vh / 2) / vh * -r.height * .14).toFixed(1)}px`);
    });
    bgWords.forEach((w, i) => {   // giant outline words slide sideways
      const r = wordRects[i]; if (r.bottom < -300 || r.top > vh + 300) return;
      w.style.transform = `translate3d(${(((r.top - vh / 2) / vh) * 26).toFixed(2)}vw, 0, 0)`;
    });
    if (pinned && travel > 0) {   // 3D art: vertical scroll drives a sideways gallery
      const k = clamp(-pr.top / (travel / ART_SPEED)), x = k * travel;
      track.style.transform = `translate3d(${(-x).toFixed(1)}px, 0, 0)`;
      artCards.forEach((c, i) => {
        const d = (cardGeo[i] - x - vw / 2) / vw;
        c.style.setProperty("--ry", `${(-d * 22).toFixed(2)}deg`);
        c.style.setProperty("--sc", (1 - Math.min(.14, Math.abs(d) * .16)).toFixed(3));
        c.style.setProperty("--lift", `${(Math.abs(d) * 30).toFixed(1)}px`);
      });
    }
    if (tr) {   // quest log: the line fills and each node lights as you pass it
      const k = clamp((vh * .62 - tr.top) / tr.height);
      tl.style.setProperty("--fill", k.toFixed(4));
      const lim = k * tr.height;
      tlItems.forEach((li, i) => li.classList.toggle("is-lit", tlTops[i] < lim));
    }
  };
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener("scroll", kick, { passive: true });
  let resizeRaf = 0;
  addEventListener("resize", () => {   // one throttled resize path for the starfield and the engine
    if (!resizeRaf) resizeRaf = requestAnimationFrame(() => { resizeRaf = 0; if (sizeStars() && reduce) paint(0, 0); layout(); kick(); });
  });
  addEventListener("load", () => { layout(); kick(); });
  document.fonts?.ready?.then(() => { layout(); kick(); });

  // keyboard focus inside the pinned gallery scrolls the page until that card is in view
  track?.addEventListener("focusin", e => {
    const i = artCards.indexOf(e.target.closest?.(".art")); if (!pinned || !travel || i < 0) return;
    const top = pin.getBoundingClientRect().top + scrollY;
    scrollTo({ top: top + clamp(cardGeo[i] - innerWidth / 2, 0, travel) / ART_SPEED });
  });

  /* ---------- reduced motion can change while the page is open ---------- */
  const onReduce = () => {
    reduce = reduceMQ.matches;
    if (reduce) {   // drop every scroll-driven style so the page settles into its static layout
      if (heroIn) { heroIn.style.transform = ""; heroIn.style.opacity = ""; heroIn.style.visibility = ""; }
      if (featCard) { featCard.style.transform = ""; featCard.style.opacity = ""; }
      [featImg, ...pImgs].forEach(i => i?.style.removeProperty("--py"));
      bgWords.forEach(w => { w.style.transform = ""; });
      tl?.style.removeProperty("--fill"); tlItems.forEach(li => li.classList.remove("is-lit"));
      if (grid) $$(".card", grid).forEach(c => { c.style.transform = ""; });
      mx = my = warp = warpTarget = 0;
      stopTyper(); if (typer) typer.textContent = words[0];
      paint(0, 0);
    }
    layout(); kick(); heroFx();
  };
  if (reduceMQ.addEventListener) reduceMQ.addEventListener("change", onReduce); else reduceMQ.addListener?.(onReduce);

  /* ---------- start ---------- */
  if (reduce) paint(0, 0);
  layout(); frame();
  let userMoved = false;
  ["wheel", "touchstart", "keydown"].forEach(t => addEventListener(t, () => { userMoved = true; }, { once: true, passive: true }));
  const f0 = hashFilter(location.hash);
  if (f0) {   // filter right away; scroll once the fonts have settled the layout, unless the visitor has already moved
    applyFilter(f0);
    (document.fonts?.ready || Promise.resolve()).then(() => { if (!userMoved && scrollY < 50) showFilter(f0); });
  } else route();
  heroFx();
})();
