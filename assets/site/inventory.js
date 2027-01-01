{
  const $ = (id) => document.getElementById(id), view = document.querySelector('.view'), bar = $('bar'), sheet = $('sheet');
  // An address can name a part of the page. Open the rows that hold it, then go there.
  const show = () => {
    let target;
    try { target = $(decodeURIComponent(location.hash.slice(1))); } catch {}
    if (target && target !== view) {
      const row = target.querySelector(':scope > .wrap > details.nf-fold') || target.closest('details'); if (row) row.open = true;
      target.scrollIntoView({ behavior: 'instant' });
    }
    paint();
  };
  // Diagram labels that are wider than their box are set a little narrower.
  const fit = (view) => {
    for (const svg of view.querySelectorAll('.diagram-wrap svg:not([data-fit])')) {
      svg.dataset.fit = '';
      const boxes = [...svg.querySelectorAll('rect')].map((r) => r.getBBox());
      for (const t of svg.querySelectorAll('text')) {
        const b = t.getBBox(), x = b.x + b.width / 2, y = b.y + b.height / 2;
        const r = boxes.filter((o) => x > o.x && x < o.x + o.width && y > o.y && y < o.y + o.height).sort((p, q) => p.width * p.height - q.width * q.height)[0];
        if (r && b.width > r.width - 10) { t.setAttribute('textLength', r.width - 10); t.setAttribute('lengthAdjust', 'spacingAndGlyphs'); }
      }
    }
  };
  // The bar is clear over the globe and white over paper.
  const paint = () => {
    const y = bar.offsetHeight; document.documentElement.style.setProperty('--bar', y + 'px');
    const over = [...view.querySelectorAll('.win')].some((w) => { const r = w.getBoundingClientRect(); return r.top <= y && r.bottom > y; });
    bar.classList.toggle('solid', !over); bar.classList.toggle('moved', scrollY > 10);
    for (const [list, mark] of [['.jump a', (a, on) => a.classList.toggle('on', on)], ['.mf-toc a', (a, on) => on ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')]]) {
      const links = [...view.querySelectorAll(list)];
      let on = null; for (const a of links) if ($(a.hash.slice(1))?.getBoundingClientRect().top < 180) on = a;
      for (const a of links) mark(a, a === on);
      const row = on?.parentElement; if (row && row.scrollWidth > row.clientWidth && row.dataset.on !== on.hash) { row.dataset.on = on.hash; row.scrollLeft = on.offsetLeft - row.offsetLeft - 20; }
    }
  };
  // Phones: each group of cards swipes sideways. The line under it says where you are, with two buttons.
  for (const row of document.querySelectorAll('.keep :is(.g4-ucs,.g4-maps,.fs-maps,.g4-trio)')) {
    const n = row.children.length; if (n < 2) continue;
    const arrow = (d, label) => `<button type="button" aria-label="${label}"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="${d}"/></svg></button>`;
    const line = document.createElement('div'); line.className = 'swipe-n';
    line.innerHTML = `<b></b><span>${arrow('M12 4l-6 6 6 6', 'Previous card')}${arrow('M8 4l6 6-6 6', 'Next card')}</span>`; row.after(line);
    const [back, next] = line.querySelectorAll('button'), step = () => row.children[1].offsetLeft - row.children[0].offsetLeft;
    const at = () => row.scrollLeft + row.clientWidth >= row.scrollWidth - 4 ? n - 1 : Math.min(n - 1, Math.round(row.scrollLeft / (step() || 1)));
    const say = () => { const i = at(); line.firstChild.textContent = `${i + 1} of ${n}`; back.disabled = i === 0; next.disabled = i === n - 1; };
    back.onclick = () => row.scrollTo({ left: (at() - 1) * step(), behavior: 'smooth' }); next.onclick = () => row.scrollTo({ left: (at() + 1) * step(), behavior: 'smooth' });
    row.addEventListener('scroll', say, { passive: true }); addEventListener('resize', say); say();
  }
  addEventListener('hashchange', show); addEventListener('scroll', paint, { passive: true }); addEventListener('resize', paint);
  $('open').addEventListener('click', () => sheet.showModal()); $('shut').addEventListener('click', () => sheet.close());
  sheet.addEventListener('click', (e) => { if (e.target.closest('a')) sheet.close(); });
  // Light and dark: follows the device until the visitor chooses. The first value is set at the top of the page.
  const modes = [...document.querySelectorAll('.mode')], device = matchMedia('(prefers-color-scheme: dark)');
  const saved = () => { try { return localStorage.getItem('mode'); } catch { return null; } };
  const setMode = (dark) => { document.body.dataset.theme = dark ? 'website-dark' : 'website'; for (const b of modes) b.textContent = dark ? 'Light mode' : 'Dark mode'; };
  setMode(document.body.dataset.theme === 'website-dark');
  for (const b of modes) b.addEventListener('click', () => { const dark = document.body.dataset.theme !== 'website-dark'; try { localStorage.setItem('mode', dark ? 'dark' : 'light'); } catch {} setMode(dark); });
  device.addEventListener('change', () => { if (!saved()) setMode(device.matches); });
  addEventListener('storage', (e) => { if (e.key === 'mode') setMode(saved() ? saved() === 'dark' : device.matches); });
  const drops = [...document.querySelectorAll('.drop')];
  addEventListener('click', (e) => { for (const d of drops) if (d.open && (!d.contains(e.target) || e.target.closest('.drop-link'))) d.open = false; });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') for (const d of drops) if (d.open) { d.open = false; d.querySelector('summary').focus(); } });
  // The MCP picture: a square tells what its service does.
  for (const u of document.querySelectorAll('button.u')) u.addEventListener('click', () => {
    document.querySelector('button.u.sel')?.classList.remove('sel'); u.classList.add('sel');
    const p = $('uinfo'), b = document.createElement('span'), n = document.createElement('b'); n.textContent = `${u.dataset.n}. ${u.dataset.t}. `; b.append(n, u.dataset.w); p.replaceChildren(b);
  });
  // Food picture: choose a status to pick out its parts, as on today's page.
  for (const board of document.querySelectorAll('.fs-board')) {
    const buttons = [...board.parentElement.querySelectorAll('.fs-key button')];
    for (const button of buttons) button.addEventListener('click', () => {
      const state = button.getAttribute('aria-pressed') === 'true' ? '' : button.dataset.f;
      buttons.forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.f === state)));
      board.toggleAttribute('data-on', state !== '');
      board.querySelectorAll('[data-s]').forEach((el) => el.classList.toggle('on', el.dataset.s === state));
    });
  }
  fit(view); paint(); show();
}
