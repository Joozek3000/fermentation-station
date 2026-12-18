(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const money = (n) => '£' + n;
  const root = document.documentElement;
  const body = document.body;
  const reduceMq = matchMedia('(prefers-reduced-motion: reduce)');
  const fx = $('[data-fx]');
  const canAnimate = () => !reduceMq.matches && !!fx && typeof fx.animate === 'function';
  const FLAVORS = {
    kimchi: { name: 'Kimchi', line: 'Bold, a little loud and good at parties.' },
    carrots: { name: 'Ginger carrots', line: 'Bright, crunchy and easy to like.' },
    kombucha: { name: 'Golden kombucha', line: 'Fizzy, calm and always up for a chat.' },
    kraut: { name: 'Sauerkraut', line: 'Patient, classic and better with time.' },
    pickles: { name: 'Dill pickles', line: 'Snappy, sharp and gone in a minute.' },
    kvas: { name: 'Beet kvas', line: 'Deep, dramatic and secretly sweet.' },
  };
  const flavorClasses = Object.keys(FLAVORS).map((f) => 'f-' + f);

  /* ---------- the stripe under the nav, the basket count and the phone's browser bar take the color you are looking at ---------- */
  const themeMeta = $('meta[name="theme-color"]');
  const stripe = () => {
    const s = getComputedStyle(body);
    return { c: s.getPropertyValue('--stripe').trim(), on: s.getPropertyValue('--stripe-on').trim() };
  };

  /* the tab icon: the jar glyph on a square of the current color, white on the dark colors */
  const iconLink = $('#favicon');
  const glyph = new Image();
  glyph.src = 'data:image/png;base64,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';
  function paintFavicon({ c, on }) {
    if (!iconLink || !c || !glyph.complete || !glyph.naturalWidth) return;
    try {
      const h = 44, w = (glyph.naturalWidth / glyph.naturalHeight) * h;
      const tint = document.createElement('canvas');
      tint.width = Math.ceil(w); tint.height = h;
      const t = tint.getContext('2d');
      t.drawImage(glyph, 0, 0, w, h);
      t.globalCompositeOperation = 'source-in';
      t.fillStyle = on || '#1A0B10';
      t.fillRect(0, 0, tint.width, h);
      const cv = document.createElement('canvas');
      cv.width = cv.height = 64;
      const g = cv.getContext('2d');
      g.fillStyle = c;
      g.beginPath();
      g.roundRect(0, 0, 64, 64, 10);
      g.fill();
      g.drawImage(tint, (64 - w) / 2, (64 - h) / 2);
      iconLink.href = cv.toDataURL('image/png');
    } catch (e) { /* keep the static icon */ }
  }
  glyph.addEventListener('load', () => paintFavicon(stripe()));

  function setFlavor(f) {
    if (!(FLAVORS[f] || f === 'ginger' || f === 'hibiscus') || body.dataset.flavor === f) return;   /* the two kombucha flavors color the stripe but are not quiz results */
    body.dataset.flavor = f;
    const s = stripe();
    if (themeMeta && s.c) themeMeta.content = s.c;
    paintFavicon(s);
  }
  if ('IntersectionObserver' in window) {
    const bandIo = new IntersectionObserver((entries) => {
      entries.forEach((en) => { if (en.isIntersecting) setFlavor(en.target.dataset.band); });
    }, { rootMargin: '-45% 0px -50% 0px' });
    $$('[data-band]').forEach((b) => bandIo.observe(b));
  }

  /* ---------- the bubble that flies to the basket ---------- */
  function fly(from, to) {
    return new Promise((resolve) => {
      if (!canAnimate() || !from || !to) { resolve(); return; }
      const a = from.getBoundingClientRect(), b = to.getBoundingClientRect();
      const sx = a.left + a.width / 2, sy = a.top + a.height / 2, ex = b.left + b.width / 2, ey = b.top + b.height / 2;
      const el = document.createElement('span');
      el.className = 'bubble';
      const c = getComputedStyle(from).getPropertyValue('--c').trim();
      if (c) el.style.setProperty('--c', c);
      fx.append(el);
      const mx = (sx + ex) / 2, my = Math.min(sy, ey) - 140;
      const at = (x, y, k) => `translate(${x - 11}px, ${y - 11}px) scale(${k})`;
      const anim = el.animate([
        { transform: at(sx, sy, 0.6), opacity: 0 },
        { transform: at(sx, sy, 1.1), opacity: 1, offset: 0.12 },
        { transform: at(mx, my, 1.2), opacity: 1, offset: 0.55 },
        { transform: at(ex, ey, 0.7), opacity: 0.9 },
      ], { duration: 760, easing: 'cubic-bezier(0.45, 0, 0.3, 1)', fill: 'both' });
      anim.onfinish = () => { el.remove(); resolve(); };
    });
  }
  function bump(el) {
    if (!canAnimate() || !el) return;
    el.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.4)' }, { transform: 'scale(1)' }], { duration: 420, easing: 'cubic-bezier(0.34, 1.56, 0.64, 1)' });
  }

  /* ---------- the basket: kept in memory for this tab, nothing is sent anywhere ---------- */
  const basket = new Map();
  const drawer = $('#basket');
  const list = $('[data-list]');
  const empty = $('[data-empty]');
  const total = $('[data-total]');
  const count = $('[data-count]');
  const openBtn = $('[data-open-basket]');
  const status = $('[data-status]');
  const checkout = $('[data-checkout]');
  const done = $('[data-done]');
  let placing = false;
  const KEY = 'fs-market-basket';

  function save() {
    try { sessionStorage.setItem(KEY, JSON.stringify(Array.from(basket.entries()))); } catch (e) { /* private mode */ }
  }
  function load() {
    try {
      const raw = sessionStorage.getItem(KEY);
      if (raw) JSON.parse(raw).forEach(([id, item]) => { if (item && item.qty > 0) basket.set(id, item); });
    } catch (e) { /* ignore a broken entry */ }
  }

  function swatchClass(id) {
    const f = id.replace(/^class-/, '');
    return FLAVORS[f] ? 'f-' + f : '';
  }
  function render() {
    let items = 0, sum = 0;
    list.replaceChildren();
    basket.forEach((item, id) => {
      items += item.qty;
      sum += item.qty * item.price;
      const li = document.createElement('li');
      li.className = 'drawer__item ' + swatchClass(id);
      const sw = document.createElement('span');
      sw.className = 'drawer__swatch';
      sw.setAttribute('aria-hidden', 'true');
      const name = document.createElement('span');
      name.className = 'drawer__name';
      name.textContent = item.name;
      const qty = document.createElement('span');
      qty.className = 'drawer__qty';
      const less = document.createElement('button');
      less.type = 'button'; less.className = 'qty'; less.textContent = '−';
      less.dataset.change = id; less.dataset.by = '-1';
      less.setAttribute('aria-label', 'Remove one ' + item.name);
      const n = document.createElement('span');
      n.textContent = String(item.qty);
      const more = document.createElement('button');
      more.type = 'button'; more.className = 'qty'; more.textContent = '+';
      more.dataset.change = id; more.dataset.by = '1';
      more.setAttribute('aria-label', 'Add one more ' + item.name);
      qty.append(less, n, more);
      const line = document.createElement('span');
      line.className = 'drawer__sum';
      line.textContent = money(item.qty * item.price);
      li.append(sw, name, qty, line);
      list.append(li);
    });
    empty.hidden = items > 0;
    list.hidden = items === 0;
    total.textContent = money(sum);
    checkout.disabled = items === 0 || placing;
    count.textContent = String(items);
    openBtn.setAttribute('aria-label', 'Open basket, ' + items + (items === 1 ? ' item' : ' items'));
    save();
  }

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
    done.textContent = '';
    render();
    const n = Number(count.textContent);
    status.textContent = name + ' added. ' + n + (n === 1 ? ' item' : ' items') + ' in the basket.';
    if (button && !button.classList.contains('is-added')) {
      button.classList.add('is-added');
      window.setTimeout(() => button.classList.remove('is-added'), 1400);
    }
    if (button && !drawer.open) fly(button, openBtn).then(() => bump(count));
    /* the placard on the band gives a little wobble, as if someone tapped it */
    const card = button && button.closest('.band .price');
    if (card && canAnimate() && card.animate) {
      card.animate([{ rotate: '-2deg' }, { rotate: '-6deg' }, { rotate: '1.5deg' }, { rotate: '-3.5deg' }, { rotate: '-2deg' }],
        { duration: 560, easing: 'cubic-bezier(0.34, 1.56, 0.64, 1)' });
    }
  }

  /* ---------- check out: server.py saves a pretend order and sends back its number. Without it (the page opened as a file,
     or static hosting such as GitHub Pages) the browser numbers the order itself. Either way nothing is charged or sent. ---------- */
  const ORDERS_KEY = 'fs-demo-orders';
  function localOrder(lines) {
    let n = 0;
    try {
      n = Number(localStorage.getItem(ORDERS_KEY)) || 0;
      localStorage.setItem(ORDERS_KEY, String(n + 1));
    } catch (e) { /* private mode: every order is the first */ }
    return { order: 'FS-' + (1001 + n), total: lines.reduce((sum, [, item]) => sum + item.qty * item.price, 0) };
  }
  checkout.addEventListener('click', async () => {
    placing = true;
    render();
    done.textContent = 'Placing your order…';
    const lines = Array.from(basket);
    let data = null;
    try {
      const res = await fetch('/api/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: lines.map(([id, item]) => ({ id, qty: item.qty })) }),
      });
      data = await res.json();
    } catch (e) { /* no server: a file, or a host that answers with an error page */ }
    if (!data || (!data.order && !data.error)) data = localOrder(lines);
    placing = false;
    if (data.error) { done.textContent = data.error; render(); return; }
    basket.clear();
    render();
    done.textContent = 'Order ' + data.order + ' is in: ' + money(data.total) + '. It is a demo, so nothing was charged and nothing will arrive.';
    $('.drawer__head .btn', drawer).focus();
  });

  /* ---------- each workshop ticket shows its next real date (classes end at 13:00, so a Saturday counts until then) ---------- */
  const dateFmt = new Intl.DateTimeFormat('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
  function nthSaturday(year, month, n) {
    const first = new Date(year, month, 1);
    const toSaturday = (6 - first.getDay() + 7) % 7;
    return new Date(year, month, 1 + toSaturday + (n - 1) * 7, 13, 0);
  }
  const now = new Date();
  $$('[data-nth]').forEach((el) => {
    const n = Number(el.dataset.nth);
    let next = nthSaturday(now.getFullYear(), now.getMonth(), n);
    if (next <= now) next = nthSaturday(now.getFullYear(), now.getMonth() + 1, n);
    el.textContent = 'Next: ' + dateFmt.format(next);
    el.hidden = false;
  });

  document.addEventListener('click', (e) => {
    const addBtn = e.target.closest('[data-add]');
    if (addBtn) { add(addBtn.dataset.add, addBtn.dataset.name, Number(addBtn.dataset.price), addBtn); return; }
    const change = e.target.closest('[data-change]');
    if (change) {
      const id = change.dataset.change;
      const item = basket.get(id);
      if (!item) return;
      item.qty += Number(change.dataset.by);
      if (item.qty <= 0) basket.delete(id);
      render();
      const again = $('[data-change="' + id + '"][data-by="' + change.dataset.by + '"]', list) || $('.qty', list);
      if (again) again.focus(); else $('.drawer__head .btn', drawer).focus();
    }
  });

  /* Dialogs close on a click outside where the browser supports closedby; elsewhere this does the same, testing the pointer, not the target. */
  function lightDismiss(dialog) {
    if ('closedBy' in HTMLDialogElement.prototype) return;
    const outside = (e) => {
      const r = dialog.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    let pressedOutside = false;
    dialog.addEventListener('pointerdown', (e) => { pressedOutside = outside(e); });
    dialog.addEventListener('pointerup', (e) => { if (pressedOutside && outside(e)) dialog.close(); });
  }

  if (openBtn && drawer && typeof drawer.showModal === 'function') {
    openBtn.addEventListener('click', () => drawer.showModal());
    lightDismiss(drawer);
  }
  load();
  render();

  /* ---------- the quiz ---------- */
  const quiz = $('#quiz');
  const quizOpen = $('[data-open-quiz]');
  if (quiz && quizOpen && typeof quiz.showModal === 'function') {
    lightDismiss(quiz);
    const ask = $('[data-quiz-ask]', quiz);
    const result = $('[data-quiz-result]', quiz);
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

    function setState(state) {
      quiz.dataset.state = state;
      ask.hidden = state !== 'ask';
      result.hidden = state !== 'result';
      if (state === 'ask') quiz.classList.remove(...flavorClasses);
    }
    function show(i) {
      at = i;
      busy = false;
      setState('ask');
      steps.forEach((s, k) => { s.hidden = k !== i; });
      $$('.quiz__opt', quiz).forEach((o) => o.classList.remove('is-chosen'));
      progress.textContent = 'Question ' + (i + 1) + ' of ' + steps.length;
      backBtn.hidden = i === 0;
    }
    function decide() {
      const flavors = Object.keys(FLAVORS);
      const sum = (f) => picks.reduce((n, p, q) => n + pts(f, q), 0);
      flavors.sort((a, b) => {
        const d = sum(b) - sum(a);
        if (d) return d;
        for (let q = picks.length - 1; q >= 0; q--) { const e = pts(b, q) - pts(a, q); if (e) return e; }
        return 0;
      });
      return flavors[0];
    }
    function showResult() {
      winner = decide();
      quiz.classList.remove(...flavorClasses);
      quiz.classList.add('f-' + winner);
      jar.srcset = 'images/hero-' + winner + '-448.webp 448w, images/hero-' + winner + '-800.webp 800w';
      jar.sizes = '11rem';
      jar.src = 'images/hero-' + winner + '-448.webp';
      nameEl.textContent = FLAVORS[winner].name;
      lineEl.textContent = FLAVORS[winner].line;
      setState('result');
      nameEl.focus();
    }

    quizOpen.addEventListener('click', () => {
      picks.length = 0;
      show(0);
      quiz.showModal();
      firstOpt(0).focus();
    });
    quiz.addEventListener('click', (e) => {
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
        }, reduceMq.matches ? 0 : 220);
        return;
      }
      if (e.target.closest('[data-quiz-back]') && at > 0) { show(at - 1); firstOpt(at).focus(); return; }
      if (e.target.closest('[data-quiz-again]')) { picks.length = 0; show(0); firstOpt(0).focus(); return; }
      if (e.target.closest('[data-quiz-show]') && winner) {
        const band = $('#' + winner);
        quiz.close();
        if (band) {
          band.scrollIntoView({ behavior: reduceMq.matches ? 'auto' : 'smooth', block: 'start' });
          const add = $('[data-add]', band);
          if (add) add.focus({ preventScroll: true });
        }
      }
    });
  }

  /* ---------- the menu on small screens ---------- */
  const menuBtn = $('[data-menu]');
  const links = $('#nav-links');
  if (menuBtn && links) {
    const set = (open) => { menuBtn.setAttribute('aria-expanded', String(open)); links.classList.toggle('is-open', open); };
    menuBtn.addEventListener('click', () => set(menuBtn.getAttribute('aria-expanded') !== 'true'));
    links.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && links.classList.contains('is-open')) { set(false); menuBtn.focus(); } });
    document.addEventListener('click', (e) => { if (links.classList.contains('is-open') && !e.target.closest('.nav')) set(false); });
  }

  /* ---------- the mascot: jars hop, lids pop, bubbles fizz ---------- */
  const mascot = $('[data-mascot]');
  let hopping = false;
  function playMascot() {
    if (!mascot || reduceMq.matches || hopping) return;
    hopping = true;
    mascot.classList.add('is-playing');
    window.setTimeout(() => { mascot.classList.remove('is-playing'); hopping = false; }, 1700);
  }
  if (mascot) {
    mascot.addEventListener('click', playMascot);
    if (matchMedia('(hover: hover)').matches) mascot.addEventListener('pointerenter', playMascot);
  }

  /* ---------- kombucha flavors: the picker swaps the photo, the words, the color and which Add button shows ---------- */
  const kBand = $('#kombucha'), picks = $$('[data-pick]');
  const BAND_COLORS = ['f-kombucha', 'f-ginger', 'f-hibiscus'];
  picks.forEach((btn) => btn.addEventListener('click', () => {
    const f = btn.dataset.pick, img = $('.band__photo img', kBand), base = f === 'kombucha' ? 'kombucha' : 'kombucha-' + f;
    picks.forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    $$('[data-for]', kBand).forEach((b) => b.classList.toggle('is-on', b.dataset.for === f));
    BAND_COLORS.forEach((c) => kBand.classList.toggle(c, c === 'f-' + f));
    kBand.dataset.band = f;
    setFlavor(f);
    $('.band__pre', kBand).textContent = btn.dataset.pre;
    $('.band__line', kBand).textContent = btn.dataset.line;
    $('.band__good', kBand).lastChild.textContent = ' ' + btn.dataset.good;
    img.srcset = [448, 896, 1344, 1792].map((w) => 'images/' + base + '-' + w + '.webp ' + w + 'w').join(', ');
    img.src = 'images/' + base + '-896.webp';
    img.alt = btn.dataset.alt;
    if (canAnimate()) img.decode().catch(() => {}).then(() => img.animate([{ opacity: 0, transform: 'scale(1.06)' }, { opacity: 1, transform: 'none' }], { duration: 450, easing: 'cubic-bezier(0.2, 0.7, 0.2, 1)' }));
  }));

  /* ---------- reveals: only switched on here, so with scripting off or reduced motion everything is simply visible ---------- */
  if ('IntersectionObserver' in window && !reduceMq.matches) {
    root.classList.add('reveal');
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        en.target.classList.add('is-in');
        if (en.target === mascot) playMascot();
      });
    }, { rootMargin: '0px 0px -15% 0px', threshold: 0.1 });
    $$('.band, .bars').forEach((el) => io.observe(el));
    if (mascot) io.observe(mascot);
  }
})();
