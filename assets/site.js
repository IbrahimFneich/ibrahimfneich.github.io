/* Ibrahim Fneich — what the pages do. No libraries.
   Every page is plain HTML and works without this file. With it, links inside the site are loaded in place,
   so pages can slide past each other and the head can travel from one page to the next. */
(() => {
  'use strict';

  const one = (sel, root = document) => root.querySelector(sel);
  const all = (sel, root = document) => [...root.querySelectorAll(sel)];
  const mid = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const phone = () => matchMedia('(max-width: 760px)').matches;
  const inOut = p => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
  const noise = (a, b, seed) => { const v = Math.sin(a * 127.1 + b * 311.7 + seed) * 43758.5453; return v - Math.floor(v); };
  const frame = one('.frame');

  /* one shared record of where the mouse is */
  const mouse = { on: false, x: 0, y: 0, at: 0 };
  addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse') return;
    mouse.on = true; mouse.x = e.clientX; mouse.y = e.clientY; mouse.at = performance.now();
  }, { passive: true });
  document.addEventListener('mouseleave', () => { mouse.on = false; });

  /* ==========================================================================
     The sky: fine dust that trails the pointer, on a soft glow. A click sends out one ring.
     ========================================================================== */
  (() => {
    const dustEl = one('.sky-dust'), glowEl = one('.sky-glow');
    if (!dustEl || !glowEl || calm) return;
    const dust = dustEl.getContext('2d'), glow = glowEl.getContext('2d');
    const GRID = 6, DOT = 3, LIFE = 480, REACH = 172, GLOW = .5, INK = 'rgb(22,58,110)';
    const specks = new Map(), puffs = [], rings = [];
    let ratio = 1, lead = null, tail = null, before = 0, stirred = 0, loop = 0;

    const size = () => {
      ratio = Math.min(2, devicePixelRatio || 1);
      dustEl.width = frame.clientWidth * ratio; dustEl.height = frame.clientHeight * ratio;
      glowEl.width = frame.clientWidth * GLOW; glowEl.height = frame.clientHeight * GLOW;
    };
    const bell = () => (Math.random() + Math.random() + Math.random()) / 1.5 - 1;      // -1..1, mostly near 0
    const speck = (x, y, spread, life) => {
      const gx = Math.round((x + bell() * spread) / GRID), gy = Math.round((y + bell() * spread) / GRID), key = gx + ':' + gy;
      const old = specks.get(key);
      if (old) old.life = Math.min(1, old.life + .3); else specks.set(key, { gx, gy, life });
    };
    const square = (gx, gy) => dust.fillRect(gx * GRID * ratio, gy * GRID * ratio, DOT * ratio, DOT * ratio);

    const draw = now => {
      const dt = Math.min(64, now - (before || now)); before = now;
      let chasing = false;
      if (lead && tail) {
        const x = tail.x + (lead.x - tail.x) * .07, y = tail.y + (lead.y - tail.y) * .07, moved = Math.hypot(x - tail.x, y - tail.y);
        if (moved > 2 && now - stirred < 90) puffs.push({ x, y, vx: (x - tail.x) * .9, vy: (y - tail.y) * .9, r: 90 + Math.min(80, moved * 3.4), life: 1 });
        tail = { x, y };
        for (let n = Math.min(120, Math.round(moved * 5)); n > 0; n--) speck(x, y, REACH * (Math.random() < .55 ? .38 : 1), .45 + Math.random() * .55);
        chasing = Math.hypot(lead.x - x, lead.y - y) > .5;
      }

      dust.clearRect(0, 0, dustEl.width, dustEl.height); dust.fillStyle = INK;
      for (const [key, s] of specks) {
        s.life -= dt / LIFE;
        if (s.life <= 0) { specks.delete(key); continue; }
        dust.globalAlpha = s.life * .18 * (.72 + .28 * Math.sin(now * .011 + s.gx * .9 + s.gy * 1.3));
        square(s.gx, s.gy);
      }
      for (let i = rings.length - 1; i >= 0; i--) {
        const ring = rings[i], age = (now - ring.born) / 700;
        if (age >= 1) { rings.splice(i, 1); continue; }
        const r = 6 + (1 - Math.pow(1 - age, 3)) * 90, count = Math.max(10, Math.round(2 * Math.PI * r / GRID)), seen = new Set();
        dust.globalAlpha = (1 - age) * .22;
        for (let k = 0; k < count; k++) {
          if (noise(k, 0, ring.seed) < .25) continue;                                   // a broken ring, not a solid one
          const a = k / count * Math.PI * 2, gx = Math.round((ring.x + Math.cos(a) * r) / GRID), gy = Math.round((ring.y + Math.sin(a) * r) / GRID);
          if (seen.has(gx + ':' + gy)) continue;
          seen.add(gx + ':' + gy); square(gx, gy);
        }
      }

      glow.clearRect(0, 0, glowEl.width, glowEl.height);
      for (let i = puffs.length - 1; i >= 0; i--) {
        const p = puffs[i], k = dt / 16.7, slow = Math.pow(.93, k);
        p.x += p.vx * k; p.y += p.vy * k; p.vx *= slow; p.vy *= slow; p.r += 2 * k; p.life -= dt / 1000;
        if (p.life <= 0) { puffs.splice(i, 1); continue; }
        const speed = Math.hypot(p.vx, p.vy), stretch = 1 + Math.min(1.6, speed * .12), r = p.r * (1 + .07 * Math.sin(now * .009 + p.x * .02)) * GLOW;
        glow.save(); glow.translate(p.x * GLOW, p.y * GLOW); glow.rotate(Math.atan2(p.vy, p.vx)); glow.scale(stretch, 1 / Math.sqrt(stretch));
        const paint = glow.createRadialGradient(0, 0, 0, 0, 0, r), a = p.life * p.life;
        paint.addColorStop(0, `rgba(240,246,254,${(a * .2).toFixed(3)})`); paint.addColorStop(.6, `rgba(226,236,251,${(a * .095).toFixed(3)})`); paint.addColorStop(1, 'rgba(226,236,251,0)');
        glow.fillStyle = paint; glow.beginPath(); glow.arc(0, 0, r, 0, Math.PI * 2); glow.fill(); glow.restore();
      }
      loop = specks.size || puffs.length || rings.length || chasing ? requestAnimationFrame(draw) : (before = 0);
    };
    const wake = () => { if (!loop) loop = requestAnimationFrame(draw); };
    const spot = e => { const box = frame.getBoundingClientRect(); return { x: e.clientX - box.left, y: e.clientY - box.top }; };

    size(); addEventListener('resize', size);
    addEventListener('pointermove', e => {
      if (e.pointerType === 'touch') return;
      lead = spot(e); if (!tail) tail = { ...lead };
      stirred = performance.now(); wake();
    }, { passive: true });
    document.documentElement.addEventListener('pointerleave', () => { lead = tail = null; });
    addEventListener('pointerdown', e => {
      if (e.pointerType === 'touch' || e.button || e.target.closest('.head, dialog')) return;   // the head has its own effect
      const { x, y } = spot(e);
      rings.push({ x, y, born: performance.now(), seed: Math.random() * 99 });
      puffs.push({ x, y, vx: 0, vy: 0, r: 60, life: .8 });
      for (let n = 0; n < 40; n++) speck(x, y, 40 * (Math.random() < .6 ? .5 : 1), .5 + Math.random() * .5);
      wake();
    });
  })();

  /* ==========================================================================
     Smooth wheel scrolling for one page. Keys, touch and the scroll bar stay native.
     ========================================================================== */
  function glide(el, signal) {
    let at = el.scrollTop, goal = at, raf = 0, trip = null;
    const end = () => el.scrollHeight - el.clientHeight;
    const step = now => {
      if (trip) {
        const p = mid((now - trip.from) / trip.ms, 0, 1);
        el.scrollTop = at = trip.y0 + (trip.y1 - trip.y0) * inOut(p);
        if (p < 1) { raf = requestAnimationFrame(step); return; }
        const done = trip.done; goal = at; trip = null; raf = 0;
        if (done) done();
        return;
      }
      at += (goal - at) * .11;
      if (Math.abs(goal - at) < .4) { el.scrollTop = at = goal; raf = 0; return; }
      el.scrollTop = at;
      raf = requestAnimationFrame(step);
    };
    el.addEventListener('wheel', e => {
      if (e.ctrlKey || e.target.closest('.chat__log')) return;       // pinch zoom; the message thread scrolls by itself
      e.preventDefault();
      if (trip) return;
      const unit = e.deltaMode === 1 ? 18 : e.deltaMode === 2 ? el.clientHeight : 1;
      goal = mid(goal + e.deltaY * unit, 0, end());
      if (!raf) raf = requestAnimationFrame(step);
    }, { passive: false, signal });
    el.addEventListener('scroll', () => { if (!raf) at = goal = el.scrollTop; }, { passive: true, signal });
    signal.addEventListener('abort', () => cancelAnimationFrame(raf));
    return {
      to(y, ms = 800, done) {
        trip = { y0: el.scrollTop, y1: mid(y, 0, end()), from: performance.now(), ms, done };
        if (!raf) raf = requestAnimationFrame(step);
      },
    };
  }

  /* ==========================================================================
     The head as it looks right now, on a canvas (picture + the drawn eyes). Used by the pixel effect.
     ========================================================================== */
  function portrait(head) {
    const lean = one('.head__lean', head), img = one('img', lean), box = img.getBoundingClientRect();
    const k = Math.min(2, devicePixelRatio || 1), w = Math.max(1, Math.round(box.width * k)), h = Math.max(1, Math.round(box.height * k));
    const cv = Object.assign(document.createElement('canvas'), { width: w, height: h }), c = cv.getContext('2d');
    if (img.complete && img.naturalWidth) c.drawImage(img, 0, 0, w, h);
    const view = one('.eyes', lean).viewBox.baseVal, sx = w / view.width, sy = h / view.height;
    c.setTransform(sx, 0, 0, sy, -view.x * sx, -view.y * sy);
    all('.eye', lean).forEach(eye => {
      const white = new Path2D(eye.firstElementChild.getAttribute('d')), lash = new Path2D(eye.lastElementChild.getAttribute('d'));
      const shift = new DOMMatrix(getComputedStyle(one('.iris', eye)).transform);
      c.fillStyle = '#efefef'; c.fill(white);
      c.save(); c.clip(white); c.translate(shift.e, shift.f);
      all('circle', eye).forEach(dot => {
        const fill = dot.getAttribute('fill');
        c.globalAlpha = +dot.getAttribute('opacity') || 1;
        c.fillStyle = fill.startsWith('url') ? '#6b4c1e' : fill;
        c.beginPath(); c.arc(+dot.getAttribute('cx'), +dot.getAttribute('cy'), +dot.getAttribute('r'), 0, Math.PI * 2); c.fill();
      });
      c.restore(); c.fillStyle = '#1a1310'; c.fill(lash);
    });
    return { w, h, k, box, px: c.getImageData(0, 0, w, h).data };
  }

  /* ==========================================================================
     Search. One box over the projects, the two series, the tools, the pages and a few things to do.
     It reads site.json the first time it is opened. What it finds opens in place, like any link.
     ========================================================================== */
  const apple = /Mac|iPhone|iPad/.test(navigator.platform);
  const find = (() => {
    const box = one('#find');
    if (!box || !box.showModal) return () => {};
    const input = one('input', box), list = one('.find__list', box), side = one('.find__side', box), token = one('.find__tool', box), said = one('.find__said', box);
    if (!apple) all('[data-mod]', box).forEach(key => { key.textContent = 'Ctrl'; });
    const make = (tag, cls, text) => { const el = document.createElement(tag); if (cls) el.className = cls; if (text !== undefined) el.textContent = text; return el; };
    const HEADS = { project: 'Projects', folder: 'Folders', tool: 'Tools', page: 'Pages', act: 'Things to do' };
    const MARKS = {
      tool: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="m7 6-4 4 4 4M13 6l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
      page: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 2.5h6.5L15 6v11.5H5zM11.5 2.5V6H15" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
      act: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M11 2.5 4.5 11H10l-1 6.5L15.5 9H10z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    };
    let rows = null, shown = [], at = 0, tool = null;

    /* everything that can be found, as one flat list */
    const load = async () => {
      const got = await fetch(box.dataset.src);
      if (!got.ok) throw new Error(got.status);
      const site = await got.json(), series = Object.fromEntries(site.series.map(s => [s.id, s.title]));
      const projects = site.projects.map(p => ({
        type: 'project', title: p.title, sub: p.kind, p, live: p.links && p.links[0] ? p.links[0].url : '',
        hay: [p.title, p.series_name, p.kind, p.one_liner, series[p.series], p.started, ...p.stack, ...p.languages].join(' ').toLowerCase(),
        run: () => go(`/work/${p.slug}/`),
      }));
      const folders = site.series.map(s => {
        const inside = site.projects.filter(p => p.series === s.id);
        return { type: 'folder', title: s.title, sub: `${inside.length} ${s.unit}`, inside, hay: `${s.title} ${s.unit}`.toLowerCase(), run: () => go(`/work/#series-${s.id}`) };
      });
      const tools = site.me.stack.map(name => {
        const names = name.split(' and '), inside = site.projects.filter(p => p.stack.some(t => names.includes(t)));     // "HTML and CSS" is two tools on a project
        const row = { type: 'tool', title: name, sub: inside.length ? `${inside.length} ${inside.length === 1 ? 'project' : 'projects'}` : 'at work', inside, hay: name.toLowerCase(), stay: true };
        row.run = () => { if (inside.length) { tool = row; input.value = ''; fill(); } };                              // a tool lists what was built with it
        return row;
      });
      const pages = [['Home', '/', 'The desk: my head and eight things to open'], ['About', '/about/', 'Who I am, what I work on, my tools'], ['Work', '/work/', `All ${site.projects.length} projects`], ['Contact', '/contact/', 'Write me a message']]
        .map(([title, href, line]) => ({ type: 'page', title, sub: 'Page', line, hay: title.toLowerCase(), run: () => go(href) }));
      const acts = [
        { title: 'Copy my email address', line: site.me.email, stay: true, run: () => navigator.clipboard.writeText(site.me.email).then(() => 'Copied', () => `Not copied. It is ${site.me.email}`) },
        { title: 'Write me an email', line: 'Opens your own mail app, addressed to me', run: () => { location.href = `mailto:${site.me.email}`; } },
        { title: 'Open my GitHub', line: site.me.github.replace('https://', ''), run: () => { window.open(site.me.github, '_blank', 'noopener'); } },
        { title: 'Read the site notes', line: `Version ${site.version}: what changed, and when`, run: () => one('#notes').showModal() },
      ].map(act => ({ ...act, type: 'act', sub: 'Action', hay: act.title.toLowerCase() }));
      rows = [...projects, ...folders, ...tools, ...pages, ...acts];
    };

    const match = text => {
      if (tool) return tool.inside.map(p => rows.find(r => r.p === p)).filter(r => r.hay.includes(text));
      if (!text) return [...rows.filter(r => r.type === 'page'), ...rows.filter(r => r.type === 'project' && r.p.home), ...rows.filter(r => r.type === 'act')];     // before a word is typed: the pages, what is on the desk, what can be done
      const words = text.split(/\s+/), order = Object.keys(HEADS);
      const rank = r => (r.title.toLowerCase().startsWith(text) ? 0 : r.title.toLowerCase().includes(text) ? 1 : 2);
      return rows.filter(r => words.every(word => r.hay.includes(word))).sort((a, b) => order.indexOf(a.type) - order.indexOf(b.type) || rank(a) - rank(b));
    };

    const icon = p => {                                       // a project's drawn icon, or its two letters until it has one
      const img = Object.assign(make('img'), { src: `/assets/icons/${p.slug}.svg`, alt: '' });
      img.addEventListener('error', () => { const two = make('span', 'find__mark', p.icon.text); Object.assign(two.style, { background: p.icon.bg, color: p.icon.fg }); img.replaceWith(two); });
      return img;
    };
    const mark = r => {
      if (r.type === 'project') return icon(r.p);
      const box = make('span', 'find__mark');
      if (r.type === 'folder') box.append(one('#folder-art').content.cloneNode(true)); else box.innerHTML = MARKS[r.type];
      return box;
    };
    const icons = set => { const grid = make('div', 'find__icons'); set.forEach(p => grid.append(icon(p))); return grid; };

    /* what stands beside the list: the chosen thing, a little larger */
    const preview = r => {
      side.replaceChildren();
      if (!r) return;
      if (r.type === 'project') {
        const shot = r.p.card || (r.p.shots || []).find(s => !s.tall);
        if (shot) side.append(Object.assign(make('img', 'find__shot'), { src: `/assets/shots/${shot.file}`, alt: '' }));
        const tags = make('p', 'find__tags'); r.p.stack.forEach(t => tags.append(make('span', '', t)));
        side.append(make('h3', '', r.title), make('p', 'find__meta', `${r.p.kind}, ${r.p.started}`), make('p', '', r.p.one_liner), tags);
      } else if (r.type === 'folder') side.append(make('h3', '', r.title), make('p', 'find__meta', r.sub), icons(r.inside));
      else if (r.type === 'tool') side.append(make('h3', '', r.title), make('p', 'find__meta', r.inside.length ? `${r.sub} built with it. Enter lists them.` : 'I use it at work. No project on this site is built with it.'), icons(r.inside));
      else side.append(make('h3', '', r.title), make('p', 'find__meta', r.line));
    };

    const pick = n => {
      at = mid(n, 0, shown.length - 1);
      all('[role=option]', list).forEach((row, i) => { row.setAttribute('aria-selected', i === at); if (i === at) row.scrollIntoView({ block: 'nearest' }); });
      if (shown.length) input.setAttribute('aria-activedescendant', `find-${at}`); else input.removeAttribute('aria-activedescendant');
      preview(shown[at]);
    };
    const fill = () => {
      const text = input.value.trim().toLowerCase();
      shown = match(text);
      token.hidden = !tool; token.textContent = tool ? `Built with ${tool.title}` : '';
      input.placeholder = tool ? 'Filter these, or press delete to go back' : 'Search projects, tools and pages';
      said.textContent = '';
      list.replaceChildren();
      let last = null;
      shown.forEach((r, n) => {
        if (r.type !== last && !tool) { const head = make('li', 'find__head', text || r.type !== 'project' ? HEADS[r.type] : 'On the desk'); head.setAttribute('role', 'presentation'); list.append(head); last = r.type; }
        const row = make('li'); row.id = `find-${n}`; row.dataset.n = n; row.setAttribute('role', 'option');
        row.append(mark(r), make('span', 'find__name', r.title), make('small', '', r.sub));
        list.append(row);
      });
      if (!shown.length) list.append(make('li', 'find__none', `Nothing here is called “${input.value.trim()}”. Try a tool, such as Flutter, or a kind, such as app.`));
      pick(0);
    };

    const run = (r, live) => {
      if (!r) return;
      if (live && r.live) { box.close(); window.open(r.live, '_blank', 'noopener'); return; }
      if (!r.stay) box.close();
      const told = r.run();
      if (told && told.then) told.then(words => { said.textContent = words; });
    };
    const open = async () => {
      if (box.open) return;
      tool = null; input.value = '';
      box.showModal();
      if (!rows) {
        list.replaceChildren(make('li', 'find__none', 'Loading…')); side.replaceChildren();
        try { await load(); } catch { rows = null; list.replaceChildren(make('li', 'find__none', 'The search could not load. Check your connection, then open it again.')); return; }
      }
      fill();
    };

    input.addEventListener('input', () => { if (rows) fill(); });
    input.addEventListener('keydown', e => {
      if (!rows) return;
      if (e.key === 'ArrowDown') { e.preventDefault(); pick(at + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); pick(at - 1); }
      else if (e.key === 'Enter') { e.preventDefault(); run(shown[at], e.metaKey || e.ctrlKey); }
      else if (e.key === 'Backspace' && !input.value && tool) { tool = null; fill(); }
    });
    list.addEventListener('pointermove', e => { const row = e.target.closest('[role=option]'); if (row && +row.dataset.n !== at) pick(+row.dataset.n); });
    list.addEventListener('click', e => { const row = e.target.closest('[role=option]'); if (row) run(shown[+row.dataset.n], e.metaKey || e.ctrlKey); });
    box.addEventListener('click', e => { if (e.target === box) box.close(); });            // a click on the dimmed page around it
    addEventListener('keydown', e => {
      const typing = e.target.closest && e.target.closest('input, textarea, [contenteditable]');
      const combo = e.key.toLowerCase() === 'k' && (e.metaKey || e.ctrlKey) && !e.altKey && !e.shiftKey;
      if (!combo && (e.key !== '/' || typing || e.metaKey || e.ctrlKey || e.altKey)) return;
      if (one('dialog[open]:not(#find)')) return;                                          // the site notes are open
      e.preventDefault();
      if (box.open) box.close(); else open();
    });
    return open;
  })();

  /* ==========================================================================
     Everything one page needs. It all stops when the page is swapped out (the returned controller is aborted).
     ========================================================================== */
  function wire(page) {
    const off = new AbortController(), signal = off.signal;
    const on = (target, type, fn, opts = {}) => target.addEventListener(type, fn, { ...opts, signal });
    const atEnd = fn => signal.addEventListener('abort', fn);
    const q = sel => one(sel, page), qa = sel => all(sel, page);
    const bar = q('.bar'), menu = q('.menu');
    const scroll = calm ? { to(y, ms, done) { page.scrollTop = y; if (done) done(); } } : glide(page, signal);

    /* ---------- windows: the three lights become buttons: close, roll up, full size ---------- */
    const lightsOf = (box, close, grow) => {
      const lights = one('.win__lights', box);
      const [a, b, c] = [['shut', close, '×'], ['roll', 'Roll this window up', '−'], ['grow', grow, '+']].map(([kind, label, mark]) => {
        const light = Object.assign(document.createElement('button'), { type: 'button', className: `light light--${kind}`, title: label });
        light.setAttribute('aria-label', label); light.dataset.mark = mark;
        return light;
      });
      lights.replaceChildren(a, b, c); lights.removeAttribute('aria-hidden'); lights.classList.add('is-live');
      b.setAttribute('aria-pressed', 'false');
      return { shut: a, roll: b, grow: c };
    };
    const morph = (el, change) => {     // a change of height, eased
      const before = el.offsetHeight; change(); const after = el.offsetHeight;
      if (!calm && before !== after) el.animate([{ height: `${before}px` }, { height: `${after}px` }], { duration: 320, easing: EASE });
    };
    qa('.pane, .more').forEach(box => {
      const more = box.matches('.more'), body = more ? one('.more__in', box) : box;
      const [name, count] = more ? [box.getAttribute('aria-label'), `${all('.piece', box).length} projects`] : one('.pane__bar', box).textContent.trim().split(/\s*·\s*/);
      const whole = more ? (q('.case-head__row a.chip--quiet') || { href: '/work/' }).href : '';     // where the whole list is
      const { shut, roll, grow } = lightsOf(box, 'Close this window', more ? 'Open the whole list on the Work page' : 'Bring this window to full size');
      const rollTo = up => morph(body, () => { box.classList.toggle('is-rolled', up); roll.setAttribute('aria-pressed', String(up)); });
      on(roll, 'click', () => rollTo(!box.classList.contains('is-rolled')));
      on(grow, 'click', () => {
        if (more) { go(whole); return; }
        const big = !box.classList.contains('is-big');
        morph(box, () => { box.classList.remove('is-rolled'); roll.setAttribute('aria-pressed', 'false'); box.classList.toggle('is-big', big); });
        grow.setAttribute('aria-pressed', String(big));
        scroll.to(Math.max(0, page.scrollTop + box.getBoundingClientRect().top - page.getBoundingClientRect().top - 90), 600);
      });
      on(shut, 'click', async () => {     // the window closes into a folder that opens it again
        const stub = Object.assign(document.createElement('button'), { type: 'button', className: `item item--folder stub${more ? ' stub--more' : ''}` });
        stub.innerHTML = '<span class="item__tile"></span><span class="item__name"></span><span class="item__count"></span>';
        one('.item__tile', stub).append(one('#folder-art').content.cloneNode(true));
        one('.item__name', stub).textContent = name; one('.item__count', stub).textContent = count;
        stub.setAttribute('aria-label', `${name}: open this window again`);
        if (!calm) await box.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scale(.94)' }], { duration: 200, easing: 'ease-in' }).finished;
        box.hidden = true; box.before(stub); stub.focus({ preventScroll: true });
        if (!calm) stub.animate([{ opacity: 0, transform: 'scale(.8)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: EASE });
        on(stub, 'click', () => {
          stub.remove(); box.hidden = false; shut.focus({ preventScroll: true });
          if (!calm) box.animate([{ opacity: 0, transform: 'scale(.94)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: EASE });
        });
      });
    });

    /* ---------- top bar: glass once scrolled, links fold into a menu when they do not fit, live clock ---------- */
    const glass = () => bar.classList.toggle('is-glass', page.scrollTop > 8);
    on(page, 'scroll', glass, { passive: true }); glass();

    const toggle = q('.menu__toggle');
    const open = yes => { menu.classList.toggle('is-open', yes); toggle.setAttribute('aria-expanded', yes); };
    const fitMenu = () => {
      bar.classList.remove('is-tight');
      const style = getComputedStyle(bar), room = bar.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
      const chips = q('.bar .chips'), beside = chips && getComputedStyle(chips).display !== 'none' ? chips.offsetWidth + 12 : 0;
      const tight = menu.scrollWidth + beside > room - 20;
      bar.classList.toggle('is-tight', tight);
      if (!tight) open(false);
    };
    on(toggle, 'click', e => { e.stopPropagation(); open(!menu.classList.contains('is-open')); });
    on(document, 'click', e => { if (!menu.contains(e.target)) open(false); });
    on(document, 'keydown', e => { if (e.key === 'Escape') open(false); });
    qa('[data-find]').forEach(button => on(button, 'click', find));
    if (!apple) qa('.bar [data-mod]').forEach(key => { key.textContent = 'Ctrl K'; });
    on(window, 'resize', fitMenu); fitMenu();
    if (document.fonts) document.fonts.ready.then(() => { if (!signal.aborted) fitMenu(); });

    const clock = q('[data-clock]');
    if (clock) {
      const tell = () => {
        const part = {};
        new Intl.DateTimeFormat('en-GB', { timeZone: clock.dataset.clock, weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
          .formatToParts(new Date()).forEach(p => { part[p.type] = p.value; });
        clock.textContent = `${part.weekday} ${part.day} ${part.month}, ${part.hour}:${part.minute}`;
      };
      try { tell(); const tick = setInterval(tell, 15000); atEnd(() => clearInterval(tick)); fitMenu(); } catch { /* no such time zone here: the chip stays empty and hidden */ }
    }

    /* ---------- the head: leans a little toward the pointer ---------- */
    const heads = qa('.head');
    if (!calm) {
      const leans = qa('.head__lean');
      on(window, 'pointermove', e => {
        if (e.pointerType === 'touch') return;
        leans.forEach(el => {
          const box = el.getBoundingClientRect();
          const x = mid((e.clientX - box.left - box.width / 2) / (innerWidth / 2), -1, 1), y = mid((e.clientY - box.top - box.height / 2) / (innerHeight / 2), -1, 1);
          el.style.rotate = `${(x * 3).toFixed(2)}deg`;
          el.style.translate = `${(x * 9).toFixed(1)}px ${(y * 6).toFixed(1)}px`;
        });
      });
      on(document.documentElement, 'pointerleave', () => leans.forEach(el => { el.style.rotate = el.style.translate = ''; }));
    }

    /* ---------- the head: eyes follow the pointer, or wander when there is none ---------- */
    if (heads.length && !calm) {
      const eyes = heads.map(el => ({ el, irises: all('.iris', el), x: 0, y: 0 }));
      let wander = { x: 0, y: 0 }, until = 0;
      const look = now => {
        if (signal.aborted) return;
        eyes.forEach(h => {
          const box = h.el.getBoundingClientRect();
          if (box.bottom < -60 || box.top > innerHeight + 60) return;
          let tx, ty;
          if (mouse.on && now - mouse.at < 6000) {
            const dx = mouse.x - (box.left + box.width / 2), dy = mouse.y - (box.top + box.height * .52), far = Math.hypot(dx, dy) || 1, pull = Math.pow(Math.min(1, far / 220), .8);
            tx = dx / far * pull; ty = dy / far * pull;
          } else {
            if (now > until) { wander = Math.random() < .35 ? { x: 0, y: 0 } : { x: Math.random() * 2 - 1, y: Math.random() * 1.2 - .6 }; until = now + 1400 + Math.random() * 2200; }
            tx = wander.x; ty = wander.y;
          }
          h.x += (tx - h.x) * .2; h.y += (ty - h.y) * .2;
          // how far an iris may travel, in the eye drawing's own units: wider than tall, and less upward (the lid)
          const move = `translate(${(h.x * 17).toFixed(2)}px, ${(h.y * (h.y > 0 ? 8 : 4)).toFixed(2)}px)`;
          h.irises.forEach(iris => { iris.style.transform = move; });
        });
        requestAnimationFrame(look);
      };
      requestAnimationFrame(look);
    }

    /* ---------- the head: a click or a drag breaks it into pixels for a moment ---------- */
    if (!calm) heads.forEach(head => {
      const lean = one('.head__lean', head);
      const SIZES = [2, 3, 4, 6, 4, 3, 2], BEAT = 60, RIPPLE = 760;      // block sizes in px, out and back; ms per size; ms per ripple
      let shot = null, fx = null, ink = null, marks = [], raf = 0, held = false, last = null;

      const begin = () => {
        shot = portrait(head);
        fx = Object.assign(document.createElement('canvas'), { className: 'head__fx', width: shot.w, height: shot.h });
        lean.append(fx); ink = fx.getContext('2d');
      };
      const colour = (x, y) => {                                         // the head's colour at a point (px of the head box), or null outside it
        const i = (mid(Math.round(y * shot.k), 0, shot.h - 1) * shot.w + mid(Math.round(x * shot.k), 0, shot.w - 1)) * 4;
        return shot.px[i + 3] > 60 ? `rgb(${shot.px[i]},${shot.px[i + 1]},${shot.px[i + 2]})` : null;
      };
      const blocks = (mark, size, reach, keep) => {                      // paint the head as flat squares wherever keep() says so
        for (let gy = Math.floor((mark.y - reach) / size); gy * size < mark.y + reach; gy++)
          for (let gx = Math.floor((mark.x - reach) / size); gx * size < mark.x + reach; gx++) {
            const cx = (gx + .5) * size, cy = (gy + .5) * size;
            if (!keep(Math.hypot(cx - mark.x, cy - mark.y), noise(gx, gy, mark.seed + size))) continue;
            const fill = colour(cx, cy);
            if (!fill) continue;
            ink.fillStyle = fill; ink.fillRect(gx * size * shot.k, gy * size * shot.k, size * shot.k + 1, size * shot.k + 1);
          }
      };
      const paint = now => {
        ink.clearRect(0, 0, shot.w, shot.h);
        marks = marks.filter(m => now - m.born < (m.ripple ? RIPPLE : SIZES.length * BEAT));
        marks.forEach(m => {
          const age = now - m.born;
          if (!m.ripple) {                                               // a ragged patch that coarsens, then heals
            const size = SIZES[mid(Math.floor(age / BEAT), 0, SIZES.length - 1)], r = 10 + size * 3;
            blocks(m, size, r * 1.5, (far, rnd) => far < r * (.55 + rnd * .95));
            return;
          }
          [[0, 4, 62, 10], [.22, 3, 46, 7]].forEach(([wait, size, travel, width]) => {       // two rings of squares spreading out
            const p = mid((age / RIPPLE - wait) / (1 - wait), 0, 1);
            if (p <= 0 || p >= 1) return;
            const r = 4 + (1 - Math.pow(1 - p, 3)) * travel, band = width * (1 - p * .6);
            ink.globalAlpha = 1 - p * p;
            blocks(m, size, r + band * 2, (far, rnd) => Math.abs(far - r) < band * (.35 + rnd * 1.1));
            ink.globalAlpha = 1;
          });
        });
        if (marks.length || held) raf = requestAnimationFrame(paint);
        else { fx.remove(); shot = fx = ink = null; raf = 0; }
      };
      const crumbs = (x, y, count, spread) => {                          // little squares of the head's own colours fly off
        for (let n = 0; n < count; n++) {
          let px = x, py = y, fill = null;
          for (let tries = 0; tries < 30 && !fill; tries++) { px = x + (Math.random() - .5) * spread; py = y + (Math.random() - .5) * spread; fill = colour(px, py); }
          if (!fill) continue;
          const size = 3 + Math.random() * 4, turn = Math.random() * Math.PI * 2, far = 35 + Math.random() * 55;
          const bit = Object.assign(document.createElement('i'), { className: 'head__bit' });
          Object.assign(bit.style, { left: `${x - size / 2}px`, top: `${y - size / 2}px`, width: `${size}px`, height: `${size}px`, background: fill });
          lean.append(bit);
          bit.animate([{ opacity: 0, transform: 'none' }, { opacity: .95, offset: .1 }, { opacity: 0, transform: `translate(${Math.cos(turn) * far}px, ${Math.sin(turn) * far + 8}px) scale(.4)` }],
            { duration: 600 + Math.random() * 350, delay: Math.random() * 90, easing: 'cubic-bezier(.15,.75,.3,1)', fill: 'both' }).finished.then(() => bit.remove(), () => bit.remove());
        }
      };
      const mark = (e, count, spread, ripple) => {
        const x = e.clientX - shot.box.left, y = e.clientY - shot.box.top;
        marks.push({ x, y, born: performance.now(), seed: Math.random() * 1000, ripple });
        crumbs(x, y, count, spread); last = { x: e.clientX, y: e.clientY };
        if (!raf) raf = requestAnimationFrame(paint);
      };
      on(head, 'dragstart', e => e.preventDefault());
      on(head, 'pointerdown', e => {
        if (e.button) return;
        if (!shot) begin();
        held = e.pointerType !== 'touch';                                // a touch is one tap, so the page can still scroll
        if (held) head.setPointerCapture(e.pointerId);
        mark(e, 14, 40, true);
      });
      on(head, 'pointermove', e => { if (held && shot && Math.hypot(e.clientX - last.x, e.clientY - last.y) >= 9) mark(e, 3, 24, false); });
      on(head, 'pointerup', () => { held = false; });
      on(head, 'pointercancel', () => { held = false; });
      atEnd(() => cancelAnimationFrame(raf));
    });

    /* ---------- icons: a click picks one, a double click (second tap, Enter) opens it; home icons can be dragged ---------- */
    const items = qa('.item'), desk = q('.desk');
    const unpick = () => items.forEach(i => i.classList.remove('is-picked'));

    /* a folder on the home page opens a window with the films of its series, beside the head; what lies under the window steps out of its way */
    const wins = qa('.fwin'), icons = qa('.files .item'), self = q('.me'), strip = q('.tour');
    const stepAside = (el, dx, dy) => { el.style.setProperty('--ax', `${dx.toFixed(1)}px`); el.style.setProperty('--ay', `${dy.toFixed(1)}px`); };
    const shutFolders = () => {
      [...icons, self].forEach(el => { if (el) { el.style.removeProperty('--ax'); el.style.removeProperty('--ay'); el.classList.remove('is-away'); } });     // everything goes back to its own spot
      wins.forEach(win => {
        if (!win.classList.contains('is-on')) return;
        win.classList.remove('is-on');
        if (win.contains(document.activeElement)) q(`.item--folder[data-folder="${win.dataset.folder}"]`).focus({ preventScroll: true });
        setTimeout(() => { if (!win.classList.contains('is-on')) win.hidden = true; }, 260);
      });
    };
    const toggleFolder = (folder, byKey) => {
      const win = wins.find(w => w.dataset.folder === folder.dataset.folder), wasOpen = win.classList.contains('is-on');
      shutFolders();
      if (wasOpen) return;
      win.hidden = false;
      const room = desk.getBoundingClientRect(), w = win.offsetWidth, h = win.offsetHeight, edge = 8;
      const box = el => { const r = el.getBoundingClientRect(); return { left: r.left - room.left, right: r.right - room.left, top: r.top - room.top, bottom: r.bottom - room.top }; };
      const moved = (b, dx, dy) => ({ left: b.left + dx, right: b.right + dx, top: b.top + dy, bottom: b.bottom + dy });
      // the sky that can be seen: under the top bar, above the foot (a phone keeps the foot below the screen)
      const lo = Math.max(edge, box(bar).bottom), foot = box(q('.foot')).top, hi = Math.min(room.height - edge, box(page).bottom - edge, foot > lo ? foot : room.height);
      // where each icon rests, whatever it is doing right now: its own spot on the stage, as wide as its name
      const stage = q('.desk__mid'), zero = box(stage), s = parseFloat(getComputedStyle(stage).getPropertyValue('--s')) || 1;
      const rests = icons.map(icon => {
        const half = Math.max(icon.offsetWidth, one('.item__name', icon).offsetWidth) / 2, cx = icon.offsetLeft + icon.offsetWidth / 2;
        return { left: zero.left + (cx - half) * s, right: zero.left + (cx + half) * s, top: zero.top + icon.offsetTop * s, bottom: zero.top + (icon.offsetTop + icon.offsetHeight) * s };
      });
      // the head, its bubble and its line: three boxes, at rest. The middle of .me is the middle of the stage, so any other place is a step it has not yet taken back
      const line = document.createRange(); line.selectNodeContents(q('.me__line'));
      const now = box(self), backX = zero.left - (now.left + now.right) / 2, backY = zero.top - (now.top + now.bottom) / 2;
      let me = [q('.me .head'), q('.say__box'), line].map(part => moved(box(part), backX, backY));
      const from = rests[icons.indexOf(folder)];
      const side = room.width / 2 - 190, onLeft = (from.left + from.right) / 2 < room.width / 2;                // side: the free width beside the head and its line
      // places to try: beside the head, the far side from the folder first (a narrow desk: at its edges), then centred
      const columns = side >= w + 16 ? [room.width - side + (side - w) / 2, (side - w) / 2] : [room.width - w - edge, edge];
      if (!onLeft) columns.reverse();
      columns.push((room.width - w) / 2);
      const rows = [from.top - 12, from.bottom + 14, from.top - h - 14, lo, hi - h];
      const spots = columns.flatMap(x => rows.map(y => [mid(x, edge, room.width - w - edge), mid(y, lo, hi - h)]));
      const shared = ([x, y], b) => Math.max(0, Math.min(x + w, b.right) - Math.max(x, b.left)) * Math.max(0, Math.min(y + h, b.bottom) - Math.max(y, b.top));
      // the window lands where it hides least. The head counts most (it steps aside only on a desk too small to leave it alone), then the folder that was opened
      const caption = strip && strip.classList.contains('is-on') ? [box(strip)] : [];           // during the tour, the caption counts as much as the head
      const cost = spot => [...me, ...caption].reduce((sum, b) => sum + shared(spot, b), 0) * 1000 + rests.reduce((sum, b) => sum + shared(spot, b) * (b === from ? 20 : 1), 0);
      const [x, y] = spots.reduce((best, spot) => (cost(spot) < cost(best) ? spot : best));
      Object.assign(win.style, { left: `${x}px`, top: `${y}px` });
      const hits = (a, b, gap = 8) => a.left < b.right + gap && a.right > b.left - gap && a.top < b.bottom + gap && a.bottom > b.top - gap;
      const pane = { left: x, right: x + w, top: y, bottom: y + h }, inSky = b => b.left >= edge && b.right <= room.width - edge && b.top >= lo && b.bottom <= hi;
      // a desk too small to keep the window off the head: the head steps aside, right, left, down or up, by the shortest way that stays on the sky
      const ways = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([ux, uy]) => {
        const inWay = me.filter(b => (ux ? b.top < pane.bottom + 12 && b.bottom > pane.top - 12 : b.left < pane.right + 12 && b.right > pane.left - 12));
        const far = Math.max(0, ...inWay.map(b => (ux > 0 ? pane.right + 12 - b.left : ux < 0 ? b.right - pane.left + 12 : uy > 0 ? pane.bottom + 12 - b.top : b.bottom - pane.top + 12)));
        return [ux * far, uy * far];
      }).filter(([dx, dy]) => me.every(b => inSky(moved(b, dx, dy)))).sort((a, b) => Math.abs(a[0] + a[1]) - Math.abs(b[0] + b[1]));
      const shift = me.some(b => hits(b, pane, 0)) && ways[0];
      if (shift) { stepAside(self, shift[0] / s, shift[1] / s); me = me.map(b => moved(b, ...shift)); }
      // every icon under the window (or under the head, when it moved) steps to the nearest free place: clear of the window, the head, the other icons and the two bars
      const under = icons.filter((_, n) => hits(rests[n], pane, 12) || (shift && me.some(b => hits(rests[n], b))));
      const taken = [...me, ...rests.filter((_, n) => !under.includes(icons[n]))];
      under.forEach(icon => {
        const b = rests[icons.indexOf(icon)], away = Math.atan2((b.top + b.bottom) / 2 - (y + h / 2), (b.left + b.right) / 2 - (x + w / 2));
        let to = null;                                       // rings of growing reach around its own spot, the side away from the window first
        for (let reach = 8; reach < room.width && !to; reach += 8) {
          for (let turn = 0; turn <= Math.PI && !to; turn += 8 / reach) {
            for (const angle of [away + turn, away - turn]) {
              const spot = moved(b, Math.cos(angle) * reach, Math.sin(angle) * reach);
              if (inSky(spot) && !hits(spot, pane, 12) && !taken.some(t => hits(spot, t))) { to = spot; break; }
            }
          }
        }
        if (!to) { icon.classList.add('is-away'); return; }     // no free place left (a phone): it fades out until the window closes
        taken.push(to); stepAside(icon, (to.left - b.left) / s, (to.top - b.top) / s);
      });
      requestAnimationFrame(() => win.classList.add('is-on'));
      if (byKey) one('.item', win).focus({ preventScroll: true });
    };
    wins.forEach(win => {
      on(one('.fwin__close', win), 'click', shutFolders);
      one('.fwin__foot span', win).textContent = matchMedia('(hover: none)').matches ? ' · tap one twice to open it' : ' · double-click one to open it';
    });
    on(document, 'keydown', e => { if (e.key === 'Escape') shutFolders(); });
    on(window, 'resize', shutFolders);
    let pointerKind = 'mouse';
    items.forEach(item => {
      on(item, 'pointerdown', e => { pointerKind = e.pointerType; });
      if (item.closest('.files')) {
        let grab = null;
        on(item, 'dragstart', e => e.preventDefault());
        on(item, 'pointerdown', e => {
          if (e.button) return;
          const small = phone(), style = getComputedStyle(item), keyX = small ? '--mx' : '--x', keyY = small ? '--my' : '--y';
          grab = { id: e.pointerId, fromX: e.clientX, fromY: e.clientY, keyX, keyY, x: parseFloat(style.getPropertyValue(keyX)), y: parseFloat(style.getPropertyValue(keyY)),
                   scale: parseFloat(getComputedStyle(q('.desk__mid')).getPropertyValue('--s')) || 1, moved: false };
        });
        on(item, 'pointermove', e => {
          if (!grab || e.pointerId !== grab.id) return;
          const dx = (e.clientX - grab.fromX) / grab.scale, dy = (e.clientY - grab.fromY) / grab.scale;
          if (!grab.moved) {
            if (Math.hypot(dx, dy) < 4) return;
            grab.moved = true; item.setPointerCapture(e.pointerId);
            grab.x += parseFloat(item.style.getPropertyValue('--ax')) || 0; grab.y += parseFloat(item.style.getPropertyValue('--ay')) || 0;     // it had stepped aside: the drag starts from there
            unpick(); item.classList.add('is-held', 'is-picked'); shutFolders();
          }
          const halfW = desk.clientWidth / grab.scale / 2, halfH = desk.clientHeight / grab.scale / 2;     // keep it on the sky
          item.style.setProperty(grab.keyX, `${mid(grab.x + dx, 8 - halfW, halfW - item.offsetWidth - 8).toFixed(1)}px`);
          item.style.setProperty(grab.keyY, `${mid(grab.y + dy, 8 - halfH, halfH - item.offsetHeight - 8).toFixed(1)}px`);
        });
        const drop = () => { if (grab && grab.moved) { item.classList.remove('is-held'); item.dataset.dragged = '1'; } grab = null; };
        on(item, 'pointerup', drop); on(item, 'pointercancel', drop);
      }
      const launch = byKey => (item.dataset.folder ? toggleFolder(item, byKey) : go(item.href));     // a folder opens its window, an icon its page
      on(item, 'click', e => {
        if (item.dataset.dragged) { delete item.dataset.dragged; e.preventDefault(); e.stopPropagation(); return; }     // that was a drag
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
        e.preventDefault(); e.stopPropagation();
        if (e.detail === 0 || !item.closest('.files, .fwin')) { launch(e.detail === 0); return; }     // the keyboard, or the lone folder on About
        const again = item.classList.contains('is-picked');
        unpick(); item.classList.add('is-picked');
        if (pointerKind !== 'mouse' && again) launch();
      });
      on(item, 'dblclick', e => { e.preventDefault(); launch(); });
    });
    on(document, 'pointerdown', e => { if (!e.target.closest('.item, .peek')) unpick(); });

    /* ---------- home: a preview card of the project above its icon; its arrow opens the live project ---------- */
    const previewed = qa('.files .item, .fwin .item').filter(i => i.dataset.peekTitle);     // folders have no card
    if (previewed.length) {
      const card = Object.assign(document.createElement('div'), { className: 'peek', innerHTML: '<img alt=""><div class="peek__top"><span></span><span></span></div><p class="peek__line"></p><div class="peek__foot"><p class="peek__hint"></p><a class="peek__go" target="_blank" rel="noopener" tabindex="-1"></a></div>' });
      card.setAttribute('aria-hidden', 'true'); desk.append(card);
      const live = one('.peek__go', card); live.append(one('.chip--ink svg', bar).cloneNode(true));     // the same arrow as on the Work cards
      const touch = matchMedia('(hover: none)').matches;
      let shown = null, showSoon = 0, hideSoon = 0;
      const place = item => {
        const room = desk.getBoundingClientRect(), tile = one('.item__tile', item).getBoundingClientRect(), whole = item.getBoundingClientRect();
        const w = card.offsetWidth, h = card.offsetHeight;
        let x = tile.left + tile.width / 2 - w / 2 - room.left, y = tile.top - h - 12 - room.top, under = false;
        if (y < 8) { y = whole.bottom + 12 - room.top; under = true; }
        x = mid(x, 8, room.width - w - 8); y = mid(y, 8, room.height - h - 8);
        let origin = `${tile.left + tile.width / 2 - room.left - x}px ${under ? 0 : h}px`;
        // during the tour its caption stands at the foot of the desk: a card that would reach it stands beside its icon instead
        const floor = strip && strip.classList.contains('is-on') ? strip.getBoundingClientRect().top - room.top - 8 : Infinity;
        if (y + h > floor) {
          const right = tile.right + 14 - room.left, onRight = right + w <= room.width - 8;
          x = onRight ? right : tile.left - 14 - w - room.left;
          y = mid(tile.top + tile.height / 2 - h / 2 - room.top, 8, floor - h);
          origin = `${onRight ? 0 : w}px ${tile.top + tile.height / 2 - room.top - y}px`;
        }
        Object.assign(card.style, { left: `${x}px`, top: `${y}px`, transformOrigin: origin });
      };
      const show = item => {
        clearTimeout(hideSoon);
        if (item.matches('.is-tucked, .is-held')) return;
        if (shown !== item) {
          const d = item.dataset, picture = one('img', card);
          picture.hidden = !d.peekImg; if (d.peekImg) { picture.src = d.peekImg; picture.alt = d.peekAlt || ''; }
          one('.peek__top span', card).textContent = d.peekTitle; one('.peek__top span:last-child', card).textContent = d.peekKind;
          one('.peek__line', card).textContent = d.peekLine;
          one('.peek__hint', card).textContent = touch ? 'Tap again to open' : 'Double-click to open';
          live.hidden = !d.peekGo; if (d.peekGo) { live.href = d.peekGo; live.title = d.peekGoLabel; }
          shown = item;
        }
        place(item); card.classList.add('is-on');
      };
      const hide = now => { clearTimeout(showSoon); clearTimeout(hideSoon); hideSoon = setTimeout(() => card.classList.remove('is-on'), now ? 0 : 200); };
      on(card, 'pointerenter', () => clearTimeout(hideSoon));                       // on the way to its arrow, the card stays
      on(card, 'pointerleave', e => { if (e.pointerType === 'mouse' && !(shown && shown.classList.contains('is-picked'))) hide(); });
      on(live, 'click', () => hide(true));                                         // the project opens in a new tab: the card has done its work
      previewed.forEach(item => {
        on(item, 'pointerenter', e => { if (e.pointerType === 'mouse') { clearTimeout(showSoon); showSoon = setTimeout(() => show(item), 350); } });
        on(item, 'pointerleave', e => { if (e.pointerType === 'mouse' && !item.classList.contains('is-picked')) hide(); });
        on(item, 'click', () => { if (item.classList.contains('is-picked')) show(item); });
        on(item, 'pointermove', () => { if (item.classList.contains('is-held')) hide(true); });
        on(item, 'pointerup', () => { if (item.dataset.dragged) setTimeout(() => show(item), 60); });
      });
      on(document, 'pointerdown', e => { if (!e.target.closest('.item, .peek')) hide(true); });
      on(document, 'keydown', e => {
        if (e.key === 'Escape') { hide(true); return; }
        if (e.key !== ' ' || e.target.closest('input, textarea, button')) return;
        const pick = previewed.find(i => i.classList.contains('is-picked')) || (document.activeElement && document.activeElement.closest('.item'));
        if (!pick) return;
        e.preventDefault();
        if (card.classList.contains('is-on') && shown === pick) hide(true); else show(pick);
      });
      on(window, 'resize', () => { if (shown && card.classList.contains('is-on')) place(shown); });
      atEnd(() => { clearTimeout(showSoon); clearTimeout(hideSoon); });
    }

    /* ---------- home: fit the stage, count up in the bubble, type the line, send the icons out ---------- */
    if (desk) {
      const stage = q('.desk__mid'), me = q('.me'), say = q('.say'), box = q('.say__box'), words = q('.say__text'), line = q('.me__line'), files = qa('.files .item');
      const fit = () => {
        const [w, h] = phone() ? [350, 770] : [940, 640];
        stage.style.setProperty('--s', Math.min(1, desk.clientWidth / w, desk.clientHeight / h).toFixed(3));
      };
      fit(); on(window, 'resize', fit);

      // one of the hand-placed icon layouts, never the same twice in a row; wide screens spread it outward
      const sets = JSON.parse(desk.dataset.layouts);
      const choose = key => { let n = Math.floor(Math.random() * sets[key].length); if (n === lastSet[key]) n = (n + 1) % sets[key].length; lastSet[key] = n; return sets[key][n]; };
      const scale = parseFloat(stage.style.getPropertyValue('--s')) || 1;
      const wide = mid((desk.clientWidth / scale - 80) / 900, 1, 1.6), tall = mid((desk.clientHeight / scale - 40) / 620, 1, 1.25);
      const big = choose('d'), small = choose('m');
      files.forEach((item, n) => {
        const x = (big[n][0] + 35) * wide - 35, y = (big[n][1] + 50) * tall - 50;
        const set = (name, v) => item.style.setProperty(name, `${v.toFixed(1)}px`);
        set('--x', x); set('--y', y); set('--mx', small[n][0]); set('--my', small[n][1]);
        // the way back to the middle of the head, where the icons start
        if (phone()) { set('--hx', -small[n][0] - 26); set('--hy', -small[n][1] - 30); } else { set('--hx', -x - 35); set('--hy', -y - 35); }
      });

      const letters = [];
      [...line.childNodes].forEach(node => {
        if (node.nodeType !== 3) return;
        const bits = document.createDocumentFragment();
        [...node.textContent].forEach(ch => { const s = Object.assign(document.createElement('span'), { className: 'ch', textContent: ch }); bits.append(s); letters.push(s); });
        node.replaceWith(bits);
      });
      const done = words.dataset.done;
      const offerTour = () => { const button = q('.tour-go'); if (button && !signal.aborted) button.classList.add('is-on'); };
      if (calm || introSeen) {
        letters.forEach(s => s.classList.add('on'));
        offerTour();
      } else {
        introSeen = true;
        me.classList.add('is-waiting'); say.classList.add('is-dark'); say.style.setProperty('--load', 0);
        files.forEach(item => item.classList.add('is-tucked'));
        words.textContent = 'loading 0%';
        const swap = text => {                                           // new words, and the bubble springs to their width
          const from = box.offsetWidth;
          words.textContent = text; box.style.width = 'auto';
          const to = box.offsetWidth;
          box.style.width = `${from}px`; void box.offsetWidth; box.style.width = `${to}px`;
        };
        const type = () => {
          me.classList.remove('is-waiting');
          const caret = Object.assign(document.createElement('span'), { className: 'caret' });
          caret.setAttribute('aria-hidden', 'true');
          let n = 0;
          const key = () => {
            if (signal.aborted) return;
            letters[n].classList.add('on'); letters[n].after(caret); n++;
            if (n < letters.length) setTimeout(key, letters[n - 1].textContent === '.' ? 260 : 36);
            else setTimeout(() => caret.remove(), 1800);
          };
          setTimeout(key, 450);
        };
        const start = performance.now() + 300, span = 2200;
        const count = now => {
          if (signal.aborted) return;
          const p = mid((now - start) / span, 0, 1), eased = 1 - Math.pow(1 - p, 2.2);
          words.textContent = `loading ${Math.round(eased * 100)}%`;
          say.style.setProperty('--load', Math.pow(eased, 2.5).toFixed(3));      // the bubble clears from blue to white as it loads
          say.classList.toggle('is-dark', eased <= .76);
          if (p < 1) { requestAnimationFrame(count); return; }
          setTimeout(() => {
            words.classList.add('is-out');
            setTimeout(() => {
              swap(done); words.classList.remove('is-out'); type();
              setTimeout(() => files.forEach((item, n) => {
                item.style.setProperty('--d', `${n * 60}ms`); item.classList.add('is-flying');
                requestAnimationFrame(() => requestAnimationFrame(() => item.classList.remove('is-tucked')));
              }), 260);
              setTimeout(offerTour, 2000);
            }, 200);
          }, 250);
        };
        requestAnimationFrame(count);
      }
    }

    /* ---------- home: the one-minute tour. A pointer moves by itself and uses the desk as a visitor would.
       It sends a pointer's own events, so the preview card, the folder windows, the dust and the head answer it as they answer a hand.
       The words of each stop are in site.json ---------- */
    const tourGo = q('.tour-go');
    if (strip && tourGo) {
      const hand = q('.tour__hand'), said = one('p', strip), bars = all('.tour__bars b', strip), pause = one('[data-tour-do=pause]', strip);
      const stops = JSON.parse(strip.dataset.stops), root = document.documentElement;
      const send = (target, type, x, y) => target.dispatchEvent(new PointerEvent(type, { clientX: x, clientY: y, pointerType: 'mouse', bubbles: !/enter|leave/.test(type), cancelable: true }));
      const thing = at => {
        const el = at === 'me' ? q('.me .head') : at === 'contact' ? q('.bar a.chip--ink') : q(`.files .item[href="/work/${at}/"], .files .item[data-folder="${at}"]`);
        return el && el.getClientRects().length ? el : q('.me .head');           // what cannot be seen (the bar's button, folded away) is said at the head
      };
      let run = null;                                        // the tour that is playing, if any
      const place = () => { hand.style.translate = `${run.x.toFixed(1)}px ${run.y.toFixed(1)}px`; };
      const leave = () => {                                  // the pointer leaves what it was on: its card goes, its folder closes
        const was = run.on; run.on = null;
        if (!was) return;
        was.classList.remove('is-toured');
        if (was.dataset.peekTitle) send(was, 'pointerleave', run.x, run.y);
        if (was.dataset.folder) shutFolders();
      };
      const end = () => {
        if (!run) return;
        cancelAnimationFrame(run.raf); leave(); run = null;
        page.classList.remove('is-touring'); strip.classList.remove('is-on', 'is-paused'); hand.classList.remove('is-on');
        pause.setAttribute('aria-label', 'Pause');
        bars.forEach(bar => { bar.style.scale = ''; });
        setTimeout(() => { if (!run) strip.hidden = true; }, 300);
        if (strip.contains(document.activeElement)) tourGo.focus({ preventScroll: true });
      };
      /* both wait for the pointer and answer false when the tour ended meanwhile */
      const glide = (x, y, ms) => new Promise(done => {
        const me = run, x0 = me.x, y0 = me.y, t0 = performance.now();
        const step = now => {
          if (run !== me) { done(false); return; }
          const p = calm ? 1 : Math.min(1, (now - t0) / ms), at = inOut(p);
          me.x = x0 + (x - x0) * at; me.y = y0 + (y - y0) * at - Math.sin(Math.PI * p) * 26;      // a slight arc, as a hand makes
          place(); send(root, 'pointermove', me.x, me.y);
          if (p < 1) me.raf = requestAnimationFrame(step); else done(true);
        };
        me.raf = requestAnimationFrame(step);
      });
      const hold = (ms, bar) => new Promise(done => {         // Pause freezes the count, Next ends it early
        const me = run;
        let spent = 0, before = performance.now();
        const step = now => {
          if (run !== me) { done(false); return; }
          if (!me.paused) spent += now - before;
          before = now;
          bar.style.scale = `${Math.min(1, spent / ms).toFixed(3)} 1`;
          send(root, 'pointermove', me.x, me.y);             // the head keeps looking this way
          if (spent < ms && !me.skips) { me.raf = requestAnimationFrame(step); return; }
          if (me.skips) me.skips--;
          bar.style.scale = '1 1'; done(true);
        };
        me.raf = requestAnimationFrame(step);
      });
      const start = async () => {
        if (run) return;
        const head = q('.me .head').getBoundingClientRect();
        const me = run = { x: head.left + head.width / 2, y: head.bottom + 24, on: null, paused: false, skips: 0, raf: 0 };
        shutFolders(); unpick();
        strip.hidden = false; page.classList.add('is-touring'); place();
        requestAnimationFrame(() => { if (run === me) { strip.classList.add('is-on'); hand.classList.add('is-on'); } });
        pause.focus({ preventScroll: true });
        for (let n = 0; n < stops.length; n++) {
          const target = thing(stops[n].at), beside = target.matches('.head'), tile = (one('.item__tile', target) || target).getBoundingClientRect();
          leave();
          said.textContent = stops[n].say;
          if (!await glide(beside ? tile.right + 8 : tile.left + tile.width * .62, beside ? tile.bottom - 46 : tile.top + tile.height * .6, beside ? 700 : 950)) return;     // beside the head, not on its face
          me.on = target; target.classList.add('is-toured');
          hand.classList.add('is-down'); setTimeout(() => hand.classList.remove('is-down'), 180);
          if (target.dataset.peekTitle) send(target, 'pointerenter', me.x, me.y);                                                     // the site shows its own preview card
          else if (target.dataset.folder) target.dispatchEvent(new MouseEvent('dblclick', { bubbles: true, cancelable: true }));      // and opens its own folder window
          else if (!beside) send(root, 'pointerdown', me.x, me.y);                                                                    // elsewhere, one ring in the dust
          if (!await hold(mid(3400 + stops[n].say.length * 40, 5000, 10000), bars[n])) return;                                        // long enough to read the line
        }
        end();
      };
      on(tourGo, 'click', start);
      on(strip, 'click', e => {
        const what = e.target.closest('[data-tour-do]');
        if (!what || !run) return;
        if (what.dataset.tourDo === 'next') run.skips++;
        else if (what.dataset.tourDo === 'end') end();
        else { run.paused = !run.paused; strip.classList.toggle('is-paused', run.paused); what.setAttribute('aria-label', run.paused ? 'Play' : 'Pause'); }
      });
      on(window, 'keydown', e => {
        if (!run || e.metaKey || e.ctrlKey || e.altKey) return;
        if (e.key === 'Escape') end(); else if (e.key === 'ArrowRight') run.skips++; else return;
        e.preventDefault();
      }, { capture: true });
      on(window, 'resize', end);
      atEnd(end);
    }

    /* ---------- about: the head stays in the middle; the text, the lines and the tool box make room as they pass it ---------- */
    const story = q('.story');
    if (story) {
      const head = q('.story__head'), lead = q('.story__lead'), more = q('.story__more'), roles = q('.roles'), tools = q('.tools'), toolBox = q('.tools__box'), rest = q('.rest');
      const topOf = el => el.getBoundingClientRect().top - page.getBoundingClientRect().top + page.scrollTop;
      let lift = 0, firstStop = 400;
      const settle = () => {                                             // the head rises from its spot above the text to the middle
        const p = mid(page.scrollTop / Math.max(320, firstStop), 0, 1);
        head.style.translate = `0 ${(lift * (1 - p * p * (3 - 2 * p))).toFixed(1)}px`;
      };
      const layout = () => {
        const view = page.clientHeight, under = bar.offsetHeight, size = head.offsetHeight, small = phone();
        const air = small ? 60 : 80, space = small ? 110 : 160;
        const gap = parseFloat(getComputedStyle(story).getPropertyValue('--sp')) || 42;
        const first = Math.max(under + 16, (view - size - gap - lead.offsetHeight) / 2);      // head above the text, both centred
        const pinned = Math.max(under + 16, (view - size) / 2);                                // head alone, centred
        story.style.setProperty('--head-top', `${first - under}px`);
        story.style.setProperty('--head-pin', `${pinned}px`);
        story.style.setProperty('--view', `${view - under}px`);
        lift = Math.min(0, first - pinned);
        const leadEnd = topOf(lead) + lead.offsetHeight;
        story.style.setProperty('--roles-gap', `${Math.max(0, topOf(more) + more.offsetHeight - leadEnd) + space}px`);
        roles.style.paddingBottom = `${space}px`;
        tools.style.paddingBottom = `${size + air}px`;                   // the head comes to rest in this gap, between the tools and the folder
        rest.style.paddingTop = `${air}px`;
        rest.style.paddingBottom = `${Math.max(60, view - pinned - size - air - one('.item', rest).offsetHeight - q('.foot').offsetHeight + 8)}px`;
        firstStop = Math.max(0, (leadEnd + topOf(q('.label'))) / 2 - pinned - size / 2);
        rows = centred.flatMap(({ units, within, small }) => {            // the lines as the browser broke them, each measured from the box its words are placed in
          const found = {};
          units.forEach(u => {
            const top = u.el.offsetTop;
            (found[top] = found[top] || { box: u.el.offsetParent, top, height: u.el.offsetHeight, units: [], within, small }).units.push(Object.assign(u, { left: u.el.offsetLeft, width: u.el.offsetWidth }));
          });
          return Object.values(found);
        });
        settle(); nudge();
      };

      // centred text (the opening lines, the two headings, the Scroll button): word by word, so that a line can open at the head
      let rows = [];
      const centred = [lead, ...qa('.label')].map(box => {
        const units = [];
        [...box.childNodes].forEach(node => {
          if (node.nodeType !== 3) return;
          const bits = document.createDocumentFragment();
          node.textContent.split(/(\s+)/).forEach(text => {
            if (!text.trim()) { bits.append(text); return; }
            const el = Object.assign(document.createElement('span'), { className: 'word', textContent: text });
            bits.append(el); units.push({ el, x: 0, a: 1 });
          });
          node.replaceWith(bits);
        });
        return { units };
      });
      centred.push({ units: [{ el: more, x: 0, a: 1 }] });
      // a phone has no room for the tool box to open, so there its chips do the same, inside the box
      centred.push({ units: qa('.tools__box li').map(el => ({ el, x: 0, a: 1 })), within: toolBox, small: true });

      const lines = qa('.role span').map(el => ({ el, side: el.closest('.roles__col--l') ? -1 : 1, x: 0 }));
      let raf = 0, split = 0, slide = 0;
      const makeRoom = () => {
        raf = 0; if (signal.aborted) return;
        const h = head.getBoundingClientRect(), cy = h.top + h.height / 2, rx = h.width / 2 + (h.width > 150 ? 26 : 8), ry = h.height / 2 + 34;
        let busy = false;
        const ease = (from, to, fine = .3) => { if (Math.abs(to - from) <= fine) return to; busy = true; return from + (to - from) * .22; };
        // each line of centred text opens at the head and its two halves step aside. With no room beside it (a phone), the words left under the head fade
        const cx = h.left + h.width / 2, boxes = new Map(), narrow = phone();
        const rectOf = el => boxes.get(el) || boxes.set(el, el.getBoundingClientRect()).get(el);
        rows.forEach(row => {
          const b = rectOf(row.box), sky = rectOf(row.within || page), idle = row.small && !narrow;     // sky: how far a half may go; idle: on a wide screen the tool box opens by itself
          const dy = b.top + row.top + row.height / 2 - cy, chord = !idle && Math.abs(dy) < ry ? rx * Math.sqrt(1 - (dy / ry) ** 2) : 0;
          [-1, 1].forEach(side => {
            const half = row.units.filter(u => (b.left + u.left + u.width / 2 < cx) === (side < 0));
            if (!half.length) return;
            const lefts = half.map(u => b.left + u.left), rights = half.map(u => b.left + u.left + u.width), wall = cx + side * chord;     // wall: where this half has to stop
            const need = chord ? Math.max(0, side < 0 ? Math.max(...rights) - wall : wall - Math.min(...lefts)) : 0;
            const step = Math.min(need, Math.max(0, side < 0 ? Math.min(...lefts) - sky.left - 10 : sky.right - 10 - Math.max(...rights)));
            half.forEach((u, n) => {
              const reach = chord ? (side < 0 ? rights[n] - step - wall : wall - lefts[n] - step) : 0;     // how far the word still reaches under the head
              u.x = ease(u.x, side * step); u.a = ease(u.a, 1 - mid(reach / 28, 0, 1), .02);
              u.el.style.translate = `${u.x.toFixed(1)}px 0`; u.el.style.opacity = u.a.toFixed(2);
            });
          });
        });
        lines.forEach(l => {
          const b = l.el.getBoundingClientRect(), dy = b.top + b.height / 2 - cy;
          l.x = ease(l.x, Math.abs(dy) < ry ? l.side * rx * Math.sqrt(1 - (dy / ry) ** 2) : 0);
          l.el.style.setProperty('--push', `${l.x.toFixed(1)}px`);
        });
        const t = toolBox.getBoundingClientRect(), dy = t.top + t.height / 2 - cy, reach = t.height / 2 + h.height / 2;
        split = ease(split, !phone() && Math.abs(dy) < reach ? (h.width + 20) * Math.sqrt(1 - (dy / reach) ** 2) : 0);
        toolBox.style.setProperty('--split', `${split.toFixed(1)}px`);
        // the two halves are not the same width, so slide the box until its opening sits under the head
        const [a, b] = [...toolBox.children].map(half => half.getBoundingClientRect()), opening = (a.right + b.left) / 2 - slide;
        slide = split > .5 ? (h.left + h.width / 2 - opening) * Math.min(1, split / (h.width + 20)) : 0;
        toolBox.style.translate = `${slide.toFixed(1)}px 0`;
        if (busy) raf = requestAnimationFrame(makeRoom);
      };
      const nudge = () => { if (!raf) raf = requestAnimationFrame(makeRoom); };

      on(page, 'scroll', () => { settle(); nudge(); }, { passive: true });
      on(window, 'resize', layout); layout();
      if (document.fonts) document.fonts.ready.then(() => { if (!signal.aborted) layout(); });
      on(more, 'click', () => scroll.to(firstStop, 900));
      const seen = new IntersectionObserver(found => found.forEach(f => { if (f.isIntersecting) { f.target.classList.add('is-in'); seen.unobserve(f.target); } }), { root: page, threshold: .4 });
      qa('.role').forEach(r => seen.observe(r));
      atEnd(() => { seen.disconnect(); cancelAnimationFrame(raf); });
    }

    /* ---------- a project: the window pins under the bar and the page scroll moves what is inside it ---------- */
    const inside = q('.win__body');
    if (inside) {
      const track = q('.win-track'), win = q('.win'), tabs = qa('.win__tab[data-go]'), url = q('.win__url'), address = one('span', url);
      const parts = tabs.map(t => one('#' + t.dataset.go, page));
      let from = 0, travel = 0;
      const pick = n => {
        tabs.forEach((t, i) => { t.classList.toggle('is-on', i === n); if (i === n) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current'); });
        address.textContent = n ? `${url.dataset.base}#${parts[n].dataset.key}` : url.dataset.base;
      };
      const follow = () => {
        if (win.classList.contains('is-live')) return;                 // the project itself is in the window: there is no sheet to move
        inside.scrollTop = mid(page.scrollTop - from, 0, travel);
        const line = inside.scrollTop + inside.clientHeight * .35;
        let n = 0; parts.forEach((part, i) => { if (part.offsetTop <= line) n = i; });
        if (travel > 0 && inside.scrollTop >= travel - 4) n = parts.length - 1;
        if (!tabs[n].classList.contains('is-on')) pick(n);
      };
      const measure = () => {
        const pin = page.classList.contains('is-wide') ? 12 : menu.offsetTop + menu.offsetHeight + (parseFloat(getComputedStyle(page).getPropertyValue('--win-gap')) || 30);     // at full size the bar is away
        page.style.setProperty('--pin', `${pin}px`);
        travel = Math.max(0, inside.scrollHeight - inside.clientHeight);
        track.style.height = `${win.offsetHeight + travel}px`;           // tall enough to scroll the whole sheet past
        from = track.offsetTop - pin;
        follow();
      };
      on(page, 'scroll', follow, { passive: true });
      tabs.forEach((t, n) => on(t, 'click', e => { e.preventDefault(); pick(n); scroll.to(from + (n ? Math.min(travel, parts[n].offsetTop - 40) : 0), 900); }));
      const watch = new ResizeObserver(measure); watch.observe(q('.sheet')); watch.observe(page); atEnd(() => watch.disconnect());
      if (document.fonts) document.fonts.ready.then(() => { if (!signal.aborted) measure(); });
      measure();

      // its three lights: red closes the project, yellow rolls the window up to its bars, green gives it the whole frame (Escape leaves)
      const { shut, roll, grow } = lightsOf(win, 'Close this project', 'Bring this window to full size');
      grow.setAttribute('aria-pressed', 'false');
      const set = (rolled, wide) => {
        win.classList.toggle('is-rolled', rolled); page.classList.toggle('is-wide', wide);
        roll.setAttribute('aria-pressed', String(rolled)); grow.setAttribute('aria-pressed', String(wide));
        measure();
      };
      on(shut, 'click', () => go((q('.case-head__row a.chip--quiet') || { href: '/work/' }).href));
      on(roll, 'click', () => set(!win.classList.contains('is-rolled'), false));
      on(grow, 'click', () => { const wide = !page.classList.contains('is-wide'); set(false, wide); if (wide) scroll.to(Math.max(from, page.scrollTop), 700); });
      on(document, 'keydown', e => { if (e.key === 'Escape' && page.classList.contains('is-wide')) { set(false, false); grow.focus({ preventScroll: true }); } });
      tabs.forEach(t => on(t, 'click', () => { if (win.classList.contains('is-rolled')) set(false, page.classList.contains('is-wide')); }, { capture: true }));     // a tab opens a rolled window first

      /* a fourth tab, Live: the project itself runs in this window, at the size of a desk or of a phone.
         Without this script the tab is a plain link to the project. Nothing is loaded before it is pressed,
         and the project is unloaded on the way out, so a film never goes on playing unseen */
      const liveTab = q('.win__tab--live');
      if (liveTab) {
        const stage = q('.win__live'), screen = one('.win__screen', stage), tools = q('.win__tools'), sizes = all('[data-size]', tools);
        const there = liveTab.href, plain = there.replace(/^https?:\/\//, '').replace(/\/$/, '');
        let grew = false;
        const live = yes => {
          if (yes === win.classList.contains('is-live')) return;
          win.classList.toggle('is-live', yes); stage.hidden = tools.hidden = !yes;
          liveTab.classList.toggle('is-on', yes);
          if (yes) {
            tabs.forEach(t => { t.classList.remove('is-on'); t.removeAttribute('aria-current'); });
            liveTab.setAttribute('aria-current', 'true');
            address.textContent = plain;
            screen.replaceChildren(Object.assign(document.createElement('iframe'), { src: there, title: `${q('.case-head h1').textContent}, running`, allow: 'autoplay; fullscreen' }));
            grew = !page.classList.contains('is-wide');
            set(false, true);                                            // the whole frame, as the green light gives
            scroll.to(Math.max(from, page.scrollTop), 700);
          } else {
            liveTab.removeAttribute('aria-current');
            screen.replaceChildren();
            if (grew) set(false, false); else measure();                 // back to the size it had; measuring picks the tab and the address again
            grew = false;
          }
        };
        qa('[data-live]').forEach(door => on(door, 'click', e => {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;   // a new tab was asked for: the link does that
          e.preventDefault(); live(true);
        }));
        tabs.forEach(t => on(t, 'click', () => live(false), { capture: true }));
        on(roll, 'click', () => live(false), { capture: true });
        on(grow, 'click', () => { grew = false; }, { capture: true });    // the visitor chose a size: it stays
        on(tools, 'click', e => {
          const size = e.target.closest('[data-size]');
          if (!size) return;
          sizes.forEach(button => button.setAttribute('aria-pressed', String(button === size)));
          stage.classList.toggle('is-phone', size.dataset.size === 'phone');
        });
        on(document, 'keydown', e => {
          if (e.key !== 'Escape' || !win.classList.contains('is-live')) return;
          e.stopImmediatePropagation(); live(false); liveTab.focus({ preventScroll: true });
        }, { capture: true });
      }
    }

    /* ---------- contact: the message is written here and handed to the visitor's own mail app ---------- */
    const chat = q('.chat');
    if (chat) {
      const log = one('.chat__log', chat), form = one('.chat__form', chat), field = one('textarea', form), stamp = one('[data-now]', chat);
      if (stamp) stamp.textContent = new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
      const down = smooth => log.scrollTo({ top: log.scrollHeight, behavior: smooth && !calm ? 'smooth' : 'auto' });
      const grow = () => { field.style.height = 'auto'; field.style.height = `${Math.min(field.scrollHeight, 96)}px`; form.classList.toggle('has-text', field.value.trim() !== ''); };
      const bubble = (text, mine) => {
        let group = log.lastElementChild;
        if (!group.classList.contains('chat__group') || group.classList.contains('chat__group--me') !== mine) {
          group = Object.assign(document.createElement('div'), { className: 'chat__group' + (mine ? ' chat__group--me' : '') }); log.append(group);
        }
        const msg = Object.assign(document.createElement('p'), { className: 'msg is-new', textContent: text });
        group.append(msg); return msg;
      };
      const answer = (text, wait) => new Promise(next => setTimeout(() => {
        const dots = Object.assign(document.createElement('div'), { className: 'chat__group', innerHTML: `<div class="msg msg--dots is-new" aria-label="${chat.dataset.name} is typing"><i></i><i></i><i></i></div>` });
        log.append(dots); down(true);
        setTimeout(() => { dots.remove(); bubble(text, false); down(true); next(); }, 1200);
      }, wait));
      let busy = false;
      on(field, 'input', grow);
      on(field, 'keydown', e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); form.requestSubmit(); } });
      on(form, 'submit', async e => {
        e.preventDefault();
        const text = field.value.trim();
        if (!text || busy) return;
        busy = true;
        const typed = one('.chat__field', form).getBoundingClientRect();
        field.value = ''; grow();
        all('.chat__note', log).forEach(n => n.remove());
        const msg = bubble(text, true); down(false);
        if (!calm) {                                                     // the bubble flies up out of the box it was typed in
          const b = msg.getBoundingClientRect();
          msg.animate([{ transform: `translate(${typed.left + 12 - b.left}px, ${typed.bottom - b.bottom}px) scale(.92)`, opacity: .4 }, { transform: 'none', opacity: 1 }], { duration: 520, easing: 'cubic-bezier(.2, 1.25, .35, 1)' });
        }
        await answer('Got it. Opening your mail app with this message, addressed to me.', 600);
        const note = Object.assign(document.createElement('p'), { className: 'chat__note', textContent: 'Press send in your mail app' });
        msg.parentElement.after(note); down(true);
        setTimeout(() => { location.href = `mailto:${chat.dataset.mail}?subject=${encodeURIComponent('Hello from your website')}&body=${encodeURIComponent(text)}`; busy = false; }, 700);
      });
      down(false);
    }

    return off;
  }

  /* ==========================================================================
     Moving between pages in place. Main pages push sideways, a project pushes up.
     ========================================================================== */
  let introSeen = false;                       // the home intro plays once per visit
  const lastSet = {};                          // the icon layout shown last, so the next one differs
  const ORDER = { home: 1, about: 2, work: 3, case: 3.5, contact: 4 };
  const HEADS = { home: '.me .head', about: '.story__head', contact: '.chat__top .head' };
  const SLIDE = { up: ['translateY(-100%)', 'translateY(100%)'], left: ['translateX(-100%)', 'translateX(100%)'], right: ['translateX(100%)', 'translateX(-100%)'] };
  const EASE = 'cubic-bezier(.65, 0, .25, 1)';
  const kind = href => {
    const path = new URL(href, location.href).pathname;
    return path === '/' ? 'home' : path === '/about/' ? 'about' : path === '/work/' ? 'work' : path === '/contact/' ? 'contact' : /^\/work\/[a-z0-9-]+\/$/.test(path) ? 'case' : null;
  };

  let now = { page: one('.page', frame), off: null }, moving = false, shown = location.href.split('#')[0];
  now.off = wire(now.page);
  frame.classList.add('is-live');

  async function go(href, record = true) {
    const url = new URL(href, location.href), part = url.hash; url.hash = '';
    if (moving || url.href === shown) return;
    const to = kind(url.href), from = kind(shown);
    const way = !to ? null : to === 'case' ? 'up' : to === from ? null : ORDER[to] > (ORDER[from] || 0) ? 'left' : 'right';
    const plain = () => { if (record) location.href = url.href + part; else location.reload(); };
    if (!way || calm || location.protocol === 'file:') { plain(); return; }
    moving = true;
    let next, title;
    try {
      const got = await fetch(url.href, { credentials: 'same-origin' });
      if (!got.ok) throw new Error(got.status);
      const doc = new DOMParser().parseFromString(await got.text(), 'text/html');
      next = document.importNode(one('.page', doc), true); title = doc.title;
    } catch { plain(); return; }

    const old = now.page, oldHead = HEADS[from] && one(HEADS[from], old), start = oldHead && oldHead.getBoundingClientRect(), oldBar = one('.bar', old);
    frame.append(next);
    const spot = part.length > 1 && next.querySelector('#' + CSS.escape(part.slice(1)));     // a link to one part of the page, such as a series on the Work page
    if (spot) next.scrollTop = spot.getBoundingClientRect().top - next.getBoundingClientRect().top - 90;
    if (record) history.pushState({}, '', url.href + part);
    shown = url.href; document.title = title;
    now.off.abort();
    const off = wire(next);

    // the bar holds still while the pages move: a copy of the new one sits on top for the ride
    const bar = one('.bar', next), still = bar.cloneNode(true);
    still.classList.remove('is-glass');
    Object.assign(still.style, { position: 'absolute', inset: '0 0 auto 0', zIndex: 80 });
    frame.append(still);
    oldBar.style.visibility = bar.style.visibility = 'hidden';

    // the head travels from its place on the old page to its place on the new one
    const head = HEADS[to] && one(HEADS[to], next);
    let ghost = null;
    if (oldHead && head) {
      const end = head.getBoundingClientRect(), box = r => ({ left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
      ghost = oldHead.cloneNode(true); ghost.className = 'head head-ghost';
      all('.head__fx, .head__bit', ghost).forEach(el => el.remove());
      document.body.append(ghost);
      oldHead.style.opacity = head.style.opacity = 0;       // not visibility: the eyes of every head are clipped by the first head's shapes
      ghost.animate([box(start), box(end)], { duration: 650, easing: EASE, fill: 'forwards' });
    }

    const ms = way === 'up' ? 600 : 520;
    old.animate([{ transform: 'none' }, { transform: SLIDE[way][0] }], { duration: ms, easing: EASE, fill: 'forwards' });
    await next.animate([{ transform: SLIDE[way][1] }, { transform: 'none' }], { duration: ms, easing: EASE }).finished;
    if (ghost) await new Promise(done => setTimeout(done, 140));

    old.remove(); still.remove(); bar.style.visibility = '';
    if (head) head.style.opacity = '';
    if (ghost) ghost.remove();
    now = { page: next, off }; moving = false;
    one('main', next).focus({ preventScroll: true });
  }

  document.addEventListener('click', e => {
    const notes = e.target.closest('[data-notes]');
    if (notes) { one('#notes').showModal(); return; }
    const link = e.target.closest('a[href]');
    if (!link || link.classList.contains('item') || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
    if (link.target === '_blank' || link.hasAttribute('download')) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || !kind(url.href) || (url.hash && url.pathname === location.pathname)) return;
    e.preventDefault();
    go(url.href);
  });
  addEventListener('popstate', () => { if (location.href.split('#')[0] !== shown) go(location.href, false); });
})();
