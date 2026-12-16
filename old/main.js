(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const money = (n) => '$' + n;
  const root = document.documentElement;
  const body = document.body;
  const reduceMq = matchMedia('(prefers-reduced-motion: reduce)');
  const fx = $('[data-fx]');
  const canAnimate = () => !reduceMq.matches && !!fx && typeof fx.animate === 'function';
  const rand = (a, b) => a + Math.random() * (b - a);

  /* ---------- the one bubble that flies to the basket, and the badge bump ---------- */
  function fly(from, to) {
    return new Promise((resolve) => {
      if (!canAnimate() || !from || !to) { resolve(); return; }
      const a = from.getBoundingClientRect(), b = to.getBoundingClientRect();
      const sx = a.left + a.width / 2, sy = a.top + a.height / 2, ex = b.left + b.width / 2, ey = b.top + b.height / 2;
      const s = 20, el = document.createElement('span');
      el.className = 'bubble';
      el.style.setProperty('--s', s + 'px');
      fx.append(el);
      const mx = (sx + ex) / 2, my = Math.min(sy, ey) - 120;
      const at = (x, y, k) => `translate(${x - s / 2}px, ${y - s / 2}px) scale(${k})`;
      const anim = el.animate([
        { transform: at(sx, sy, 0.6), opacity: 0 },
        { transform: at(sx, sy, 1), opacity: 1, offset: 0.12 },
        { transform: at(mx, my, 1.1), opacity: 1, offset: 0.55 },
        { transform: at(ex, ey, 0.7), opacity: 0.9 },
      ], { duration: 780, easing: 'cubic-bezier(0.45, 0, 0.3, 1)', fill: 'both' });
      anim.onfinish = () => { el.remove(); resolve(); };
    });
  }
  function bump(el) {
    if (!canAnimate() || !el || !el.animate) return;
    el.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.45)' }, { transform: 'scale(1)' }], { duration: 440, easing: 'cubic-bezier(0.34, 1.56, 0.64, 1)' });
  }

  /* ---------- the tab icon takes the color of the jar ---------- */
  const iconLink = $('#favicon');
  const glyph = new Image();
  glyph.src = 'data:image/png;base64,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';
  function paintFavicon(color) {
    if (!iconLink || !glyph.complete || !glyph.naturalWidth) return;
    try {
      const c = document.createElement('canvas');
      c.width = c.height = 64;
      const g = c.getContext('2d');
      g.fillStyle = color;
      g.beginPath();
      g.roundRect(0, 0, 64, 64, 15);
      g.fill();
      const h = 44, w = (glyph.naturalWidth / glyph.naturalHeight) * h;
      g.drawImage(glyph, (64 - w) / 2, (64 - h) / 2, w, h);
      iconLink.type = 'image/png';
      iconLink.href = c.toDataURL('image/png');
    } catch (e) { /* keep the static icon */ }
  }

  /* ---------- the color picker: one choice turns the page, the photo and the caption ---------- */
  const radios = $$('input[name="jar"]');
  const photos = $$('.hero__img');
  const capName = $('[data-cap-name]');
  const capAge = $('[data-cap-age]');
  const heroBtn = $('[data-hero-add]');
  const heroPriceEl = () => $('[data-hero-price]');

  function applyPick(radio) {
    const d = radio.dataset;
    body.dataset.flavor = radio.value;
    photos.forEach((img) => img.classList.toggle('is-active', img.dataset.for === radio.value));
    if (capName) capName.textContent = d.name;
    if (capAge) capAge.textContent = d.days + ' days in the ' + d.unit;
    if (heroBtn) {
      heroBtn.dataset.add = radio.value;
      heroBtn.dataset.name = d.name;
      heroBtn.dataset.price = d.price;
    }
    const hp = heroPriceEl();
    if (hp) hp.textContent = money(d.price);
    const label = radio.labels && radio.labels[0];
    if (label) paintFavicon(getComputedStyle(label).backgroundColor);
  }
  let activeTransition = null;
  function choose(radio, e, from) {
    const label = radio.labels && radio.labels[0];
    const r = (label || radio).getBoundingClientRect();
    const x = from ? from.x : r.left + r.width / 2, y = from ? from.y : r.top + r.height / 2;
    if (e && typeof document.startViewTransition === 'function' && !reduceMq.matches) {
      try {
        if (activeTransition) { try { activeTransition.skipTransition(); } catch (skip) { /* already done */ } }
        root.style.setProperty('--vx', x + 'px');
        root.style.setProperty('--vy', y + 'px');
        root.style.setProperty('--vr', Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) + 'px');
        root.classList.add('vt');
        const t = document.startViewTransition(() => applyPick(radio));
        activeTransition = t;
        t.finished.then(() => {}, () => {}).then(() => { if (activeTransition === t) { activeTransition = null; root.classList.remove('vt'); } });
        return;
      } catch (err) { root.classList.remove('vt'); }
    }
    applyPick(radio);
  }
  radios.forEach((r) => r.addEventListener('change', (e) => choose(r, e)));
  /* While a ripple runs the browser sends real clicks to the page root, so hand them to the chip under the pointer. */
  document.addEventListener('click', (e) => {
    if (!activeTransition || e.target !== root) return;
    const hit = radios.find((r) => {
      const l = r.labels && r.labels[0];
      if (!l) return false;
      const b = l.getBoundingClientRect();
      return e.clientX >= b.left && e.clientX <= b.right && e.clientY >= b.top && e.clientY <= b.bottom;
    });
    if (hit && !hit.checked) { hit.checked = true; hit.dispatchEvent(new Event('change', { bubbles: true })); return; }
    if (hit) return;
    const tileBtn = $$('[data-pick]').find((b) => {
      const q = b.getBoundingClientRect();
      return e.clientX >= q.left && e.clientX <= q.right && e.clientY >= q.top && e.clientY <= q.bottom;
    });
    const viaTile = tileBtn && radios.find((r) => r.value === tileBtn.dataset.pick);
    if (viaTile && !viaTile.checked) { viaTile.checked = true; choose(viaTile, true, { x: e.clientX, y: e.clientY }); }
  }, true);
  /* A shop photograph turns the whole page to that jar's color, from the spot you pressed. The buttons ship disabled, so they are inert without scripting. */
  $$('[data-pick]').forEach((b) => { b.disabled = false; });
  document.addEventListener('click', (e) => {
    const p = e.target.closest('[data-pick]');
    const radio = p && radios.find((r) => r.value === p.dataset.pick);
    if (!radio) return;
    const b = p.getBoundingClientRect();
    const from = !e.clientX && !e.clientY ? { x: b.left + b.width / 2, y: b.top + b.height / 2 } : { x: e.clientX, y: e.clientY };
    if (radio.checked) return;
    radio.checked = true;
    choose(radio, true, from);
  });
  const chosen = radios.find((r) => r.checked);
  if (chosen) applyPick(chosen);

  /* ---------- the hero is alive: the photograph leans toward the pointer and shakes when pressed; a slow patch of window light rests when the hero is away ---------- */
  const stage = $('.hero__stage');
  const photo = $('.hero__photo');
  function syncLight(seen) {
    if (stage) stage.classList.toggle('is-away', !seen || document.hidden);
  }
  let heroSeen = true;
  if (stage && 'IntersectionObserver' in window) {
    new IntersectionObserver((entries) => { heroSeen = entries[entries.length - 1].isIntersecting; syncLight(heroSeen); }).observe(stage);
  }
  document.addEventListener('visibilitychange', () => syncLight(heroSeen));

  if (photo) {
    photo.addEventListener('click', () => {
      if (!canAnimate()) return;
      photo.animate([
        { translate: '0 0', scale: 1 }, { translate: '-9px 0', scale: 1.012 }, { translate: '8px 0' },
        { translate: '-6px 0' }, { translate: '4px 0', scale: 1.006 }, { translate: '0 0', scale: 1 },
      ], { duration: 560, easing: 'ease-out' });
    });
  }
  if (stage && photo && matchMedia('(hover: hover) and (pointer: fine)').matches) {
    let tx = 0, ty = 0, cx = 0, cy = 0, raf = 0;
    const frame = () => {
      raf = 0;
      cx += (tx - cx) * 0.14;
      cy += (ty - cy) * 0.14;
      const mag = Math.hypot(cx, cy);
      photo.style.rotate = mag < 0.004 ? 'none' : `${-cy} ${cx} 0 ${mag * 5}deg`;
      if (Math.abs(tx - cx) > 0.002 || Math.abs(ty - cy) > 0.002) raf = requestAnimationFrame(frame);
    };
    const aim = (x, y) => { tx = x; ty = y; if (!raf) raf = requestAnimationFrame(frame); };
    stage.addEventListener('pointermove', (e) => {
      if (reduceMq.matches || e.pointerType === 'touch') return;
      const r = stage.getBoundingClientRect();
      const mx = r.left + photo.offsetWidth / 2, my = r.top + photo.offsetHeight / 2;
      aim(Math.max(-1, Math.min(1, (e.clientX - mx) / (photo.offsetWidth / 2))), Math.max(-1, Math.min(1, (e.clientY - my) / (photo.offsetHeight / 2))));
    });
    stage.addEventListener('pointerleave', () => aim(0, 0));
  }

  /* ---------- the quiz: three questions, one ferment, then the page turns that color ---------- */
  const quiz = $('#quiz');
  const quizOpen = $('[data-open-quiz]');
  if (quiz && quizOpen && typeof quiz.showModal === 'function') {
    const steps = $$('[data-step]', quiz);
    const progress = $('[data-quiz-progress]', quiz);
    const backBtn = $('[data-quiz-back]', quiz);
    const jar = $('[data-quiz-img]', quiz);
    const nameEl = $('[data-quiz-name]', quiz);
    const lineEl = $('[data-quiz-line]', quiz);
    const picks = [];
    let at = 0, winner = null, busy = false;

    const parse = (s) => Object.fromEntries(s.split(',').map((p) => { const [f, n] = p.split(':'); return [f, Number(n)]; }));
    const pts = (f, q) => (picks[q] ? parse(picks[q])[f] || 0 : 0);
    const firstOpt = (i) => $('.quiz__opt', steps[i]);

    function show(i) {
      at = i;
      busy = false;
      quiz.dataset.state = 'ask';
      steps.forEach((s, k) => { s.hidden = k !== i; });
      $$('.quiz__opt', quiz).forEach((o) => o.classList.remove('is-chosen'));
      progress.textContent = 'Question ' + (i + 1) + ' of ' + steps.length;
      backBtn.hidden = i === 0;
    }
    function decide() {
      const flavors = radios.map((r) => r.value);
      const total = (f) => picks.reduce((n, p, q) => n + pts(f, q), 0);
      flavors.sort((a, b) => {
        const d = total(b) - total(a);
        if (d) return d;
        for (let q = picks.length - 1; q >= 0; q--) { const e = pts(b, q) - pts(a, q); if (e) return e; }
        return 0;
      });
      return radios.find((r) => r.value === flavors[0]);
    }
    function showResult() {
      winner = decide();
      const v = winner.value;
      quiz.style.setProperty('--tile', 'var(--color-' + v + ')');
      quiz.dataset.state = 'result';
      jar.srcset = '../images/hero-' + v + '-448.webp 448w, ../images/hero-' + v + '-800.webp 800w';
      jar.src = '../images/hero-' + v + '-448.webp';
      nameEl.textContent = 'You are ' + winner.dataset.name.toLowerCase() + '.';
      lineEl.textContent = winner.dataset.line || '';
      nameEl.focus();
    }
    function revealTile(slug) {
      const btn = $('.tile [data-add="' + slug + '"]');
      const tile = btn && btn.closest('.tile');
      if (!tile) return;
      tile.scrollIntoView({ behavior: reduceMq.matches ? 'auto' : 'smooth', block: 'center' });
      const ph = $('.tile__photo', tile);
      if (!canAnimate() || !ph) return;
      window.setTimeout(() => {
        ph.animate([{ scale: 1 }, { scale: 1.06 }, { scale: 0.99 }, { scale: 1 }], { duration: 760, easing: 'cubic-bezier(0.34, 1.56, 0.64, 1)' });
      }, 900);
    }

    quizOpen.addEventListener('click', () => {
      picks.length = 0;
      show(0);
      quiz.showModal();
      firstOpt(0).focus();
    });
    quiz.addEventListener('click', (e) => {
      if (e.target === quiz) { quiz.close(); return; }
      if (e.target.closest('[data-quiz-close]')) { quiz.close(); return; }
      const opt = e.target.closest('.quiz__opt');
      if (opt) {
        if (busy) return;
        busy = true;
        picks[at] = opt.dataset.pts;
        opt.classList.add('is-chosen');
        window.setTimeout(() => {
          if (!quiz.open) return;
          if (at < steps.length - 1) { show(at + 1); firstOpt(at).focus(); } else showResult();
        }, reduceMq.matches ? 0 : 240);
        return;
      }
      if (e.target.closest('[data-quiz-back]') && at > 0) { show(at - 1); firstOpt(at).focus(); return; }
      if (e.target.closest('[data-quiz-again]')) { picks.length = 0; show(0); firstOpt(0).focus(); return; }
      const showBtn = e.target.closest('[data-quiz-show]');
      if (showBtn && winner) {
        const b = showBtn.getBoundingClientRect();
        const from = { x: b.left + b.width / 2, y: b.top + b.height / 2 };
        const radio = winner;
        quiz.close();
        radio.checked = true;
        window.requestAnimationFrame(() => { choose(radio, true, from); revealTile(radio.value); });
      }
    });
  }

  /* ---------- the basket: kept in memory, nothing is sent anywhere ---------- */
  const basket = new Map();
  const dialog = $('#basket');
  const list = $('[data-list]');
  const empty = $('[data-empty]');
  const total = $('[data-total]');
  const count = $('[data-count]');
  const openBtn = $('[data-open-basket]');
  const status = $('[data-status]');

  function render() {
    let items = 0;
    let sum = 0;
    list.replaceChildren();
    basket.forEach((item, id) => {
      items += item.qty;
      sum += item.qty * item.price;
      const li = document.createElement('li');
      li.className = 'basket__item';
      const name = document.createElement('span');
      name.className = 'basket__name';
      name.textContent = item.name;
      const qty = document.createElement('span');
      qty.className = 'basket__qty';
      const less = document.createElement('button');
      less.type = 'button'; less.className = 'qty'; less.textContent = '−'; less.dataset.change = id; less.dataset.by = '-1';
      less.setAttribute('aria-label', 'Remove one ' + item.name);
      const n = document.createElement('span');
      n.className = 'num'; n.textContent = String(item.qty);
      const more = document.createElement('button');
      more.type = 'button'; more.className = 'qty'; more.textContent = '+'; more.dataset.change = id; more.dataset.by = '1';
      more.setAttribute('aria-label', 'Add one more ' + item.name);
      qty.append(less, n, more);
      const line = document.createElement('span');
      line.className = 'basket__sum num';
      line.textContent = money(item.qty * item.price);
      li.append(name, qty, line);
      list.append(li);
    });
    empty.hidden = items > 0;
    total.textContent = money(sum);
    count.textContent = String(items);
    openBtn.setAttribute('aria-label', 'Open basket, ' + items + (items === 1 ? ' item' : ' items'));
  }

  /* Every add button holds its label and an 'Added' twin in one grid cell, so the flash never changes its width or its text. */
  $$('[data-add]').forEach((btn) => {
    const text = document.createElement('span');
    text.className = 'btn__text';
    while (btn.firstChild) text.append(btn.firstChild);
    const done = document.createElement('span');
    done.className = 'btn__done';
    done.textContent = 'Added';
    done.setAttribute('aria-hidden', 'true');
    btn.append(text, done);
  });

  function add(id, name, price, button) {
    const item = basket.get(id) || { name, price, qty: 0 };
    item.qty += 1;
    basket.set(id, item);
    render();
    status.textContent = name + ' added. ' + count.textContent + (count.textContent === '1' ? ' item' : ' items') + ' in the basket.';
    if (button && !button.classList.contains('is-added')) {
      button.classList.add('is-added');
      window.setTimeout(() => button.classList.remove('is-added'), 1400);
    }
    if (button) {
      fly(button, openBtn).then(() => {
        bump(count);
      });
    }
  }

  document.addEventListener('click', (e) => {
    const addBtn = e.target.closest('[data-add]');
    if (addBtn) { add(addBtn.dataset.add, addBtn.dataset.name, Number(addBtn.dataset.price), addBtn); return; }
    const change = e.target.closest('[data-change]');
    if (change) {
      const item = basket.get(change.dataset.change);
      if (!item) return;
      item.qty += Number(change.dataset.by);
      if (item.qty <= 0) basket.delete(change.dataset.change);
      render();
    }
  });
  if (openBtn && dialog && typeof dialog.showModal === 'function') {
    openBtn.addEventListener('click', () => dialog.showModal());
    dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });
  }
  render();

  /* ---------- the menu behind the pill on small screens ---------- */
  const menuBtn = $('[data-menu]');
  const links = $('#nav-links');
  if (menuBtn && links) {
    const set = (open) => { menuBtn.setAttribute('aria-expanded', String(open)); links.classList.toggle('is-open', open); };
    menuBtn.addEventListener('click', () => set(menuBtn.getAttribute('aria-expanded') !== 'true'));
    links.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && links.classList.contains('is-open')) { set(false); menuBtn.focus(); } });
  }

  /* ---------- the mascot: jars hop, lids pop, bubbles fizz ---------- */
  const mascot = $('[data-mascot]');
  let hopping = false;
  function playMascot() {
    if (!mascot || reduceMq.matches || hopping) return;
    hopping = true;
    mascot.classList.add('is-playing');
    const done = () => { mascot.classList.remove('is-playing'); hopping = false; };
    const last = $('.mascot__bubbles', mascot);
    if (last) last.addEventListener('animationend', done, { once: true });
    window.setTimeout(done, 2400);
  }
  if (mascot) {
    mascot.addEventListener('click', playMascot);
    if (matchMedia('(hover: hover)').matches) mascot.addEventListener('pointerenter', playMascot);
  }

  /* ---------- the reveals: below the fold, once, from visible if anything fails ---------- */
  function runChart(chart) {
    $$('.chart__days', chart).forEach((el, i) => {
      const to = Number(el.dataset.to);
      if (!to) return;
      const t0 = performance.now() + i * 90 + 240, dur = 900;
      el.textContent = '0 days';
      (function tick(now) {
        const k = Math.min(1, Math.max(0, (now - t0) / dur));
        el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))) + ' days';
        if (k < 1) requestAnimationFrame(tick);
      })(performance.now());
    });
  }
  if (root.classList.contains('reveal-on') && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        const el = en.target;
        io.unobserve(el);
        el.classList.add('is-in');
        if (el.matches('[data-chart]')) runChart(el);
        if (el.matches('[data-mascot]')) playMascot();
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
    $$('[data-reveal], [data-chart], [data-box], [data-mascot]').forEach((el) => io.observe(el));
  }

  root.dataset.ready = '1';
})();
