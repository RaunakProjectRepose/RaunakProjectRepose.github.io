(() => {
  "use strict";
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (s = "") => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  /* ---------- profile bindings ---------- */
  document.title = `${PROFILE.name} — Game Developer Portfolio`;
  $$("[data-bind]").forEach(el => { const v = PROFILE[el.dataset.bind]; if (v) el.textContent = v; });
  $("#avatarInitial").textContent = PROFILE.name.charAt(0).toUpperCase();
  $(".brand-mark").textContent = PROFILE.name.charAt(0).toUpperCase();
  $("#heroGithub").href = PROFILE.links.github;
  if (!PROFILE.available) $("#availBadge").remove();
  else if (PROFILE.availability) $("#availText").textContent = `Open to gameplay programmer roles · ${PROFILE.availability.replace(/^Available /, "")}`;
  $("#contactMeta").textContent = [PROFILE.availability, PROFILE.location].filter(Boolean).join(" · ");
  $("#statGames").textContent = GAMES.length; $("#statGames").dataset.count = GAMES.length;
  $("#year").textContent = new Date().getFullYear();
  $("#aboutText").innerHTML = PROFILE.about.map(p => `<p>${esc(p)}</p>`).join("");

  /* ---------- typer ---------- */
  const words = ["games", "worlds", "gameplay systems", "enemy AI", "in Unity", "in Unreal", "in Blender"];
  const typer = $("#typer");
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    let w = 0, i = words[0].length, del = true;
    const tick = () => {
      const word = words[w];
      typer.textContent = word.slice(0, i);
      if (del) { i--; if (i < 0) { del = false; w = (w + 1) % words.length; i = 0; } }
      else { i++; if (i > words[w].length) { del = true; return setTimeout(tick, 1800); } }
      setTimeout(tick, del ? 45 : 85);
    };
    setTimeout(tick, 2200);
  }

  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  let warp = 0, warpTarget = 0, lastScrollAt = 0;

  /* ---------- starfield ---------- */
  const cv = $("#starfield"), ctx = cv.getContext("2d");
  let stars = [], W = 0, H = 0, mx = 0, my = 0;
  const resize = () => {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    W = cv.clientWidth; H = cv.clientHeight;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    stars = Array.from({ length: Math.round(W * H / 3500) }, () => ({ x: Math.random() * W, y: Math.random() * H, z: Math.random() * .9 + .1, t: Math.random() * 6 }));
  };
  addEventListener("resize", resize); resize();
  addEventListener("pointermove", e => { mx = e.clientX / W - .5; my = e.clientY / H - .5; });
  const draw = t => {
    ctx.clearRect(0, 0, W, H);
    const g = ctx.createRadialGradient(W * .5, H * .3, 0, W * .5, H * .3, Math.max(W, H) * .7);
    g.addColorStop(0, "rgba(80,60,200,.16)"); g.addColorStop(.5, "rgba(61,240,255,.04)"); g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    if (performance.now() - lastScrollAt > 90) warpTarget = 0;
    warp += (warpTarget - warp) * .12;
    for (const s of stars) {
      s.y += s.z * .25 - warp * s.z * 22;
      if (s.y > H) { s.y = 0; s.x = Math.random() * W; } else if (s.y < 0) { s.y = H; s.x = Math.random() * W; }
      const x = s.x - mx * 40 * s.z, y = s.y - my * 40 * s.z;
      const a = .35 + .65 * Math.abs(Math.sin(t / 900 + s.t)) * s.z;
      const len = Math.abs(warp) * 34 * s.z;
      ctx.fillStyle = s.z > .8 ? `rgba(160,245,255,${a})` : `rgba(220,225,255,${a})`;
      ctx.fillRect(x, warp < 0 ? y - len : y, s.z * 2, s.z * 2 + len);
    }
    if (heroVisible) requestAnimationFrame(draw);
  };
  let heroVisible = true;
  new IntersectionObserver(([e]) => { const was = heroVisible; heroVisible = e.isIntersecting; if (heroVisible && !was) requestAnimationFrame(draw); }).observe(cv);
  requestAnimationFrame(draw);

  /* ---------- nav ---------- */
  const nav = $("#nav"), toggle = $("#navToggle"), links = $("#navLinks");
  addEventListener("scroll", () => nav.classList.toggle("is-scrolled", scrollY > 30), { passive: true });
  toggle.addEventListener("click", () => { const o = links.classList.toggle("is-open"); toggle.setAttribute("aria-expanded", o); });
  links.addEventListener("click", e => { if (e.target.tagName === "A") { links.classList.remove("is-open"); toggle.setAttribute("aria-expanded", false); } });
  const navMap = new Map($$("a", links).map(a => [a.getAttribute("href").slice(1), a]));
  const navIO = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    $$("a", links).forEach(a => a.classList.remove("is-current"));
    navMap.get(e.target.id)?.classList.add("is-current");
  }), { rootMargin: "-45% 0px -50% 0px" });
  $$("section[id]").forEach(s => navMap.has(s.id) && navIO.observe(s));

  /* ---------- featured ---------- */
  const feat = GAMES.find(g => g.featured) || GAMES[0];
  $("#featuredCard").style.setProperty("--accent", feat.accent);
  $("#featuredCard").innerHTML = `
    <div class="featured-media" data-open="${feat.id}" role="button" tabindex="0" aria-label="Open ${esc(feat.title)} details">
      <img src="${esc(feat.screenshots[0] || feat.cover)}" alt="${esc(feat.title)} cover art">
    </div>
    <div class="featured-body">
      <div class="badge-row">
        <span class="badge badge-star">★ Featured${feat.original ? " · Original project" : ""}</span>
        <span class="badge">${esc(feat.engine)} · ${esc(feat.dim)}</span>
        <span class="badge">${esc(feat.genre)}</span>
      </div>
      <h3>${esc(feat.title)}</h3>
      <p class="card-blurb">${esc(feat.blurb)}</p>
      <ul class="mini-list">${feat.features.slice(0, 4).map(f => `<li>${esc(f)}</li>`).join("")}</ul>
      <div class="modal-actions">
        <button class="btn btn-primary btn-sm" data-open="${feat.id}">View project</button>
        <a class="btn btn-ghost btn-sm" href="${esc(feat.repo)}" target="_blank" rel="noopener">Source ↗</a>
      </div>
    </div>`;

  /* ---------- game grid ---------- */
  const grid = $("#gameGrid");
  grid.innerHTML = GAMES.filter(g => !g.featured).map(g => `
    <article class="card reveal" style="--accent:${g.accent}" data-engine="${g.engine}" data-dim="${g.dim}">
      <button class="card-open" data-open="${g.id}" aria-label="Open ${esc(g.title)} details"></button>
      <div class="card-media">
        <img src="${esc(g.thumb || g.screenshots[0] || g.cover)}" alt="${esc(g.title)} cover art" loading="lazy">
        <div class="card-engine"><span class="engine-tag engine-${g.engine}">${g.engine === "Unreal" ? "UNREAL 5 · C++" : "UNITY · C#"}</span></div>
      </div>
      <div class="card-body">
        <h3 class="card-title">${esc(g.title)} <span class="card-genre">${esc(g.genre)}</span></h3>
        <p class="card-blurb">${esc(g.blurb)}</p>
        <div class="card-tech">${g.tech.slice(0, 4).map(t => `<span class="tech">${esc(t)}</span>`).join("")}</div>
        <div class="card-foot">
          ${g.play ? `<a class="btn btn-primary btn-sm" href="${esc(g.play)}" target="_blank" rel="noopener">▶ Play</a>` : ""}
          <a class="btn btn-ghost btn-sm" href="${esc(g.repo)}" target="_blank" rel="noopener">Source ↗</a>
        </div>
      </div>
    </article>`).join("");

  // tilt
  if (matchMedia("(hover: hover)").matches && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    $$(".card", grid).forEach(c => {
      c.addEventListener("pointermove", e => { const r = c.getBoundingClientRect(); const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5; c.style.transform = `perspective(900px) rotateY(${x * 6}deg) rotateX(${-y * 6}deg) translateY(-4px)`; });
      c.addEventListener("pointerleave", () => { c.style.transform = ""; });
    });
  }

  // filters
  $$(".chip").forEach(chip => chip.addEventListener("click", () => {
    $$(".chip").forEach(c => c.classList.toggle("is-active", c === chip));
    const f = chip.dataset.filter;
    $$(".card", grid).forEach(c => c.classList.toggle("is-hidden", !(f === "all" || c.dataset.engine === f || c.dataset.dim === f)));
  }));

  /* ---------- modal ---------- */
  const modal = $("#modal"), body = $("#modalBody");
  let lastFocus = null;
  const embed = url => {
    const yt = url.match(/(?:youtu\.be\/|v=|embed\/)([\w-]{11})/);
    if (yt) return `<iframe src="https://www.youtube-nocookie.com/embed/${yt[1]}" title="Gameplay video" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`;
    return `<video src="${esc(url)}" controls playsinline></video>`;
  };
  const open = id => {
    const g = GAMES.find(x => x.id === id); if (!g) return;
    lastFocus = document.activeElement;
    body.innerHTML = `
      <div class="modal-hero">${g.video ? embed(g.video) : `<img src="${esc(g.thumb || g.screenshots[0] || g.cover)}" alt="${esc(g.title)} cover art">`}</div>
      <div class="modal-content" style="--accent:${g.accent}">
        <div>
          <div class="badge-row" style="margin-bottom:12px">
            <span class="engine-tag engine-${g.engine}">${g.engine === "Unreal" ? "UNREAL ENGINE 5 · C++" : "UNITY · C#"}</span>
            <span class="badge">${esc(g.dim)}</span><span class="badge">${esc(g.genre)}</span>
            ${g.original ? `<span class="badge badge-star">Original project</span>` : ""}
          </div>
          <h2 id="modalTitle">${esc(g.title)}</h2>
          <p class="lead" style="max-width:none">${esc(g.blurb)}</p>
        </div>
        <div class="modal-cols">
          <div><h4>Systems I built</h4><ul class="mini-list">${g.features.map(f => `<li>${esc(f)}</li>`).join("")}</ul></div>
          <div>
            <h4>Tech</h4><div class="card-tech" style="margin-bottom:24px">${g.tech.map(t => `<span class="tech">${esc(t)}</span>`).join("")}</div>
            <h4>Links</h4>
            <div class="modal-actions">
              ${g.play ? `<a class="btn btn-primary btn-sm" href="${esc(g.play)}" target="_blank" rel="noopener">▶ Play in browser</a>` : ""}
              <a class="btn btn-ghost btn-sm" href="${esc(g.repo)}" target="_blank" rel="noopener">GitHub source ↗</a>
            </div>
          </div>
        </div>
        <div>
          <h4>Screenshots</h4>
          ${g.shotsNote && g.screenshots.length ? `<p class="shots-note">${esc(g.shotsNote)}</p>` : ""}
          ${g.screenshots.length ? `<div class="shots">${g.screenshots.map((s, i) => `<a href="${esc(s)}" target="_blank" rel="noopener"><img src="${esc(s)}" alt="${esc(g.title)} screenshot ${i + 1}" loading="lazy"></a>`).join("")}</div>`
            : `<p class="shots-empty">Gameplay captures coming soon.</p>`}
        </div>
      </div>`;
    modal.hidden = false; document.body.style.overflow = "hidden";
    $(".modal-close", modal).focus();
    history.replaceState(null, "", `#game/${id}`);
  };
  const close = () => {
    modal.hidden = true; body.innerHTML = ""; document.body.style.overflow = "";
    history.replaceState(null, "", location.pathname);
    lastFocus?.focus();
  };
  document.addEventListener("click", e => {
    const t = e.target.closest("[data-open]"); if (t) { e.preventDefault(); open(t.dataset.open); }
    if (e.target.closest("[data-close]")) close();
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && !modal.hidden) close();
    if (e.key === "Enter" && e.target.matches?.(".featured-media")) open(e.target.dataset.open);
    if (e.key === "Tab" && !modal.hidden) { // focus trap
      const f = $$("a, button, iframe, video", modal); const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
  const deep = location.hash.match(/^#game\/([\w-]+)/); if (deep) open(deep[1]);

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
  $("#artTrack").insertAdjacentHTML("beforeend", ART.map((a, i) => `
    <figure class="art" style="--i:${i}">
      ${a.image ? `<a href="${esc(a.full || a.image)}" target="_blank" rel="noopener" aria-label="Open ${esc(a.title)} full size"><img src="${esc(a.image)}" alt="${esc(a.title)}" loading="lazy"></a>` : artSVG(i) + `<span class="placeholder-note">render coming soon</span>`}
      <figcaption><span class="art-no">${String(i + 1).padStart(2, "0")}</span><b>${esc(a.title)}</b><span>${esc(a.note)}</span></figcaption>
    </figure>`).join(""));

  /* ---------- skills / timeline ---------- */
  $("#skillGrid").innerHTML = SKILLS.map(s => `<div class="skill reveal"><h3>${esc(s.group)}</h3><ul>${s.items.map((i, k) => `<li style="--i:${k}">${esc(i)}</li>`).join("")}</ul></div>`).join("");
  $("#timeline").innerHTML = COURSES.map(c => `
    <li class="tl reveal ${c.status !== "Completed" ? "is-progress" : ""}">
      <span class="status">${c.status === "Completed" ? "✓ COMPLETED" : "◔ " + esc(c.status.toUpperCase())}</span>
      <h3>${esc(c.title)}</h3>
      <p>${esc(c.org)}${c.projects ? " · Built: " + esc(c.projects) : ""}</p>
    </li>`).join("");

  /* ---------- contact ---------- */
  const L = PROFILE.links, items = [
    PROFILE.email && [`mailto:${PROFILE.email}`, "✉ Email me", "btn-primary"],
    L.github && [L.github, "GitHub ↗"], L.linkedin && [L.linkedin, "LinkedIn ↗"], L.itch && [L.itch, "itch.io ↗"],
    L.artstation && [L.artstation, "ArtStation ↗"], L.youtube && [L.youtube, "YouTube ↗"],
    PROFILE.resume?.length && ["#resume", "⤓ Résumé", "btn-primary"]
  ].filter(Boolean);
  $("#contactLinks").innerHTML = items.map(([h, t, c = "btn-ghost"]) => `<a class="btn ${c}" href="${esc(h)}" ${/^(mailto|#)/.test(h) ? "" : 'target="_blank" rel="noopener"'}>${t}</a>`).join("");

  /* ---------- achievements ---------- */
  const ICON = {
    trophy: '<path d="M8 4h16v5a8 8 0 01-16 0V4z"/><path d="M8 6H4v2a5 5 0 005 5M24 6h4v2a5 5 0 01-5 5"/><path d="M16 17v5M11 27h10M13 22h6v5h-6z"/>',
    medal: '<path d="M10 3l4 9M22 3l-4 9"/><circle cx="16" cy="20" r="8"/><path d="M16 15l1.6 3.2 3.4.5-2.5 2.4.6 3.4-3.1-1.6-3.1 1.6.6-3.4-2.5-2.4 3.4-.5z"/>',
    pad: '<path d="M9 11h14a6 6 0 016 6v2a4 4 0 01-7 2.6L20 19h-8l-2 2.6A4 4 0 013 19v-2a6 6 0 016-6z"/><path d="M10 14v4M8 16h4"/><circle cx="21" cy="15.5" r="1"/><circle cx="24" cy="18" r="1"/>',
    bolt: '<path d="M18 3L7 18h8l-2 11 12-16h-8z"/>',
    flag: '<path d="M7 29V4"/><path d="M7 5h16l-3 5 3 5H7"/>',
    tool: '<path d="M20 4a6 6 0 00-5.6 8.1L4 22.5 9.5 28l10.4-10.4A6 6 0 0028 12l-4 4-4-1-1-4 4-4a6 6 0 00-3-3z"/>'
  };
  $("#achGrid").innerHTML = (typeof ACHIEVEMENTS !== "undefined" ? ACHIEVEMENTS : []).map((a, i) => `
    <article class="ach reveal tier-${esc(a.tier)}" style="--i:${i}">
      <div class="ach-icon"><svg viewBox="0 0 32 32" aria-hidden="true">${ICON[a.icon] || ICON.trophy}</svg>${a.times ? `<span class="ach-x">×${a.times}</span>` : ""}</div>
      <div class="ach-body">
        <span class="ach-label">Achievement unlocked</span>
        <h3>${esc(a.title)}</h3>
        <p>${esc(a.detail)}</p>
      </div>
      ${a.when ? `<span class="ach-when">${esc(a.when)}</span>` : ""}
    </article>`).join("");

  /* ---------- résumé builds ---------- */
  $("#builds").innerHTML = (PROFILE.resume || []).map((r, i) => `
    <article class="build build-${esc(r.engine)} reveal" style="--i:${i}">
      <span class="build-glyph" aria-hidden="true">${r.engine === "Unreal" ? "C++" : "C#"}</span>
      <div class="build-top">
        <span class="engine-tag engine-${esc(r.engine)}">${r.engine === "Unreal" ? "UNREAL 5 · C++" : "UNITY · C#"}</span>
        <span class="build-select" aria-hidden="true">PLAYER ${i + 1} ▸ SELECT</span>
      </div>
      <h3>${esc(r.label)}</h3>
      <p class="build-role">${esc(r.role)}</p>
      <p class="build-lead">${esc(r.lead)}</p>
      <div class="build-actions">
        <a class="btn btn-primary btn-sm" href="${esc(r.file)}" target="_blank" rel="noopener">View PDF ↗</a>
        <a class="btn btn-ghost btn-sm" href="${esc(r.file)}" download>⤓ Download</a>
      </div>
    </article>`).join("");

  /* ---------- pointer spotlight on panels ---------- */
  if (matchMedia("(hover: hover)").matches) {
    document.addEventListener("pointermove", e => {
      const el = e.target.closest?.(".card, .ach, .build, .skill"); if (!el) return;
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", `${e.clientX - r.left}px`); el.style.setProperty("--my", `${e.clientY - r.top}px`);
    }, { passive: true });
  }

  /* ---------- reveal on scroll ---------- */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target; el.classList.add("is-in"); io.unobserve(el);
    // cards and builds drop the slow entrance transition afterwards so hover tilt stays snappy
    if (el.matches(".card, .build")) setTimeout(() => el.classList.remove("reveal", "is-in"), 1400);
  }), { rootMargin: "0px 0px -8% 0px" });
  $$(".reveal").forEach((el, i) => { if (!el.style.getPropertyValue("--i")) el.style.transitionDelay = `${(i % 3) * 70}ms`; io.observe(el); });

  /* ---------- stat counters ---------- */
  const statIO = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return; statIO.disconnect();
    if (reduce) return;
    $$(".stats dt[data-count]").forEach(dt => {
      const n = +dt.dataset.count, suf = dt.dataset.suffix || "", t0 = performance.now();
      const step = t => { const k = clamp((t - t0) / 1100); dt.textContent = Math.round(n * (1 - Math.pow(1 - k, 3))) + suf; if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    });
  }, { threshold: .6 });
  statIO.observe($(".stats"));

  /* ---------- scroll engine ---------- */
  const xp = $(".xp"), xpFill = $(".xp-fill"), runner = $(".xp-runner");
  const heroIn = $(".hero-inner"), featEl = $("#featuredCard"), featImg = $(".featured-media img", featEl);
  const pin = $("#artPin"), track = $("#artTrack"), artSec = $("#art"), artCards = $$(".art", track);
  const tl = $("#timeline"), tlItems = $$(".tl", tl);
  const pImgs = $$(".card-media img");
  $$(".section-head[data-word]").forEach(h => {
    const w = document.createElement("span"); w.className = "bgword"; w.setAttribute("aria-hidden", "true");
    w.textContent = `${h.dataset.word} · ${h.dataset.word}`; h.prepend(w);
  });
  const bgWords = $$(".bgword");
  let pinned = false, travel = 0, lastY = scrollY, runStop = 0, raf = 0;

  let cardGeo = [];
  const layout = () => {
    pinned = !reduce && innerWidth >= 760;
    artSec.classList.toggle("is-pinned", pinned);
    if (!pinned) {
      pin.style.height = ""; track.style.transform = "";
      artCards.forEach(c => ["--ry", "--sc", "--lift"].forEach(v => c.style.removeProperty(v)));
      return;
    }
    travel = Math.max(0, track.scrollWidth - innerWidth);
    pin.style.height = `${innerHeight + travel}px`;
    cardGeo = artCards.map(c => c.offsetLeft + c.offsetWidth / 2);   // card centres along the untransformed track
  };

  const frame = () => {
    raf = 0;
    // ---- read
    const y = scrollY, vh = innerHeight, vw = innerWidth, max = document.documentElement.scrollHeight - vh;
    const dy = y - lastY; lastY = y;
    const p = max > 0 ? clamp(y / max) : 0;
    const fr = reduce ? null : $("#featured").getBoundingClientRect();
    const imgRects = reduce ? [] : pImgs.map(img => img.parentElement.getBoundingClientRect());
    const wordRects = reduce ? [] : bgWords.map(w => w.parentElement.getBoundingClientRect());
    const pr = pinned ? pin.getBoundingClientRect() : null;
    const tr = reduce ? null : tl.getBoundingClientRect();
    // ---- write
    xpFill.style.transform = `scaleX(${p})`;
    runner.style.left = `calc(${(p * 100).toFixed(2)}% - ${(p * 22).toFixed(1)}px)`;
    xp.classList.toggle("is-done", p > .995);
    if (dy) {
      runner.classList.add("is-running"); runner.classList.toggle("is-back", dy < 0);
      clearTimeout(runStop); runStop = setTimeout(() => runner.classList.remove("is-running"), 160);
      if (!reduce) { warpTarget = clamp(dy / 50, -1, 1); lastScrollAt = performance.now(); }
    }
    if (reduce) return;

    if (y < vh * 1.3) {   // hero drifts up and fades
      const h = clamp(y / vh);
      heroIn.style.transform = `translate3d(0, ${(y * .38).toFixed(1)}px, 0) scale(${(1 - h * .08).toFixed(4)})`;
      heroIn.style.opacity = (1 - h * 1.25).toFixed(3);
    }
    { // featured card tilts up into place
      const k = clamp(1 - (fr.top - vh * .02) / (vh * .7));
      featEl.style.transform = `perspective(1400px) rotateX(${((1 - k) * 18).toFixed(2)}deg) scale(${(.9 + .1 * k).toFixed(4)})`;
      featEl.style.opacity = (.2 + .8 * k).toFixed(3);
      if (featImg) featImg.style.setProperty("--py", `${(((fr.top + fr.height / 2) - vh / 2) * -.08).toFixed(1)}px`);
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
      const k = clamp(-pr.top / travel), x = k * travel;
      track.style.transform = `translate3d(${(-x).toFixed(1)}px, 0, 0)`;
      artCards.forEach((c, i) => {
        const d = (cardGeo[i] - x - vw / 2) / vw;
        c.style.setProperty("--ry", `${(-d * 22).toFixed(2)}deg`);
        c.style.setProperty("--sc", (1 - Math.min(.14, Math.abs(d) * .16)).toFixed(3));
        c.style.setProperty("--lift", `${(Math.abs(d) * 30).toFixed(1)}px`);
      });
    }
    { // quest log: the line fills and each node lights as you pass it
      const k = clamp((vh * .62 - tr.top) / tr.height);
      tl.style.setProperty("--fill", k.toFixed(4));
      const lim = k * tr.height;
      tlItems.forEach(li => li.classList.toggle("is-lit", li.offsetTop + 24 < lim));
    }
  };
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener("scroll", kick, { passive: true });
  addEventListener("resize", () => { layout(); kick(); });
  addEventListener("load", () => { layout(); kick(); });
  layout(); frame();
})();
